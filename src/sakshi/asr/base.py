"""Common interface for every speech recognition backend, so models can be swapped and compared."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Protocol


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
