"""AI4Bharat IndicConformer 600M (multilingual) through Hugging Face `trust_remote_code`.

Model card (checked 2026-12-15): https://huggingface.co/ai4bharat/indic-conformer-600m-multilingual
- MIT licence; gated: accept the terms on the model page and set HF_TOKEN.
- 22 Indian languages, Bengali is "bn"; hybrid CTC + RNNT decoder (`"ctc"` or `"rnnt"`).
- Input: mono waveform tensor of shape (1, samples) at 16 kHz.
- Runs the ONNX files in the repo, so it needs `onnxruntime` (the `asr-indic` extra) on top
  of the `asr` extra. Weights are downloaded on first use (about 2.5 GB of repo storage).

UNVERIFIED (the card does not say): the type of the returned transcription (handled
defensively by `as_text`), the longest audio it accepts, and whether it returns timestamps.
This wrapper returns no segment timestamps.
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

from sakshi.asr.base import Transcript, as_text
from sakshi.asr.registry import DEFAULT_MODELS

DEFAULT_MODEL_ID = DEFAULT_MODELS["indicconformer"]
SAMPLE_RATE = 16_000
DECODINGS = ("ctc", "rnnt")
# Language codes listed on the model card.
LANGUAGES = frozenset(
    {"as", "bn", "brx", "doi", "gu", "hi", "kn", "kok", "ks", "mai", "ml"}
    | {"mni", "mr", "ne", "or", "pa", "sa", "sat", "sd", "ta", "te", "ur"}
)


def load_audio_16k_mono(audio_path: Path):
    """Read an audio file as a float32 tensor of shape (1, samples) at 16 kHz, mono."""
    import librosa  # from the asr extra
    import torch

    wav, _ = librosa.load(str(audio_path), sr=SAMPLE_RATE, mono=True)
    return torch.from_numpy(wav).unsqueeze(0)


class IndicConformer:
    def __init__(
        self,
        model_id: str = DEFAULT_MODEL_ID,
        language: str | None = None,
        decoding: str = "ctc",
        model: Callable[..., Any] | None = None,
        audio_loader: Callable[[Path], Any] | None = None,
    ) -> None:
        if not language:
            raise ValueError("IndicConformer needs a language code, e.g. --language bn")
        if language not in LANGUAGES:
            raise ValueError(f"Language '{language}' is not on the model card: {sorted(LANGUAGES)}")
        if decoding not in DECODINGS:
            raise ValueError(f"decoding must be one of {DECODINGS}, not '{decoding}'")
        self.name = model_id
        self.language = language
        self.decoding = decoding
        self._load_audio = audio_loader or load_audio_16k_mono
        self._model = model if model is not None else self._load_model(model_id)

    @staticmethod
    def _load_model(model_id: str):
        # Imported here so the rest of the package works without the heavy ASR extra.
        from transformers import AutoModel

        return AutoModel.from_pretrained(model_id, trust_remote_code=True)

    def transcribe(self, audio_path: Path) -> Transcript:
        wav = self._load_audio(audio_path)
        out = self._model(wav, self.language, self.decoding)
        return Transcript(text=as_text(out), segments=[], model=self.name)
