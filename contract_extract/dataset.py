"""Build the dev/test splits from CUAD v1 and load them.

Labels come from CUAD's master_clauses.csv: the answer column, and the clause text column
(a list of spans; '<omitted>' joins the parts of a non-contiguous span). Contracts whose PDF
has no text layer are left out and listed, since this pipeline reads the text layer only.
"""
from __future__ import annotations

import ast
import csv
import json
import os
import random
from pathlib import Path

from .fields import FIELDS
from .pdf_text import has_text_layer, norm, read_pages

ROOT = Path(__file__).resolve().parent.parent
CUAD_DIR = Path(os.getenv("CUAD_DIR", ROOT / "data" / "raw" / "CUAD_v1"))
SPLIT_DIR = ROOT / "data" / "splits"
SEED = 20261211
SIZES = {"dev": 30, "test": 60}


def _spans(cell: str) -> list[str]:
    try:
        items = ast.literal_eval(cell) if cell.strip().startswith("[") else []
    except (ValueError, SyntaxError):
        items = []
    return [p.strip() for s in items for p in str(s).split("<omitted>") if p.strip()]


def _pdf_index() -> dict[str, Path]:
    """CUAD's CSV and its PDF file names differ in punctuation ('&', apostrophes), so match
    on letters and digits."""
    index = {}
    for path in (CUAD_DIR / "full_contract_pdf").rglob("*"):
        if path.suffix.lower() == ".pdf":
            index[norm(path.stem)] = path
    return index


def prepare() -> dict:
    csv.field_size_limit(10**9)
    with open(CUAD_DIR / "master_clauses.csv", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    pdfs = _pdf_index()
    usable, skipped = [], []
    for row in sorted(rows, key=lambda r: r["Filename"]):
        path = pdfs.get(norm(Path(row["Filename"]).stem))
        if path is None:
            skipped.append({"file": row["Filename"], "reason": "pdf not found"})
            continue
        pages = read_pages(path)
        if not has_text_layer(pages):
            skipped.append({"file": row["Filename"], "reason": "no text layer (scan)"})
            continue
        gold = {f.key: {"answer": row[f.cuad_answer].strip(), "spans": _spans(row[f.cuad])}
                for f in FIELDS}
        usable.append({"file": str(path.relative_to(CUAD_DIR)).replace("\\", "/"),
                       "pages": len(pages), "gold": gold})
    random.Random(SEED).shuffle(usable)
    SPLIT_DIR.mkdir(parents=True, exist_ok=True)
    start = 0
    for split, n in SIZES.items():
        with open(SPLIT_DIR / f"{split}.jsonl", "w", encoding="utf-8") as out:
            for i, doc in enumerate(usable[start:start + n], 1):
                out.write(json.dumps({"id": f"{split}-{i:03d}", **doc}) + "\n")
        start += n
    (SPLIT_DIR / "skipped.json").write_text(json.dumps(skipped, indent=1), encoding="utf-8")
    return {"usable": len(usable), "skipped": len(skipped), **SIZES}


def load(split: str) -> list[dict]:
    with open(SPLIT_DIR / f"{split}.jsonl", encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def pages_for(doc: dict) -> list[str]:
    return read_pages(CUAD_DIR / doc["file"])
