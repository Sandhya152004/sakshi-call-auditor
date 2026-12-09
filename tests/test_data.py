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
