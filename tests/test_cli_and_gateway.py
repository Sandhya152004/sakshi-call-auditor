"""End-to-end tests with fakes: no models, GPUs or API keys needed."""

import json
import sys
import types
from pathlib import Path

import pandas as pd
import pytest

from sakshi import cli
from sakshi.asr.base import Transcript
from sakshi.llm.gateway import LLMConfig, complete


class FakeASR:
    name = "fake/asr"

    def transcribe(self, audio_path: Path) -> Transcript:
        # Gets one word wrong in utterance "b" only.
        return Transcript(text="pay the money today" if "b" in audio_path.stem else "আপনার loan")


def test_baseline_wer_end_to_end(tmp_path, monkeypatch):
    manifest = tmp_path / "m.csv"
    pd.DataFrame(
        {
            "id": ["a", "b"],
            "audio_path": [str(tmp_path / "a.wav"), str(tmp_path / "b.wav")],
            "text": ["আপনার loan", "pay the amount today"],
        }
    ).to_csv(manifest, index=False)
    monkeypatch.setattr(cli, "get_asr", lambda *a, **k: FakeASR())

    out = tmp_path / "results"
    cli.baseline_wer_main(
        ["--manifest", str(manifest), "--model", "fake/asr", "--out-dir", str(out)]
    )

    summary = json.loads(next(out.glob("*.json")).read_text(encoding="utf-8"))
    assert summary["n_utterances"] == 2
    assert summary["corpus_wer"] == pytest.approx(1 / 6, abs=1e-4)
    assert summary["english_share_ref"] == pytest.approx(5 / 6, abs=1e-3)
    per_utt = pd.read_csv(out / summary["per_utterance_file"])
    assert list(per_utt["id"]) == ["a", "b"]


def _fake_litellm(fail_models: set[str]):
    mod = types.ModuleType("litellm")

    class RateLimitError(Exception):
        pass

    def completion(model, **_):
        if model in fail_models:
            raise ConnectionError(f"{model} is down")
        msg = types.SimpleNamespace(content=f"answer from {model}")
        return types.SimpleNamespace(choices=[types.SimpleNamespace(message=msg)])

    mod.RateLimitError = RateLimitError
    mod.completion = completion
    return mod


def test_gateway_falls_back_to_next_model(monkeypatch):
    monkeypatch.setitem(sys.modules, "litellm", _fake_litellm({"first/model"}))
    cfg = LLMConfig(profiles={"dev": {"judge": ["first/model", "second/model"]}})
    out = complete([{"role": "user", "content": "hi"}], role="judge", profile="dev", config=cfg)
    assert out == "answer from second/model"


def test_gateway_raises_when_all_fail(monkeypatch):
    monkeypatch.setitem(sys.modules, "litellm", _fake_litellm({"only/model"}))
    cfg = LLMConfig(profiles={"dev": {"judge": ["only/model"]}})
    with pytest.raises(RuntimeError, match="All models failed"):
        complete([{"role": "user", "content": "hi"}], role="judge", profile="dev", config=cfg)
