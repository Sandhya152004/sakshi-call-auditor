"""Dataset manifests: one row per utterance with an audio path and its reference transcript.

Every evaluation reads a manifest CSV (columns: id, audio_path, text), so any dataset can be
used once converted. Two converters are provided:

* Kaldi-style folders (a `text` file and a `wav.scp` file, optionally a `segments` file), a
  common layout for speech corpora such as MUCS 2021.
* Folders of paired files (`clip.wav` next to `clip.txt`).

Check the layout of each dataset after download and pick the converter that matches.
"""

from __future__ import annotations

import hashlib
import wave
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


def _resolve_wav(wav: str | None, root: Path) -> Path | None:
    if not wav or wav.endswith("|"):
        return None
    audio = Path(wav)
    return audio if audio.is_absolute() else root / audio


def cut_wav(src: Path, dst: Path, start_s: float, end_s: float) -> None:
    """Copy the [start_s, end_s) slice of a PCM wav file to dst, keeping its format."""
    with wave.open(str(src), "rb") as w:
        rate = w.getframerate()
        first = min(int(round(start_s * rate)), w.getnframes())
        last = min(int(round(end_s * rate)), w.getnframes())
        w.setpos(first)
        frames = w.readframes(max(last - first, 0))
        params = w.getparams()
    dst.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(dst), "wb") as out:
        out.setparams(params)
        out.writeframes(frames)


def manifest_from_kaldi(
    folder: Path, audio_root: Path | None = None, segments_dir: Path | None = None
) -> pd.DataFrame:
    """Build a manifest from a Kaldi-style folder containing `text` and `wav.scp`.

    Relative audio paths in wav.scp are resolved against audio_root (default: folder).
    Entries whose wav.scp value is a command pipeline (ending in '|') are skipped.

    If the folder also has a `segments` file (utt_id recording_id start end), wav.scp lists whole
    recordings: each utterance is cut into its own wav under segments_dir (required then), so the
    manifest still has one audio file per utterance. Existing cut files are reused.
    """
    texts = _read_kaldi_map(folder / "text")
    wavs = _read_kaldi_map(folder / "wav.scp")
    root = audio_root or folder
    segments_file = folder / "segments"
    rows = []
    if not segments_file.exists():
        for utt_id, text in texts.items():
            audio = _resolve_wav(wavs.get(utt_id), root)
            if audio is not None:
                rows.append({"id": utt_id, "audio_path": str(audio), "text": text})
        return pd.DataFrame(rows, columns=MANIFEST_COLUMNS)

    if segments_dir is None:
        raise ValueError(f"{segments_file} exists: pass segments_dir to cut utterances into.")
    for utt_id, value in _read_kaldi_map(segments_file).items():
        rec_id, start, end = value.split()
        source = _resolve_wav(wavs.get(rec_id), root)
        if utt_id not in texts or source is None or not source.exists():
            continue
        clip = segments_dir / f"{utt_id}.wav"
        if not clip.exists():
            cut_wav(source, clip, float(start), float(end))
        rows.append({"id": utt_id, "audio_path": str(clip), "text": texts[utt_id]})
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
