# 16. Indic ASR backends loaded through Hugging Face remote code

Date: 2026-12-15 · Status: **proposed** (for Sandhya to accept) · Implementation: done in
`feat/asr-backends`; not yet run on audio

Numbering: 0014 and 0015 are proposed on the unmerged branches `feat/translit-metric` and
`feat/kb-bm25`.

## Context
ADR-0003 asks for several ASR models to be compared before one is fine-tuned. The registry had
slots for IndicConformer, SraVaani and Maya Transcribe. The roadmap expected IndicConformer to need
NeMo, a heavy dependency. Model cards checked on 2026-12-15:

| Slot | Model id | Licence / access | How the card loads it |
| --- | --- | --- | --- |
| `indicconformer` | `ai4bharat/indic-conformer-600m-multilingual` | MIT, gated (accept terms, HF token) | `AutoModel.from_pretrained(..., trust_remote_code=True)`; `model(wav, "bn", "ctc"/"rnnt")`, 16 kHz mono tensor; ONNX files, `onnxruntime==1.20.1` |
| `sravaani` | `ARTPARK-IISc/SraVaani-1.0` | MIT, gated | `AutoModel.from_pretrained(..., trust_remote_code=True)`; `model.transcribe(path, return_hypotheses=True)`; TorchScript weights (~909 MB) |
| `maya-transcribe` | not found | — | No public speech-to-text model of this name was found; Maya Research publishes TTS models |

Sources: <https://huggingface.co/ai4bharat/indic-conformer-600m-multilingual>,
<https://huggingface.co/ARTPARK-IISc/SraVaani-1.0>, <https://github.com/AI4Bharat/IndicConformerASR>,
<https://github.com/ARTPARK-Speech-Models/SraVaani>.

## Decision (proposed)
- Load both models the way their cards do, through transformers with `trust_remote_code=True`,
  instead of NeMo. They only need the existing `asr` extra plus a small `asr-indic` extra
  (`onnx`, `onnxruntime`, pinned to 1.20.1 as on the IndicConformer card).
- Read audio with librosa (already in the `asr` extra) at 16 kHz mono instead of the card's
  torchaudio. This avoids depending on torchaudio's changing audio-loading backends. The
  resampler differs slightly from torchaudio's, which does not matter for 16 kHz MUCS audio.
- IndicConformer needs an explicit `--language`. SraVaani rejects `--language`, because its card
  documents no language setting.
- Leave `maya-transcribe` as a stub marked UNVERIFIED until the owner names the exact model.

## Consequences
- `trust_remote_code=True` runs Python code from the model repository. Use it only on Colab or
  Kaggle, or locally on public data. To guard against later changes to that code, a `revision`
  (commit hash) could be pinned once a run has worked. Not done yet.
- Both repos are gated: each user must accept the terms and set `HF_TOKEN`.
- Unconfirmed until the first run: the return types (handled defensively by `asr.base.as_text`),
  the longest audio accepted, whether ONNX Runtime uses the GPU, and timestamps. Neither wrapper
  returns segment timestamps yet, so the Day 6 work on timestamped call transcripts still
  depends on Whisper.
