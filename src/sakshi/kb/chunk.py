"""Turn downloaded RBI pages and PDFs (kb/raw/) into clause-level chunks for retrieval.

A chunk is one numbered paragraph (``445``) or one numbered sub-clause (``454Y(4)``) of an RBI
document. A sub-clause chunk starts with its paragraph's opening sentence, so "(4) ... only
between 08:00 hours and 19:00 hours" keeps the context "A bank shall ensure that its employee /
recovery agent ... adheres to the following". Chunk ids follow the rules-catalog format
``<source_id>/para-<paragraph>``.

HTML is parsed with the standard library; PDFs use pypdf (BSD licence, pure Python), imported
only when a PDF is read. The HTML parser expects the layout of rbi.org.in notification, master
direction and press-release pages (2026-12): body text in a ``tablebg`` table followed by an
archive sidebar, paragraph numbers at the start of ``<p>`` blocks and headings marked with
``class="head"``. Other pages are read whole.

Run ``uv run python -m sakshi.kb.chunk`` to write kb/raw/chunks.jsonl and print counts.
"""

from __future__ import annotations

import codecs
import hashlib
import json
import re
from dataclasses import asdict, dataclass
from html.parser import HTMLParser
from pathlib import Path

from sakshi.kb.download import RAW_DIR, _filename, load_sources

# "445. The bank ...", "“454Y. A bank ...", "4(24A) Recovery agency means ..."
PARA_RE = re.compile(
    r"^[\"'“‘]?(?P<id>\d{1,3}[A-Z]{0,2}\.(?=\s|$)|\d{1,3}\(\d{1,3}[A-Z]{0,2}\)(?=\s))"
)
# "(4) An employee ...", "(a) ...", "(iv) ..."
SUB_RE = re.compile(r"^\((?P<id>\d{1,2}|[a-z]{1,4})\)\s")
_BLOCK_TAGS = {"p", "li", "tr", "div", "h1", "h2", "h3", "h4", "h5", "h6", "br", "table"}
_HEADING_TAGS = {"h1", "h2", "h3", "h4", "h5", "h6"}
_SKIP_TAGS = {"script", "style", "sup", "noscript"}  # <sup> holds footnote markers
# The document sits in the first <table class="tablebg"> and is followed by the archive sidebar.
_START_MARKER = '<table class="tablebg"'
_END_MARKER = 'class="grid_1 archives'


@dataclass(frozen=True)
class Block:
    text: str
    is_heading: bool = False


@dataclass(frozen=True)
class Chunk:
    chunk_id: str  # "<source_id>/para-<para>", or "<source_id>/intro" before paragraph 1
    source_id: str
    para: str  # "445", "454Y(4)", "" for text before the first numbered paragraph
    section: str  # nearest heading above the chunk, "" if none
    text: str
    url: str


def _cp1252_fallback(err: UnicodeDecodeError) -> tuple[str, int]:
    # rbi.org.in pages are UTF-8 but some quotes and dashes are single Windows-1252 bytes.
    bad = err.object[err.start : err.end]
    return bytes(bad).decode("cp1252", errors="replace"), err.end


codecs.register_error("sakshi_cp1252", _cp1252_fallback)


def decode_page(raw: bytes) -> str:
    return raw.decode("utf-8", errors="sakshi_cp1252")


def _clean(text: str) -> str:
    return re.sub(r"\s+", " ", text.replace("\xa0", " ")).strip()


class _BlockParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.blocks: list[Block] = []
        self._buf: list[str] = []
        self._heading = False
        self._skip = 0

    def _flush(self) -> None:
        text = _clean("".join(self._buf))
        if text:
            self.blocks.append(Block(text, self._heading))
        self._buf, self._heading = [], False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in _SKIP_TAGS:
            self._skip += 1
        elif tag == "td":
            self._buf.append(" | ")  # keep table cells of one row in one block
        elif tag in _BLOCK_TAGS:
            self._flush()
            classes = (dict(attrs).get("class") or "").split()
            self._heading = tag in _HEADING_TAGS or "head" in classes

    def handle_endtag(self, tag: str) -> None:
        if tag in _SKIP_TAGS:
            self._skip = max(0, self._skip - 1)
        elif tag in _BLOCK_TAGS:
            self._flush()

    def handle_data(self, data: str) -> None:
        if not self._skip:
            self._buf.append(data)

    def close(self) -> None:
        super().close()
        self._flush()


