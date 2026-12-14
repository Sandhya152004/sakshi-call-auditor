# 17. Lexicon text rules before the LLM step, and a call-frequency limit as a project setting

Date: 2026-12-15 · Status: **proposed** (written in an unattended run; Sandhya to accept, change or reject) · Implementation: done on branch `feat/text-rules`, not merged

## Context
Requirement FR-4 gives the language-based violation types (threats, abuse, third-party contact,
humiliation or privacy threats, missing identification) to the LLM step. That step does not exist
yet (Days 9-10). The project rule "deterministic checks before LLM checks" suggests a cheap,
explainable first pass that needs no model and runs on any laptop.

Excessive calling: the official texts forbid it but give no number.
- RBI circular RBI/2022-23/108 (12 August 2022), para 2, lists "persistently" calling the borrower
  as harassment. Footnote 1 says only "For example- calling repeatedly". No calls-per-day number.
  (Official page <https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=12378&Mode=0>, read on
  2026-12-15.)
- The 2026 amendment directions for commercial banks (RBI/2026-27/223, effective 1 January 2027)
  list "excessively calling / messaging" among the harsh methods in para 454Z(4). Para 454P asks
  banks to record the time and number of calls but sets no maximum. Para 454Y(4) gives only the
  08:00-19:00 window. (<https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=13665&Mode=0>,
  read on 2026-12-15.)

The label guide and FR-3 say: no invented limit; if the text has none, say the rule cannot be
checked.

## Proposal

1. **Lexicon rules** (`src/sakshi/rules/lexicon_rules.py`, phrases in `config/lexicon.yaml`).
   Whole-word phrase matching after Unicode NFC, case folding and punctuation removal, with two
   wildcards a non-programmer can review (`word*` for endings, `*` for one to four words). Phrases
   come in Bengali script, Devanagari, mixed script (MUCS style: English words in Latin), Latin
   Banglish and Hinglish, and English. Each hit is one `Violation` per segment and type, with the
   verbatim segment text as the quote and the segment's timestamps. Missing identification is an
   absence check over the whole call: no name phrase, or no lender phrase, anywhere.
   The lexicon is a **draft** that Sandhya, a Bengali and Hindi speaker, must review before any
   number is reported with it. It does **not** replace the LLM step: it gives the evaluation a
   transparent baseline and the report some findings that need no model.
2. **Excessive calling** (`src/sakshi/rules/frequency_rules.py`). The limit is the setting
   `SAKSHI_MAX_CALLS_PER_DAY`. It is **off by default** (`None`) because RBI gives no number. If
   Sandhya sets a value, a flag says in its reason that the limit is a project setting and not an
   RBI rule, with confidence 0.5.
3. **Rule ids.** All these rules cite `rbi-2022-recovery-agents-circular/para-2`, the circular in
   force today. Para 2 covers intimidation and harassment, verbal or physical: privacy of family,
   referees and friends; public humiliation; threatening and/or anonymous calls; persistent
   calling. Missing identification is cited as "anonymous calls". The 2026 directions have
   no call-specific identification rule: para 454X covers ID cards on visits. The source id comes
   from `kb/sources.yaml` on branch `feat/kb-bm25` (PR #3); the catalog rows follow when that is
   merged. Choosing the 2026 paragraphs for calls from 1 January 2027 by lender category (FR-5) is
   left to the catalog work.
4. **Uncertainty.** `Violation` has no status field yet (report schema, Day 5). Until then
   confidence is set below 1 (0.6 threats, abuse and humiliation; 0.5 third party and frequency;
   0.4 identification), and every reason says "needs human review". When the report schema
   arrives, lexicon findings should map to `needs_human_review`, because the speaker is unknown
   (requirements §5).

## Limits
- No context or negation. "Gharwalon ko pareshan nahi karenge" ("we will not bother your
  family") matches "gharwalon ko". Precision was preferred: ambiguous phrases such as "legal
  action", "dekh lenge" and Hinglish "fir" ("then") were left out.
- No speaker information. A borrower who says "police" or swears can be flagged.
- ASR errors hide phrases, and Whisper may spell English words in Bengali script. Both spellings
  are listed only for the commonest words.
- Coverage is small (343 violation phrases and 48 identification phrases) and unmeasured. It must be measured on the synthetic dev
  set (Day 7) before any claim is made.

## Alternatives considered
- LLM only (FR-4 as written): the LLM step is not built yet, and it is slower and less
  transparent. It stays planned; this proposal adds to it.
- A default call limit such as 3 per day: rejected. It would look like an RBI rule but is not one.

## Consequences
- New settings `SAKSHI_MAX_CALLS_PER_DAY` and `SAKSHI_LEXICON_PATH`, listed in
  [configuration.md](../configuration.md).
- If accepted, FR-4 should mention the lexicon pre-pass, and the label guide's "Which types v0
  detects" table should list the lexicon types as also detected deterministically, at
  `needs_human_review`.
