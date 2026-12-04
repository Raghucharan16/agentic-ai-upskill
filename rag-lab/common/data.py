"""Load the sample corpus and eval set."""
import json
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"


def load_corpus():
    """[{'source': 'refunds.md', 'text': '...'}, ...]"""
    return [
        {"source": p.name, "text": p.read_text(encoding="utf-8")}
        for p in sorted((DATA / "corpus").glob("*.md"))
    ]


def load_eval_set():
    lines = (DATA / "eval_set.jsonl").read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines if line.strip()]
