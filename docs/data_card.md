# Data card

No dataset files are committed. Each entry says where to get the data, its licence and how it is used.
Check each licence again on download, and before sending any of its audio or text to a cloud
service (see [privacy.md](privacy.md)). Splits and tuning rules:
[evaluation_protocol.md](evaluation_protocol.md).

| Dataset | Use | Licence / access | Get it |
| --- | --- | --- | --- |
| MUCS 2021 code-switching (OpenSLR 104): Bengali-English, Hindi-English | ASR baselines, development split, fine-tuning (v1) | CC BY-SA 4.0 | <https://openslr.org/104/> |
| IndicVoices (AI4Bharat) | Conversational Bengali and Hindi speech | Gated on Hugging Face (accept terms, use HF_TOKEN) | <https://huggingface.co/datasets/ai4bharat/IndicVoices> |
| SUBESCO | Bangla anger and emotion (tone model, v1) | CC BY 4.0 | <https://doi.org/10.5281/zenodo.4526477> |
| Sakshi role-play calls (own) | End-to-end check (6-10 calls, if available) | Consent forms; not public; local processing only | Recorded by the project |
| Synthetic call transcripts (own) | Violation detection: 10 development, 30 test | Project-made; no real person's data | Written for the project |

## MUCS 2021 Bengali-English test (frozen)

- File: `Bengali-English_test.tar.gz` (606 MB) from <https://openslr.org/104/>; train is 3.9 GB.
  The Colab notebook downloads it from the OpenSLR mirror `openslr.trmal.net`; the manifest hash
  below confirms the transcripts match.
- Layout: Kaldi folder `test/transcripts/` (`text`, `wav.scp`, `segments`, ...) and 40 wav
  recordings (mono, 16-bit, 16 kHz) in `test/`.
- Manifest: `data/manifests/mucs_bn_test.csv`, 4,275 utterances, data version `10cc5154366a`.
- Frozen: never used for choosing settings. Kept unchanged.

## MUCS 2021 Bengali-English development split (planned, T5)

- Whole recordings held out from `Bengali-English_train.tar.gz` (3.9 GB), so no recording is
  shared with training data used later.
- Built on Colab only, never on the development laptop, and only after the owner approves the
  download and the dataset terms are confirmed to allow it.
- Size and recording list to be recorded here with the manifest hash.

## MUCS 2021 Hindi-English test (planned, T5)

- Same source; size, layout and data version to be recorded on download.

## Own call set (v0: 6-10 role-play calls if available; v1: 150)

- **Consent:** every speaker signs a consent form before recording. Forms are stored offline, not in git.
  Recording consent and cloud-processing consent are separate questions; without explicit
  cloud-processing consent a call is processed only on the local machine
  ([privacy.md](privacy.md)).
- **Content:** scripted scenarios, improvised by speakers; no real borrower data.
- **Labels:** see [label_guide.md](label_guide.md). v0: single annotator (preliminary). v1: a second
  person labels a sample and agreement is reported.
- **v0 use:** end-to-end check only, reported as preliminary; detection is evaluated on synthetic
  transcripts ([evaluation_protocol.md](evaluation_protocol.md)). Never sent to an external
  provider.
- **v1:** 150 calls, split by speaker, test set frozen and identified by its manifest hash.

## Known limitations

- MUCS audio comes from technical lectures, not phone calls; WER on real calls will differ.
- WER treats a Bengali word and its romanised spelling as different words.
