"""Command-line entry points."""

from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd
from tqdm import tqdm

from sakshi.asr import available_backends, get_asr
from sakshi.config import get_settings
from sakshi.data import load_manifest, manifest_hash
from sakshi.eval.wer import corpus_scores, english_share, utterance_scores


def baseline_wer_main(argv: list[str] | None = None) -> None:
    """Run one ASR model over a manifest and write per-utterance and summary results."""
    settings = get_settings()
    p = argparse.ArgumentParser(description="Baseline WER/CER for an ASR model on a manifest.")
    p.add_argument("--manifest", type=Path, required=True, help="CSV with id,audio_path,text")
    p.add_argument("--backend", default=settings.asr_backend, choices=available_backends())
    p.add_argument("--model", default=settings.asr_model, help="Model id for the backend")
    p.add_argument("--language", default=None, help="Force a language code; default: detect")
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

    kwargs = {}
    if args.backend == "whisper-hf":
        kwargs = {
            "language": args.language,
            "compression_ratio_threshold": args.compression_ratio_threshold,
            "seed": args.seed,
        }
    asr = get_asr(args.backend, model_id=args.model, **kwargs)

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
    safe_model = args.model.replace("/", "__")
    args.out_dir.mkdir(parents=True, exist_ok=True)
    per_utt = args.out_dir / f"{safe_model}_{data_version}_{stamp}.csv"
    results.to_csv(per_utt, index=False)

    summary = {
        "model": args.model,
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


def kb_eval_main(argv: list[str] | None = None) -> None:
    """Evaluate rule retrieval (recall@k, MRR) on the knowledge-base question set."""
    from sakshi.kb.chunk import RAW_DIR, kb_version, load_chunks
    from sakshi.kb.evaluate import QUESTIONS, evaluate, load_questions, questions_version
    from sakshi.kb.retrieve import BM25Retriever

    settings = get_settings()
    p = argparse.ArgumentParser(description="Retrieval recall@k and MRR on kb/eval questions.")
    p.add_argument("--questions", type=Path, default=QUESTIONS)
    p.add_argument("--raw-dir", type=Path, default=RAW_DIR, help="Downloaded RBI documents")
    p.add_argument("--split", default=None, help="Only questions of this split (dev or test)")
    p.add_argument("-k", type=int, default=3)
    p.add_argument("--out-dir", type=Path, default=settings.results_dir / "kb_eval")
    args = p.parse_args(argv)

    chunks = load_chunks(args.raw_dir)
    if not chunks:
        raise SystemExit(f"No documents in {args.raw_dir}: run `python -m sakshi.kb.download`")
    questions = load_questions(args.questions)
    if args.split:
        questions = [q for q in questions if q.split == args.split]
    retriever = BM25Retriever(chunks)
    result = evaluate(retriever, questions, k=args.k)
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    summary = {
        **retriever.params,
        "kb_version": kb_version(chunks),
        "n_chunks": len(chunks),
        "sources": sorted({c.source_id for c in chunks}),
        "questions_file": str(args.questions),
        "data_version": questions_version(args.questions),
        "split": args.split or "all",
        "created_utc": stamp,
        **result,
    }
    args.out_dir.mkdir(parents=True, exist_ok=True)
    out = args.out_dir / f"{retriever.name}_{summary['kb_version']}_{stamp}.json"
    out.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    brief = {k: v for k, v in summary.items() if k != "questions"}
    print(json.dumps(brief, indent=2, ensure_ascii=False))
    print(f"written {out}")
