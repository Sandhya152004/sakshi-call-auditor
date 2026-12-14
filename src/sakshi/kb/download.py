"""Download the rule documents listed in kb/sources.yaml into kb/raw/ (git-ignored).

Run on your own computer:  uv run python -m sakshi.kb.download
Entries whose url starts with "TODO" are skipped and listed so you can fill them in.
Entries marked `manual_download: true` (PDFs on rbidocs.rbi.org.in, which answer automated
requests with a CAPTCHA page) are listed with the file name to save them under.
"""

from __future__ import annotations

import re
import urllib.request
from pathlib import Path

import yaml

from sakshi.config import PROJECT_ROOT

SOURCES = PROJECT_ROOT / "kb" / "sources.yaml"
RAW_DIR = PROJECT_ROOT / "kb" / "raw"

_CAPTCHA_MARKERS = (b"testing whether you are a human", b"captcha")


def load_sources(path: Path = SOURCES) -> list[dict]:
    return yaml.safe_load(path.read_text(encoding="utf-8"))["sources"]


def _filename(source: dict) -> str:
    suffix = ".pdf" if source["url"].lower().endswith(".pdf") else ".html"
    return re.sub(r"[^a-z0-9-]", "-", source["id"].lower()) + suffix


def looks_valid(content: bytes, filename: str) -> bool:
    """False for an empty file, a PDF that isn't a PDF, or a CAPTCHA page."""
    if not content:
        return False
    if filename.endswith(".pdf"):
        return content.startswith(b"%PDF")
    head = content[:20000].lower()
    return not any(marker in head for marker in _CAPTCHA_MARKERS)


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    todo, manual = [], []
    for src in load_sources():
        url = str(src.get("url", ""))
        if not url.startswith("http"):
            todo.append(src["id"])
            continue
        target = RAW_DIR / _filename(src)
        if target.exists():
            print(f"skip  {src['id']} (already downloaded)")
            continue
        if src.get("manual_download"):
            manual.append((src["id"], url, target.name))
            continue
        req = urllib.request.Request(url, headers={"User-Agent": "sakshi-kb/0.1 (research)"})
        with urllib.request.urlopen(req, timeout=60) as resp:  # noqa: S310 - fixed, reviewed URLs
            content = resp.read()
        if not looks_valid(content, target.name):
            manual.append((src["id"], url, target.name))
            print(f"FAIL  {src['id']}: the server did not return the document (CAPTCHA?)")
            continue
        target.write_bytes(content)
        print(f"saved {src['id']} -> {target.relative_to(PROJECT_ROOT)}")
    if todo:
        print("\nAdd official links in kb/sources.yaml for:", ", ".join(todo))
    if manual:
        print("\nDownload these in a browser and save them into kb/raw/:")
        for sid, url, name in manual:
            print(f"  {sid}: {url}\n    save as kb/raw/{name}")


if __name__ == "__main__":
    main()
