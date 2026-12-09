"""Whisper-family models through the Hugging Face transformers pipeline.

Needs the `asr` extra: `uv sync --extra asr`. Runs on CPU (slow) or a GPU (Colab/Kaggle).
"""

from __future__ import annotations

from pathlib import Path

from sakshi.asr.base import Segment, Transcript


class HFWhisper:
    def __init__(
        self,
        model_id: str = "openai/whisper-large-v3-turbo",
        language: str | None = None,
        chunk_length_s: int = 30,
    ) -> None:
        # Imported here so the rest of the package works without the heavy ASR extra.
        import torch
        from transformers import pipeline

        device = 0 if torch.cuda.is_available() else -1
        dtype = torch.float16 if torch.cuda.is_available() else torch.float32
        self.name = model_id
        self._language = language  # None = let the model detect it (useful for code-mixing)
        self._pipe = pipeline(
            "automatic-speech-recognition",
            model=model_id,
            torch_dtype=dtype,
            device=device,
            chunk_length_s=chunk_length_s,
        )

    def transcribe(self, audio_path: Path) -> Transcript:
        generate_kwargs = {"task": "transcribe"}
        if self._language:
            generate_kwargs["language"] = self._language
        out = self._pipe(str(audio_path), return_timestamps=True, generate_kwargs=generate_kwargs)
        segments = [
            Segment(start_s=c["timestamp"][0], end_s=c["timestamp"][1], text=c["text"].strip())
            for c in out.get("chunks", [])
        ]
        return Transcript(text=out["text"].strip(), segments=segments, model=self.name)
