# Rules catalog

One row per individual rule that Sakshi can check. Every finding in a report cites a `rule_id` from
this catalog. Source documents are listed in `kb/sources.yaml` (machine-readable); their texts are
downloaded into `kb/raw/` (git-ignored).

> **Status: skeleton, nothing verified.** No official RBI text has been read for this catalog yet.
> Rows are filled in during T3 from the official documents only. Until a row is `verified`, it must
> not be shown to users as a rule.

## Rules for this catalog

1. **Official sources only.** Each rule comes from a publication on rbi.org.in (circular, direction,
   master direction, or the official amendment). News articles and third-party summaries can point
   to a document but are never the source.
2. **One rule per row**, with the paragraph or clause it comes from.
3. **Versions are never merged.** When a later document changes a rule, it gets a new row with its
   own `rule_id` and effective date; the old row gets an end date. A report uses the version in
   force on the call date.
4. **Applicability is explicit.** Each row lists the regulated-entity categories it applies to,
   exactly as the source states them. Do not assume a rule applies to every lender.
5. **Paraphrase, then link.** The catalog holds a short paraphrase for display; the source text is
   the authority.

## Columns

| Column | Meaning |
| --- | --- |
| `rule_id` | Stable id, `<source_id>/<paragraph>`, for example `<source_id>/para-3` |
| `source_id` | Id of the document in `kb/sources.yaml` |
| `paragraph` | Paragraph or clause reference in the source |
| `summary` | One-sentence paraphrase |
| `effective_from` / `effective_to` | Dates the rule is in force (`effective_to` empty while current) |
| `applies_to` | Regulated-entity categories as written in the source |
| `check` | `deterministic` (metadata or exact rule), `llm` (language understanding), or `not_checkable_v0` |
| `violation_types` | Matching `ViolationType` values (see [label_guide.md](label_guide.md)) |
| `status` | `unverified` or `verified` (checked against the official text, with date) |

## Source documents

Links, numbers, dates and relevant paragraphs are in `kb/sources.yaml`. They were filled in on
2026-12-15 in an unattended run and have not yet been reviewed by Sandhya. Rule rows below are still
to be written (T3).

| `source_id` | Document | Status |
| --- | --- | --- |
| `rbi-2022-recovery-agents-press-release` | RBI press release of 12 August 2022 announcing the instructions on recovery agents. A pointer to the instructions, not itself the rule text | Official link recorded |
| `rbi-2022-recovery-agents-circular` | RBI/2022-23/108 of 12 August 2022, the circular itself (para 2: calls only 8:00 a.m. to 7:00 p.m., no intimidation or harassment) | Paragraphs checked |
| `rbi-2026-recovery-amendment` | Press release 2026-2027/827 of 6 August 2026 listing nine entity-specific amendment directions, in force from 1 January 2027 | Official link recorded |
| `rbi-2026-recovery-amendment-cb` | Commercial Banks RBC Fourth Amendment Directions, 2026 (Section L, paras 454A-454AB) | Paragraphs checked |
| `rbi-2026-recovery-amendment-nbfc` | NBFC RBC Third Amendment Directions, 2026 (paras 100A-100AB) | Paragraphs checked |
| `rbi-fair-practices-code` | Commercial Banks RBC Directions, 2025 (updated as on 1 October 2026): Fair Practices Code paras 326-347; recovery agents paras 442-454 (deleted from 1 January 2027) | Paragraphs checked |
| `rbi-integrated-ombudsman-scheme` | Reserve Bank - Integrated Ombudsman Scheme, 2026 (in force from 1 July 2026) | Official link recorded; PDF needs a manual download; not used in v0 |

The other seven 2026 amendment directions (SFBs, LABs, RRBs, UCBs, RCBs, AIFIs, HFCs) and the
NBFC RBC Directions, 2025 are not in the knowledge base yet.

## Rules

| `rule_id` | `source_id` | `paragraph` | `summary` | `effective_from` | `effective_to` | `applies_to` | `check` | `violation_types` | `status` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| *(to be filled in T3)* | | | | | | | | | |

## Known inconsistency to fix in T3

`src/sakshi/rules/time_rules.py` flags calls outside 08:00-19:00 with rule id
`rbi-recovery-calling-hours` and links to the 2022 press release. That id is not in
`kb/sources.yaml` or this catalog, and the window has not been checked against an official text or
against the 2026 amendment. T3 replaces it with a catalog `rule_id` and adds a test that every rule
id used in code exists here.
