import wave
from pathlib import Path

import pandas as pd
import pytest

from sakshi.data import (
    load_manifest,
    manifest_from_kaldi,
    manifest_from_pairs,
    manifest_hash,
)


def test_manifest_from_kaldi(tmp_path: Path):
    (tmp_path / "text").write_text("u1 আপনার loan বাকি\nu2 pay today\nu3 missing audio\n", "utf-8")
    absolute = tmp_path / "elsewhere" / "u2.wav"  # absolute on every OS, Windows included
    (tmp_path / "wav.scp").write_text(f"u1 audio/u1.wav\nu2 {absolute}\n", "utf-8")
    df = manifest_from_kaldi(tmp_path)
    assert list(df["id"]) == ["u1", "u2"]
    assert df.loc[0, "audio_path"] == str(tmp_path / "audio" / "u1.wav")
    assert df.loc[1, "audio_path"] == str(absolute)
    assert df.loc[0, "text"] == "আপনার loan বাকি"


def test_manifest_from_pairs(tmp_path: Path):
    (tmp_path / "a.wav").write_bytes(b"")
    (tmp_path / "a.txt").write_text("hello", "utf-8")
    (tmp_path / "b.wav").write_bytes(b"")  # no transcript: skipped
    df = manifest_from_pairs(tmp_path)
    assert list(df["id"]) == ["a"]


def test_load_manifest_checks_columns(tmp_path: Path):
    bad = tmp_path / "bad.csv"
    pd.DataFrame({"id": ["x"], "text": ["y"]}).to_csv(bad, index=False)
    with pytest.raises(ValueError, match="audio_path"):
        load_manifest(bad)


def test_manifest_hash_is_order_independent():
    a = pd.DataFrame({"id": ["1", "2"], "audio_path": ["p", "q"], "text": ["x", "y"]})
    b = a.iloc[::-1].reset_index(drop=True)
    assert manifest_hash(a) == manifest_hash(b)
    c = a.copy()
    c.loc[0, "text"] = "changed"
    assert manifest_hash(a) != manifest_hash(c)


def _write_wav(path: Path, n_frames: int, rate: int = 16000) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        # Each frame stores its own index, so cut boundaries can be checked exactly.
        w.writeframes(b"".join(i.to_bytes(2, "little") for i in range(n_frames)))


def test_manifest_from_kaldi_with_segments(tmp_path: Path):
    kaldi, audio, cuts = tmp_path / "kaldi", tmp_path / "audio", tmp_path / "cuts"
    _write_wav(audio / "rec1.wav", n_frames=300, rate=100)  # 3 seconds at 100 Hz
    kaldi.mkdir()
    (kaldi / "wav.scp").write_text("rec1 rec1.wav\nrec2 rec2.wav\n", "utf-8")
    (kaldi / "segments").write_text(
        "u1 rec1 0.0 1.0\nu2 rec1 1.5 2.5\nu3 rec2 0.0 1.0\nu4 rec1 2.0 3.0\n", "utf-8"
    )
    (kaldi / "text").write_text("u1 আপনার loan\nu2 pay today\nu3 no audio\n", "utf-8")

    df = manifest_from_kaldi(kaldi, audio_root=audio, segments_dir=cuts)

    assert list(df["id"]) == ["u1", "u2"]  # u3: recording missing; u4: no transcript
    assert df.loc[1, "audio_path"] == str(cuts / "u2.wav")
    with wave.open(str(cuts / "u2.wav"), "rb") as w:
        assert (w.getframerate(), w.getnframes()) == (100, 100)
        assert int.from_bytes(w.readframes(1), "little") == 150


def test_manifest_from_kaldi_segments_need_output_dir(tmp_path: Path):
    for name in ("text", "wav.scp", "segments"):
        (tmp_path / name).write_text("", "utf-8")
    with pytest.raises(ValueError, match="segments_dir"):
        manifest_from_kaldi(tmp_path)
