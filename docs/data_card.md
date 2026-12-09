# Data card

No dataset files are committed. Each entry says where to get the data, its licence and how it is used.
Check each licence again on download.

| Dataset | Use | Licence / access | Get it |
| --- | --- | --- | --- |
| MUCS 2021 code-switching (OpenSLR 104): Bengali-English, Hindi-English | ASR baselines and fine-tuning | CC BY-SA 4.0 | <https://openslr.org/104/> |
| IndicVoices (AI4Bharat) | Conversational Bengali and Hindi speech | Gated on Hugging Face (accept terms, use HF_TOKEN) | <https://huggingface.co/datasets/ai4bharat/IndicVoices> |
| SUBESCO | Bangla anger and emotion (tone model, v1) | CC BY 4.0 | <https://doi.org/10.5281/zenodo.4526477> |
| Sakshi role-play calls (own) | Violation test set | Consent forms; not public | Recorded by the project |

## Own call test set (v0: 30 calls, v1: 150)

- **Consent:** every speaker signs a consent form before recording. Forms are stored offline, not in git.
- **Content:** scripted scenarios, improvised by speakers; no real borrower data.
- **Labels:** see [label_guide.md](label_guide.md). A second person labels a sample; agreement is reported.
- **Splits:** by speaker. The test set is frozen and identified by its manifest hash.

## Known limitations

- MUCS audio comes from technical lectures, not phone calls; WER on real calls will differ.
- WER treats a Bengali word and its romanised spelling as different words.
