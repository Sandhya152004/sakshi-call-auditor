"""Command-line entry points."""

from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd
from tqdm import tqdm

from sakshi.asr import available_backends, get_asr
from sakshi.asr.registry import DEFAULT_MODELS
from sakshi.config import get_settings
from sakshi.data import load_manifest, manifest_hash
from sakshi.eval.wer import corpus_scores, english_share, utterance_scores


def baseline_wer_main(argv: list[str] | None = None) -> None:
    """Run one ASR model over a manifest and write per-utterance and summary results."""
    settings = get_settings()
    p = argparse.ArgumentParser(description="Baseline WER/CER for an ASR model on a manifest.")
    p.add_argument("--manifest", type=Path, required=True, help="CSV with id,audio_path,text")
    p.add_argument("--backend", default=settings.asr_backend, choices=available_backends())
    p.add_argument(
        "--model",
        default=None,
        help="Model id for the backend; default: SAKSHI_ASR_MODEL for the default backend, "
        "otherwise the backend's own default model",
    )
    p.add_argument(
        "--language",
        default=None,
        help="Force a language code; default: detect. indicconformer requires it (e.g. bn); "
        "sravaani does not accept it",
    )
    p.add_argument(
        "--decoding",
        choices=["ctc", "rnnt"],
        default="ctc",
        help="indicconformer only: CTC or RNNT decoder (default ctc)",
    )
    p.add_argument(
        "--compression-ratio-threshold",
        type=float,
        default=None,
        help="whisper-hf: re-decode outputs that compress above this (repetition loops) at "
        "higher temperatures; default off. Use about 4.0 for Bengali, not Whisper's usual 1.35",
    )
    p.add_argument("--seed", type=int, default=0, help="Seed for sampled (fallback) decoding")
    p.add_argument("--limit", type=int, default=None, help="Score only the first N utterances")
    p.add_argument("--out-dir", type=Path, default=settings.results_dir / "asr_baselines")
    args = p.parse_args(argv)

    df = load_manifest(args.manifest)
    if args.limit:
        df = df.head(args.limit)
    data_version = manifest_hash(df)

    model_id = args.model
    if model_id is None:
        model_id = settings.asr_model if args.backend == settings.asr_backend else None
    model_id = model_id or DEFAULT_MODELS.get(args.backend)

    kwargs: dict = {}
    if args.backend == "whisper-hf":
        kwargs = {
            "language": args.language,
            "compression_ratio_threshold": args.compression_ratio_threshold,
            "seed": args.seed,
        }
    elif args.backend == "indicconformer":
        kwargs = {"language": args.language, "decoding": args.decoding}
    elif args.backend == "sravaani":
        kwargs = {"language": args.language}
    asr = get_asr(args.backend, model_id=model_id, **kwargs)
    model_id = model_id or asr.name

    rows = []
    for row in tqdm(df.itertuples(index=False), total=len(df), desc=asr.name):
        hyp = asr.transcribe(Path(row.audio_path)).text
        s = utterance_scores(row.text, hyp)
        rows.append(
            {
                "id": row.id,
                "reference": row.text,
                "hypothesis": hyp,
                "wer": round(s.wer, 4),
                "cer": round(s.cer, 4),
                "english_share_ref": round(english_share(row.text), 3),
            }
        )

    results = pd.DataFrame(rows)
    corpus = corpus_scores(results["reference"].tolist(), results["hypothesis"].tolist())
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    safe_model = model_id.replace("/", "__")
    args.out_dir.mkdir(parents=True, exist_ok=True)
    per_utt = args.out_dir / f"{safe_model}_{data_version}_{stamp}.csv"
    results.to_csv(per_utt, index=False)

    summary = {
        "model": model_id,
        "backend": args.backend,
        # Decoding settings, so runs of the same model can be told apart.
        "language": args.language or "auto",
        "decoding": kwargs,
        "manifest": str(args.manifest),
        "data_version": data_version,
        "n_utterances": len(results),
        "n_ref_words": corpus.n_ref_words,
        "corpus_wer": round(corpus.wer, 4),
        "corpus_cer": round(corpus.cer, 4),
        # Word-weighted share of Latin-script words over all references (code-mixing level).
        "english_share_ref": round(english_share(" ".join(results["reference"])), 3),
        "created_utc": stamp,
        "per_utterance_file": per_utt.name,
    }
    (args.out_dir / f"{safe_model}_{data_version}_{stamp}.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary, indent=2))
