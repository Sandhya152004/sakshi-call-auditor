import importlib.util
import json
from pathlib import Path

import pandas as pd
import pytest

_SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "rescore_romanized.py"
_spec = importlib.util.spec_from_file_location("rescore_romanized", _SCRIPT)
rescore_romanized = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rescore_romanized)


def test_rescore_adds_romanised_scores_and_keeps_versions(tmp_path):
    csv = tmp_path / "run.csv"
    pd.DataFrame(
        {
            "id": ["a", "b"],
            "reference": ["bank er plan", "আমার টাকা"],
            "hypothesis": ["ব্যাংক এর প্ল্যান", ""],  # empty hypothesis: all deletions
        }
    ).to_csv(csv, index=False)
    csv.with_suffix(".json").write_text(
        json.dumps({"model": "m", "data_version": "abc123", "language": "bn"}), encoding="utf-8"
    )

    rescore_romanized.main([str(csv)])

    out = json.loads((tmp_path / "run_romanized.json").read_text(encoding="utf-8"))
    assert out["model"] == "m" and out["data_version"] == "abc123"
    assert out["n_ref_words"] == 5
    assert out["corpus_wer"] == pytest.approx(1.0)  # 3 wrong script + 2 deleted
    assert out["corpus_rwer"] == pytest.approx(2 / 5)  # only the deletions remain
    assert out["romanizer_version"] == "1"
