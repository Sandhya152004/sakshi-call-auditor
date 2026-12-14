"""ARTPARK-IISc SraVaani-1.0 through Hugging Face `trust_remote_code`.

Model card (checked 2026-12-15): https://huggingface.co/ARTPARK-IISc/SraVaani-1.0
- MIT licence; gated: accept the terms on the model page and set HF_TOKEN.
- FastConformer with a hybrid TDT-CTC decoder; TorchScript weights of about 909 MB.
- The card's example loads it with `AutoModel.from_pretrained(..., trust_remote_code=True)` and
  calls `model.transcribe(path, return_hypotheses=True)`, reading `.text` from the result.
- Bengali ("bn") is listed; the example passes no language, so the language is not chosen.

UNVERIFIED (the card does not say): how the language is decided, the exact return type of
`transcribe` (handled defensively), and whether timestamps are available. The training README
uses 16 kHz mono audio; this wrapper passes the file path and lets the model's own processor read
it. Not yet run on any audio.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sakshi.asr.base import Transcript, as_text
from sakshi.asr.registry import DEFAULT_MODELS

DEFAULT_MODEL_ID = DEFAULT_MODELS["sravaani"]


class SraVaani:
    def __init__(
        self,
        model_id: str = DEFAULT_MODEL_ID,
        language: str | None = None,
        model: Any | None = None,
    ) -> None:
        if language:
            raise ValueError(
                "SraVaani-1.0 has no documented language setting; run it without --language"
            )
        self.name = model_id
        self._model = model if model is not None else self._load_model(model_id)

    @staticmethod
    def _load_model(model_id: str):
        # Imported here so the rest of the package works without the heavy ASR extra.
        import torch
        from transformers import AutoModel

        device = "cuda" if torch.cuda.is_available() else "cpu"
        model = AutoModel.from_pretrained(model_id, trust_remote_code=True)
        return model.to(device).eval()

    def transcribe(self, audio_path: Path) -> Transcript:
        hyps = self._model.transcribe(str(audio_path), return_hypotheses=True)
        return Transcript(text=as_text(hyps), segments=[], model=self.name)
