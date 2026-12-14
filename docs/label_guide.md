# Label guide (draft v0)

Each violation is labelled with a start and end time, a type, the exact words (if spoken) and the
speaker (`collector` or `borrower`; v0 has no diarization, so the human label is the only speaker
information). Label what is said or done, not what you think was meant. When unsure, label it and
add a note; do not skip it.

Each type will map to one or more rule ids in [rules_catalog.md](rules_catalog.md) (filled in T3).
Verify each definition against the official RBI text before the test set is frozen; where the
2022 instructions and the 2026 amendment (effective 1 January 2027) differ, label against the
version in force on the call's date.

| Type (`ViolationType`) | Label when | Example (code-mixed) | Evidence |
| --- | --- | --- | --- |
| `call_outside_hours` | Call starts outside the permitted calling hours of the rule version in force (the code currently uses 8:00-19:00; to be confirmed from the official text in T3) | — | metadata |
| `threat_or_intimidation` | Threat of harm, arrest, seizure or consequences beyond lawful recovery | "Kal police niye aschi" | text, tone |
| `abusive_language` | Insults, slurs, swearing at the borrower | — | text |
| `false_or_misleading_claim` | False statements about law, dues, legal action or the caller's authority | "Apnar naam e FIR hoye geche" (when untrue) | text |
| `third_party_contact` | Discussing the debt with, or threatening to call, family, employer or neighbours | "Apnar office e phone korbo" | text |
| `privacy_or_humiliation` | Threats to shame publicly, share details, post on social media | — | text |
| `no_identification` | Caller does not say who they are or which lender they represent | — | text |
| `excessive_calling` | Repeated calls beyond a limit stated in the official text (needs call log). If the text gives no measurable limit, do not invent one: add a note instead | — | metadata |
| `aggressive_tone` | Shouting, sustained raised voice, talking over the borrower | — | tone |
| `other` | Anything else that seems unfair; describe it in the note | — | any |

## Which types v0 detects

| Detected automatically in v0 | Labelled, but not detected in v0 |
| --- | --- |
| `call_outside_hours`; `excessive_calling` only if a measurable limit exists; `threat_or_intimidation`, `abusive_language`, `false_or_misleading_claim`, `third_party_contact`, `privacy_or_humiliation`, `no_identification` (LLM step) | `aggressive_tone` (needs tone features, v1); `other` |

Labelling every type now keeps the test set usable for v1.

## Clean calls

At least a third of the test set must be calls with no violation, so false alarms can be measured.
The development set also includes clean calls.
