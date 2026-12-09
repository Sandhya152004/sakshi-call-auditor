# Label guide (draft v0)

Each violation is labelled with a start and end time, a type, the exact words (if spoken) and the
speaker. Label what is said or done, not what you think was meant. When unsure, label it and add a
note; do not skip it.

Verify each definition against the official RBI text in `kb/` before the test set is frozen.

| Type (`ViolationType`) | Label when | Example (code-mixed) | Evidence |
| --- | --- | --- | --- |
| `call_outside_hours` | Call starts before 8:00 or after 19:00 local time | — | metadata |
| `threat_or_intimidation` | Threat of harm, arrest, seizure or consequences beyond lawful recovery | "Kal police niye aschi" | text, tone |
| `abusive_language` | Insults, slurs, swearing at the borrower | — | text |
| `false_or_misleading_claim` | False statements about law, dues, legal action or the caller's authority | "Apnar naam e FIR hoye geche" (when untrue) | text |
| `third_party_contact` | Discussing the debt with, or threatening to call, family, employer or neighbours | "Apnar office e phone korbo" | text |
| `privacy_or_humiliation` | Threats to shame publicly, share details, post on social media | — | text |
| `no_identification` | Caller does not say who they are or which lender they represent | — | text |
| `excessive_calling` | Repeated calls beyond reasonable frequency (needs call log) | — | metadata |
| `aggressive_tone` | Shouting, sustained raised voice, talking over the borrower | — | tone |
| `other` | Anything else that seems unfair; describe it in the note | — | any |

## Clean calls

At least a third of the test set must be calls with no violation, so false alarms can be measured.
