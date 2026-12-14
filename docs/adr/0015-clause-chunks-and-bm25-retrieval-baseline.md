# 15. Clause-level chunks and an in-memory BM25 baseline for rule retrieval

Date: 2026-12-15 · Status: **proposed** (written in an unattended run; Sandhya to accept, change
or reject) · Implementation: done on branch `feat/kb-bm25`

Numbering: ADR-0014 is proposed on branch `feat/translit-metric`; this record takes 0015 so the two
branches don't clash.

## Context
The LLM step (T7) must cite an official paragraph for every finding (ADR-0011). ADR-0013 left open
whether rules go into the prompt all at once or are retrieved, to be decided from a T7 comparison.
That comparison needs a retriever and a way to measure it. The official texts are HTML pages on
www.rbi.org.in; the PDF copies on rbidocs.rbi.org.in return a CAPTCHA page to automated requests.

## Decision
- **Sources:** download the HTML notification pages (`kb/sources.yaml`). A PDF-only source is
  marked `manual_download: true` and saved by hand; the downloader refuses CAPTCHA pages.
- **Chunks:** one chunk per numbered paragraph (`445`) or numbered sub-clause (`454Y(4)`).
  A sub-clause chunk starts with its paragraph's opening sentence. Chunk ids are
  `<source_id>/para-<paragraph>`, the rules-catalog id format, so a retrieved chunk can be
  mapped to a catalog row. HTML is parsed with the standard library; PDFs with pypdf
  (BSD-3-Clause, pure Python, added to the core dependencies).
- **Retriever:** Okapi BM25 (k1 = 1.5, b = 0.75), written in about 60 lines of Python, in memory.
  It has no index library and no vector store. It sits behind a `Retriever` protocol
  (`search(query, k, source_ids)`) so a dense or hybrid retriever can be added without changing
  callers.
- **Evaluation:** `sakshi-kb-eval` reports recall@3 (share of questions with an acceptable
  paragraph in the top 3) and MRR. It records the retriever settings, the KB version (hash of
  the chunks) and the data version (hash of `kb/eval/questions.yaml`). Questions list every
  acceptable paragraph, because the same rule appears in the 2022 circular, the 2025 directions
  and the 2026 amendments.

## Why not something else
- Fixed-size token windows split rules mid-sentence and lose the paragraph number that a finding
  must cite.
- `rank-bm25` or a search engine would add a dependency for a corpus of about 1,000 chunks.
- Dense embeddings need a model download and a choice of multilingual model. Measure BM25 first
  (ADR-0013: simplest option first).

## Known limits (measured 2026-12-15, see eval_report.md)
- **Banglish:** BM25 matches only words spelled as in the RBI text. Banglish questions mostly use
  Bengali words ("raat", "kharap bhasha"), so recall@3 was 0 / 4. Hinglish did better (5 / 6)
  because its questions happened to contain English keywords ("call", "abusive language").
- **Applicability and dates are not used:** microfinance rules (9:00–18:00) and paragraphs that are
  deleted on 2027-01-01 compete with the current rule. Filtering by entity category and call date
  belongs to the catalog work (ADR-0011). `source_ids` is the hook for it.
- The HTML parser depends on rbi.org.in's page layout (December 2026). If RBI changes the layout,
  `html_blocks` falls back to the whole page, which brings in navigation text. The chunk counts
  printed by `python -m sakshi.kb.chunk` show when this happens.

## Consequences
T7 can compare "all rules in the prompt" with "BM25 top-k" on the same question set. Options to
try on the **dev** questions only: query translation or a small Banglish/Hinglish glossary, an
entity and date filter, and a multilingual dense retriever behind the same protocol.
