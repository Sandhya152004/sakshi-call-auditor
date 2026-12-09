"""Whisper-family models through the Hugging Face transformers pipeline.

Needs the `asr` extra: `uv sync --extra asr`. Runs on CPU (slow) or a GPU (Colab/Kaggle).
"""

from __future__ import annotations

from pathlib import Path

from sakshi.asr.base import Segment, Transcript

# Whisper's temperature fallback schedule (paper, section 3.8).
FALLBACK_TEMPERATURES = (0.0, 0.2, 0.4, 0.6, 0.8, 1.0)


def generate_kwargs(
    language: str | None = None, compression_ratio_threshold: float | None = None
) -> dict:
    """Decoding options passed to Whisper's generate().

    With compression_ratio_threshold set, an output whose token ids compress better than the
    threshold (a sign of repetition loops) is decoded again at the next, higher temperature.
    Whisper's usual 1.35 is far too low for Bengali: its byte-level tokens make even correct
    references compress up to ~2.7x, while loops on MUCS Bengali compress above 6x.
    """
    kwargs: dict = {"task": "transcribe"}
    if language:
        kwargs["language"] = language
    if compression_ratio_threshold is not None:
        kwargs["temperature"] = FALLBACK_TEMPERATURES
        kwargs["compression_ratio_threshold"] = compression_ratio_threshold
    return kwargs


class HFWhisper:
    def __init__(
        self,
        model_id: str = "openai/whisper-large-v3-turbo",
        language: str | None = None,
        chunk_length_s: int = 30,
        compression_ratio_threshold: float | None = None,
        seed: int = 0,
    ) -> None:
        # Imported here so the rest of the package works without the heavy ASR extra.
        import torch
        from transformers import pipeline, set_seed

        set_seed(seed)  # temperature fallback samples, so fix the seed for repeatable runs
        device = 0 if torch.cuda.is_available() else -1
        dtype = torch.float16 if torch.cuda.is_available() else torch.float32
        self.name = model_id
        # language None = let the model detect it.
        self._generate_kwargs = generate_kwargs(language, compression_ratio_threshold)
        self._pipe = pipeline(
            "automatic-speech-recognition",
            model=model_id,
            torch_dtype=dtype,
            device=device,
            chunk_length_s=chunk_length_s,
        )

    def transcribe(self, audio_path: Path) -> Transcript:
        out = self._pipe(
            str(audio_path), return_timestamps=True, generate_kwargs=dict(self._generate_kwargs)
        )
        segments = [
            Segment(start_s=c["timestamp"][0], end_s=c["timestamp"][1], text=c["text"].strip())
            for c in out.get("chunks", [])
        ]
        return Transcript(text=out["text"].strip(), segments=segments, model=self.name)
