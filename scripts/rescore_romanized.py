"""Add romanised WER/CER (ADR-0014) to existing sakshi-baseline-wer results, without rerunning ASR.

Reads a per-utterance results CSV (columns reference, hypothesis) and, if present, the summary
JSON next to it with the same name. Prints old and new corpus scores, and writes
<name>_romanized.json next to the CSV. The original files are not changed.

Example:
    uv run python scripts/rescore_romanized.py results/asr_baselines/<run>.csv
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from sakshi.eval.translit import ROMANIZER_VERSION, romanized_corpus_scores
from sakshi.eval.wer import corpus_scores


def rescore(csv_path: Path) -> dict:
    df = pd.read_csv(csv_path, dtype=str, keep_default_na=False)  # empty hypothesis stays ""
    refs, hyps = df["reference"].tolist(), df["hypothesis"].tolist()
    plain, roman = corpus_scores(refs, hyps), romanized_corpus_scores(refs, hyps)
    summary_path = csv_path.with_suffix(".json")
    original = json.loads(summary_path.read_text(encoding="utf-8")) if summary_path.exists() else {}
    return {
        # Copied from the original summary so the numbers keep their model and data version.
        **{
            k: original[k]
            for k in ("model", "language", "decoding", "data_version")
            if k in original
        },
        "per_utterance_file": csv_path.name,
        "n_utterances": len(df),
        "n_ref_words": plain.n_ref_words,
        "corpus_wer": round(plain.wer, 4),
        "corpus_cer": round(plain.cer, 4),
        "corpus_rwer": round(roman.wer, 4),
        "corpus_rcer": round(roman.cer, 4),
        "romanizer_version": ROMANIZER_VERSION,
    }


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    p.add_argument("csv", type=Path, nargs="+", help="Per-utterance results CSV(s)")
    args = p.parse_args(argv)
    for csv_path in args.csv:
        result = rescore(csv_path)
        out = csv_path.with_name(csv_path.stem + "_romanized.json")
        out.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
        print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
