from sakshi.kb.chunk import (
    Block,
    chunk_blocks,
    chunk_file,
    decode_page,
    html_blocks,
    kb_version,
    lines_to_blocks,
    load_chunks,
)

PAGE = """<html><head><style>table.tablebg > tbody {}</style></head><body>
<div>Menu Home Notifications</div>
<table class="tablebg"><tr><td class="tableheader"><b>Test Directions, 2026</b></td></tr>
<tr class="tablecontent2"><td>
<p>RBI/2026-27/1<br>DOR.TEST.1</p>
<p class="head">L.3 Conduct</p>
<p><span class="head">454Y.</span> A bank shall ensure that its recovery agent adheres to the
following:</p>
<p>(1) discuss dues only with the borrower.</p>
<p>(4) contact the borrower only between 08:00 hours and 19:00 hours.</p>
<p><span class="head">454Z.</span> No harsh methods. The following are harsh:</p>
<p>(1) Use of minatory or abusive language;<sup>12</sup></p>
<p>(a) a nested item stays inside (1)</p>
<p>445. Old paragraph with a footnote<sup><a href="#F1">1</a></sup> marker removed.</p>
</td></tr></table>
<div class="grid_1 archives alpha"><ul><li>All Months</li><li>January</li></ul></div>
</body></html>"""


def _chunks():
    return chunk_blocks(html_blocks(PAGE), "src", "https://example.invalid/x")


def test_html_blocks_keep_only_document_body():
    texts = [b.text for b in html_blocks(PAGE)]
    assert texts[0] == "Test Directions, 2026"
    assert not any("Menu" in t or "All Months" in t for t in texts)


def test_paragraph_and_subclause_chunks_with_ids_and_sections():
    by_id = {c.chunk_id: c for c in _chunks()}
    assert "src/para-454Y(4)" in by_id
    c = by_id["src/para-454Y(4)"]
    assert c.para == "454Y(4)"
    assert c.section == "L.3 Conduct"
    assert c.url == "https://example.invalid/x"
    # The sub-clause keeps its paragraph's opening sentence for context.
    assert c.text.startswith("454Y. A bank shall ensure")
    assert c.text.endswith("between 08:00 hours and 19:00 hours.")


def test_nested_items_stay_in_their_subclause_and_footnote_markers_are_dropped():
    by_id = {c.chunk_id: c for c in _chunks()}
    assert "a nested item stays inside (1)" in by_id["src/para-454Z(1)"].text
    assert "src/para-454Z(a)" not in by_id
    assert "abusive language;" in by_id["src/para-454Z(1)"].text
    assert "language;12" not in by_id["src/para-454Z(1)"].text
    assert by_id["src/para-445"].text == "445. Old paragraph with a footnote marker removed."


def test_text_before_first_paragraph_is_intro_and_ids_are_unique():
    chunks = _chunks()
    assert chunks[0].chunk_id == "src/intro"
    blocks = [Block("1. first"), Block("1. annex row restarts numbering")]
    ids = [c.chunk_id for c in chunk_blocks(blocks, "s", "u")]
    assert ids == ["s/para-1", "s/para-1~2"]


def test_quoted_definition_does_not_capture_later_subclauses():
    blocks = [
        Block("4. These Directions modify the 2025 Directions as under:"),
        Block("(1) In paragraph 4, the following definitions shall be inserted:"),
        Block("“4(24A) Recovery agency means an entity engaged to recover dues."),
        Block("(2) Paragraphs 408 to 416 shall be deleted."),
    ]
    ids = [c.para for c in chunk_blocks(blocks, "s", "u")]
    assert ids == ["4", "4(1)", "4(24A)", "4(2)"]


def test_numbers_inside_sentences_are_not_paragraphs():
    blocks = [Block("2. Calls only between 8"), Block("30 days notice is needed.")]
    chunks = chunk_blocks(blocks, "s", "u")
    assert [c.para for c in chunks] == ["2"]
    assert "30 days notice" in chunks[0].text


def test_decode_page_mixes_utf8_and_windows_1252_bytes():
    raw = "रिज़र्व ".encode() + b"\x93quoted\x94 bank\x92s"
    assert decode_page(raw) == "रिज़र्व “quoted” bank’s"


def test_pdf_lines_are_joined_into_paragraph_blocks():
    lines = ["Header text", "445. The bank shall not", "resort to harassment.", "(1) first item"]
    blocks = lines_to_blocks(lines)
    assert [b.text for b in blocks] == [
        "Header text",
        "445. The bank shall not resort to harassment.",
        "(1) first item",
    ]


def test_load_chunks_reads_downloaded_sources_only(tmp_path):
    (tmp_path / "doc-a.html").write_text(PAGE, encoding="utf-8")
    sources = [
        {"id": "doc-a", "url": "https://example.invalid/a"},
        {"id": "doc-b", "url": "https://example.invalid/b"},  # not downloaded
        {"id": "doc-c", "url": "TODO"},
    ]
    chunks = load_chunks(tmp_path, sources)
    assert {c.source_id for c in chunks} == {"doc-a"}
    assert chunks == chunk_file(tmp_path / "doc-a.html", "doc-a", "https://example.invalid/a")


def test_kb_version_changes_with_text():
    chunks = _chunks()
    v1 = kb_version(chunks)
    assert len(v1) == 12 and v1 == kb_version(list(chunks))
    changed = [*chunks[:-1], chunks[-1].__class__(**{**chunks[-1].__dict__, "text": "x"})]
    assert kb_version(changed) != v1
