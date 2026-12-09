"""Dataset manifests: one row per utterance with an audio path and its reference transcript.

Every evaluation reads a manifest CSV (columns: id, audio_path, text), so any dataset can be
used once converted. Two converters are provided:

* Kaldi-style folders (a `text` file and a `wav.scp` file), a common layout for speech corpora.
* Folders of paired files (`clip.wav` next to `clip.txt`).

Check the layout of each dataset after download and pick the converter that matches.
"""

from __future__ import annotations

import hashlib
from pathlib import Path

import pandas as pd

MANIFEST_COLUMNS = ["id", "audio_path", "text"]


def _read_kaldi_map(path: Path) -> dict[str, str]:
    mapping: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        key, _, value = line.partition(" ")
        mapping[key] = value.strip()
    return mapping


def manifest_from_kaldi(folder: Path, audio_root: Path | None = None) -> pd.DataFrame:
    """Build a manifest from a Kaldi-style folder containing `text` and `wav.scp`.

    Relative audio paths in wav.scp are resolved against audio_root (default: folder).
    Entries whose wav.scp value is a command pipeline (ending in '|') are skipped.
    """
    texts = _read_kaldi_map(folder / "text")
    wavs = _read_kaldi_map(folder / "wav.scp")
    root = audio_root or folder
    rows = []
    for utt_id, text in texts.items():
        wav = wavs.get(utt_id)
        if not wav or wav.endswith("|"):
            continue
        audio = Path(wav)
        if not audio.is_absolute():
            audio = root / audio
        rows.append({"id": utt_id, "audio_path": str(audio), "text": text})
    return pd.DataFrame(rows, columns=MANIFEST_COLUMNS)


def manifest_from_pairs(folder: Path, audio_ext: str = ".wav") -> pd.DataFrame:
    """Build a manifest from audio files that each have a same-named .txt transcript."""
    rows = []
    for audio in sorted(folder.rglob(f"*{audio_ext}")):
        txt = audio.with_suffix(".txt")
        if txt.exists():
            rows.append(
                {
                    "id": audio.stem,
                    "audio_path": str(audio),
                    "text": txt.read_text(encoding="utf-8").strip(),
                }
            )
    return pd.DataFrame(rows, columns=MANIFEST_COLUMNS)


def load_manifest(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, dtype=str, keep_default_na=False)
    missing = set(MANIFEST_COLUMNS) - set(df.columns)
    if missing:
        raise ValueError(f"Manifest {path} is missing columns: {sorted(missing)}")
    return df[MANIFEST_COLUMNS]


def manifest_hash(df: pd.DataFrame) -> str:
    """Short, stable fingerprint of a manifest (ids + reference texts) to version results."""
    h = hashlib.sha256()
    for row in df.sort_values("id").itertuples(index=False):
        h.update(f"{row.id}\t{row.text}\n".encode())
    return h.hexdigest()[:12]