def html_blocks(html: str) -> list[Block]:
    """Text blocks of an RBI page; only the document body when the page markers are present."""
    start = html.find(_START_MARKER)
    if start >= 0:
        html = html[start:]
    end = html.find(_END_MARKER)
    if end >= 0:
        html = html[:end]
    parser = _BlockParser()
    parser.feed(html)
    parser.close()
    return [Block(b.text.strip(" |"), b.is_heading) for b in parser.blocks if b.text.strip(" |")]


def lines_to_blocks(lines: list[str]) -> list[Block]:
    """Join PDF text lines into blocks; a new block starts at a paragraph or sub-clause number."""
    blocks: list[str] = []
    for line in (_clean(x) for x in lines):
        if not line:
            continue
        if not blocks or PARA_RE.match(line) or SUB_RE.match(line):
            blocks.append(line)
        else:
            blocks[-1] = f"{blocks[-1]} {line}"
    return [Block(b) for b in blocks]


def pdf_blocks(path: Path) -> list[Block]:
    from pypdf import PdfReader  # small optional-style import: only needed for PDFs

    lines: list[str] = []
    for page in PdfReader(path).pages:
        lines.extend((page.extract_text() or "").splitlines())
    return lines_to_blocks(lines)


def chunk_blocks(blocks: list[Block], source_id: str, url: str) -> list[Chunk]:
    """Group blocks into paragraph and sub-clause chunks (see module docstring)."""
    pieces: list[dict] = []  # para, section, list of texts
    section = ""
    para: str | None = None
    intro = ""
    level1: str | None = None  # "num" or "alpha": the first sub-clause style seen in a paragraph

    def start(pid: str, text: str) -> None:
        pieces.append({"para": pid, "section": section, "texts": [text]})

    for block in blocks:
        text = block.text
        m = PARA_RE.match(text)
        if block.is_heading and not m:
            section = text
            continue
        if m:
            pid = m.group("id").rstrip(".")
            if block.is_heading:
                section = text
            start(pid, text)
            if "(" not in pid:  # "4(24A) ..." is a quoted definition inside paragraph 4(1):
                para, intro, level1 = pid, text, None  # later "(2)" still belongs to para 4
            continue
        s = SUB_RE.match(text)
        if s and para is not None:
            kind = "num" if s.group("id").isdigit() else "alpha"
            level1 = level1 or kind
            if kind == level1:
                start(f"{para}({s.group('id')})", f"{intro}\n{text}")
                continue
        if not pieces:
            start("", text)
        else:
            pieces[-1]["texts"].append(text)

    chunks: list[Chunk] = []
    seen: dict[str, int] = {}
    for p in pieces:
        base = f"{source_id}/para-{p['para']}" if p["para"] else f"{source_id}/intro"
        seen[base] = seen.get(base, 0) + 1
        cid = base if seen[base] == 1 else f"{base}~{seen[base]}"  # e.g. annex numbering restarts
        chunks.append(Chunk(cid, source_id, p["para"], p["section"], "\n".join(p["texts"]), url))
    return chunks


def chunk_file(path: Path, source_id: str, url: str) -> list[Chunk]:
    if path.suffix.lower() == ".pdf":
        blocks = pdf_blocks(path)
    else:
        blocks = html_blocks(decode_page(path.read_bytes()))
    return chunk_blocks(blocks, source_id, url)


def load_chunks(raw_dir: Path = RAW_DIR, sources: list[dict] | None = None) -> list[Chunk]:
    """Chunks of every source in kb/sources.yaml that has been downloaded into raw_dir."""
    chunks: list[Chunk] = []
    for src in sources if sources is not None else load_sources():
        if not str(src.get("url", "")).startswith("http"):
            continue
        path = raw_dir / _filename(src)
        if path.exists():
            chunks.extend(chunk_file(path, src["id"], src["url"]))
    return chunks


def kb_version(chunks: list[Chunk]) -> str:
    """Short hash of the chunk ids and texts: the knowledge-base version of a result."""
    h = hashlib.sha256()
    for c in chunks:
        h.update(f"{c.chunk_id}\x1f{c.text}\x1e".encode())
    return h.hexdigest()[:12]


def main() -> None:
    chunks = load_chunks()
    out = RAW_DIR / "chunks.jsonl"
    with out.open("w", encoding="utf-8") as f:
        for c in chunks:
            f.write(json.dumps(asdict(c), ensure_ascii=False) + "\n")
    counts: dict[str, int] = {}
    for c in chunks:
        counts[c.source_id] = counts.get(c.source_id, 0) + 1
    for sid, n in counts.items():
        print(f"{n:5d}  {sid}")
    print(f"{len(chunks)} chunks, kb_version {kb_version(chunks)} -> {out}")


if __name__ == "__main__":
    main()
