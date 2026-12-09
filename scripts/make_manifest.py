"""Convert a downloaded dataset folder into a manifest CSV (id, audio_path, text).

Examples:
    # MUCS 2021 Bengali-English test (Kaldi folder with a segments file):
    uv run python scripts/make_manifest.py kaldi data/raw/mucs_bn/test/transcripts
        data/manifests/mucs_bn_test.csv --audio-root data/raw/mucs_bn/test
        --segments-dir data/processed/mucs_bn_test
    uv run python scripts/make_manifest.py pairs data/raw/my_calls data/manifests/my_calls.csv
"""

from __future__ import annotations

import argparse
from pathlib import Path

from sakshi.data import manifest_from_kaldi, manifest_from_pairs, manifest_hash


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    p.add_argument("layout", choices=["kaldi", "pairs"])
    p.add_argument("folder", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--audio-root", type=Path, default=None, help="Kaldi: base for relative paths")
    p.add_argument(
        "--segments-dir",
        type=Path,
        default=None,
        help="Kaldi with a segments file: folder to write one wav per utterance into",
    )
    p.add_argument("--audio-ext", default=".wav", help="Pairs: audio file extension")
    args = p.parse_args()

    if args.layout == "kaldi":
        df = manifest_from_kaldi(args.folder, args.audio_root, args.segments_dir)
    else:
        df = manifest_from_pairs(args.folder, args.audio_ext)

    missing = [a for a in df["audio_path"] if not Path(a).exists()]
    args.out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(args.out, index=False)
    print(f"Wrote {len(df)} rows to {args.out} (data version {manifest_hash(df)})")
    if missing:
        print(f"Warning: {len(missing)} audio files not found, e.g. {missing[0]}")


if __name__ == "__main__":
    main()
