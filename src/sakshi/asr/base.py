"""Common interface for every speech recognition backend, so models can be swapped and compared."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Protocol


@dataclass
class Segment:
    start_s: float | None
    end_s: float | None
    text: str


@dataclass
class Transcript:
    text: str
    segments: list[Segment] = field(default_factory=list)
    model: str = ""


class ASRModel(Protocol):
    name: str

    def transcribe(self, audio_path: Path) -> Transcript: ...


def as_text(out: Any) -> str:
    """Turn a model output into plain text: a string, a hypothesis with `.text`, or a list.

    Some backends (IndicConformer, SraVaani) do not document their return type, so accept the
    common shapes and fail loudly on anything else.
    """
    if isinstance(out, str):
        return out.strip()
    if isinstance(out, list | tuple):
        return " ".join(t for t in (as_text(o) for o in out) if t)
    text = getattr(out, "text", None)
    if isinstance(text, str):
        return text.strip()
    raise TypeError(f"Unexpected ASR output type: {type(out).__name__}")
