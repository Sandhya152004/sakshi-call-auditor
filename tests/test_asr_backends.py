"""IndicConformer and SraVaani wrappers, tested with fakes: no downloads, torch or GPU."""

import json
import types
from pathlib import Path

import pandas as pd
import pytest

from sakshi import cli
from sakshi.asr import get_asr
from sakshi.asr.base import Transcript, as_text
from sakshi.asr.indic_conformer import IndicConformer
from sakshi.asr.registry import DEFAULT_MODELS
from sakshi.asr.sravaani import SraVaani


class FakeIndicModel:
    """Mimics model(wav, lang, decoding) from the IndicConformer model card."""

    def __init__(self, output="আপনার loan টা আজকে pay করুন "):
        self.output = output
        self.calls = []

    def __call__(self, wav, lang, decoding):
        self.calls.append((wav, lang, decoding))
        return self.output


def test_as_text_accepts_common_output_shapes():
    hyp = types.SimpleNamespace(text=" আজকে payment ")
    assert as_text(" আজকে ") == "আজকে"
    assert as_text(hyp) == "আজকে payment"
    assert as_text([hyp]) == "আজকে payment"
    assert as_text(("আজকে", "", "payment")) == "আজকে payment"
    with pytest.raises(TypeError):
        as_text(42)


def test_indicconformer_passes_language_and_decoding():
    model = FakeIndicModel()
    asr = IndicConformer(
        language="bn", decoding="rnnt", model=model, audio_loader=lambda p: f"wav:{p.name}"
    )
    out = asr.transcribe(Path("clip.wav"))
    assert model.calls == [("wav:clip.wav", "bn", "rnnt")]
    assert out == Transcript(
        text="আপনার loan টা আজকে pay করুন",
        segments=[],
        model="ai4bharat/indic-conformer-600m-multilingual",
    )


@pytest.mark.parametrize(
    "kwargs",
    [{}, {"language": "xx"}, {"language": "bn", "decoding": "beam"}],
)
def test_indicconformer_rejects_bad_settings(kwargs):
    with pytest.raises(ValueError):
        IndicConformer(model=FakeIndicModel(), audio_loader=str, **kwargs)


def test_sravaani_reads_hypothesis_text():
    seen = {}

    class FakeSraVaani:
        def transcribe(self, path, return_hypotheses):
            seen["args"] = (path, return_hypotheses)
            return [types.SimpleNamespace(text="আমি slides দেখছি")]

    asr = SraVaani(model=FakeSraVaani())
    out = asr.transcribe(Path("a.wav"))
    assert seen["args"] == (str(Path("a.wav")), True)
    assert out.text == "আমি slides দেখছি"
    assert out.model == "ARTPARK-IISc/SraVaani-1.0"


def test_sravaani_refuses_a_language_it_cannot_honour():
    with pytest.raises(ValueError):
        SraVaani(language="bn", model=object())


def test_registry_builds_backends_with_default_model_ids(monkeypatch):
    # Replace the loaders so no download happens.
    monkeypatch.setattr(IndicConformer, "_load_model", staticmethod(lambda _id: FakeIndicModel()))
    monkeypatch.setattr(SraVaani, "_load_model", staticmethod(lambda _id: object()))
    assert get_asr("indicconformer", language="bn").name == DEFAULT_MODELS["indicconformer"]
    assert get_asr("sravaani").name == DEFAULT_MODELS["sravaani"]
    assert get_asr("indicconformer", model_id="my/model", language="bn").name == "my/model"


def test_cli_uses_backend_default_model_and_records_decoding(tmp_path, monkeypatch):
    manifest = tmp_path / "m.csv"
    row = {"id": ["a"], "audio_path": [str(tmp_path / "a.wav")], "text": ["আপনার loan"]}
    pd.DataFrame(row).to_csv(manifest, index=False)
    seen = {}

    def fake_get_asr(backend, model_id=None, **kwargs):
        seen.update(backend=backend, model_id=model_id, kwargs=kwargs)
        return IndicConformer(
            model_id=model_id,
            model=FakeIndicModel("আপনার loan"),
            audio_loader=lambda p: None,
            **kwargs,
        )

    monkeypatch.setattr(cli, "get_asr", fake_get_asr)
    out = tmp_path / "results"
    cli.baseline_wer_main(
        ["--manifest", str(manifest), "--backend", "indicconformer", "--language", "bn"]
        + ["--out-dir", str(out)]
    )

    # The Whisper default (SAKSHI_ASR_MODEL) must not leak into another backend.
    assert seen["model_id"] == DEFAULT_MODELS["indicconformer"]
    assert seen["kwargs"] == {"language": "bn", "decoding": "ctc"}
    summary = json.loads(next(out.glob("*.json")).read_text(encoding="utf-8"))
    assert summary["model"] == DEFAULT_MODELS["indicconformer"]
    assert summary["backend"] == "indicconformer"
    assert summary["decoding"] == {"language": "bn", "decoding": "ctc"}
    assert summary["corpus_wer"] == 0.0
