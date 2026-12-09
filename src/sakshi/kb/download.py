"""Download the rule documents listed in kb/sources.yaml into kb/raw/ (git-ignored).

Run on your own computer:  uv run python -m sakshi.kb.download
Entries whose url starts with "TODO" are skipped and listed so you can fill them in.
"""

from __future__ import annotations

import re
import urllib.request
from pathlib import Path

import yaml

from sakshi.config import PROJECT_ROOT

SOURCES = PROJECT_ROOT / "kb" / "sources.yaml"
RAW_DIR = PROJECT_ROOT / "kb" / "raw"


def load_sources(path: Path = SOURCES) -> list[dict]:
    return yaml.safe_load(path.read_text(encoding="utf-8"))["sources"]


def _filename(source: dict) -> str:
    suffix = ".pdf" if source["url"].lower().endswith(".pdf") else ".html"
    return re.sub(r"[^a-z0-9-]", "-", source["id"].lower()) + suffix


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    todo = []
    for src in load_sources():
        url = str(src.get("url", ""))
        if not url.startswith("http"):
            todo.append(src["id"])
            continue
        target = RAW_DIR / _filename(src)
        if target.exists():
            print(f"skip  {src['id']} (already downloaded)")
            continue
        req = urllib.request.Request(url, headers={"User-Agent": "sakshi-kb/0.1 (research)"})
        with urllib.request.urlopen(req, timeout=60) as resp:  # noqa: S310 - fixed, reviewed URLs
            target.write_bytes(resp.read())
        print(f"saved {src['id']} -> {target.relative_to(PROJECT_ROOT)}")
    if todo:
        print("\nAdd official links in kb/sources.yaml for:", ", ".join(todo))


if __name__ == "__main__":
    main()
