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

## Source documents (to be confirmed in T3)

| `source_id` | Document | Status |
| --- | --- | --- |
| `rbi-2022-recovery-agents-press-release` | RBI press release of 12 August 2022 announcing the instructions on recovery agents. A pointer to the instructions, not itself the rule text | Official link recorded |
| *(id set in T3)* | The 2022 instructions themselves (the circular the press release announces) | To be located on rbi.org.in |
| `rbi-2026-recovery-amendment` | RBI 2026 amendment directions on recovery, effective 1 January 2027 | Official link missing |
| `rbi-fair-practices-code` | Fair Practices Code provisions relevant to recovery | Official link missing |
| `rbi-integrated-ombudsman-scheme` | Integrated Ombudsman Scheme (complaint drafts, v2) | Official link missing; not used in v0 |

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
