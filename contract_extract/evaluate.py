"""Run a split, cache every model reply, score against CUAD and write a report.

Model replies are cached in runs/, so scoring changes can be re-applied without new API calls
(`--rescore`). The test split is meant to be run once: a second run needs --force.
"""
from __future__ import annotations

import json
import statistics
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from . import dataset, llm
from .extract import PROMPT_VERSION, extract
from .fields import FIELDS
from .scoring import score_field
from .verify import check_contract

ROOT = Path(__file__).resolve().parent.parent
RUNS, REPORTS = ROOT / "runs", ROOT / "reports"


def _tag(split: str, settings: llm.Settings) -> str:
    return f"{split}-{settings.model.replace('/', '_')}-{PROMPT_VERSION}"


def _run_one(doc: dict, settings: llm.Settings) -> dict:
    try:
        result = extract(dataset.pages_for(doc), settings)
    except Exception as e:  # a failed call is a result too: every field counts as unanswered
        result = {"fields": {}, "raw": "", "error": f"{type(e).__name__}: {e}"[:300],
                  "calls": 0, "tokens_in": 0, "tokens_out": 0, "latency_s": None}
    return {"id": doc["id"], **result}


def run(split: str, workers: int = 4, force: bool = False, only: list[str] | None = None) -> Path:
    settings = llm.Settings.from_env()
    docs = [d for d in dataset.load(split) if not only or d["id"] in only]
    cache = RUNS / f"{_tag(split, settings)}{'-partial' if only else ''}.jsonl"
    if split == "test" and cache.exists() and not force:
        raise SystemExit(f"{cache.name} exists: the test split is run once. Use --rescore, "
                         "or --force if you really mean to spend the held-out set again.")
    RUNS.mkdir(exist_ok=True)
    with ThreadPoolExecutor(workers) as pool:
        results = list(pool.map(lambda d: _run_one(d, settings), docs))
    with open(cache, "w", encoding="utf-8") as out:
        for r in results:
            out.write(json.dumps(r, ensure_ascii=False) + "\n")
    return cache


def score(split: str, cache: Path) -> dict:
    settings = llm.Settings.from_env()
    docs = {d["id"]: d for d in dataset.load(split)}
    replies = [json.loads(l) for l in cache.read_text(encoding="utf-8").splitlines() if l]
    per_doc = []
    for r in replies:
        doc = docs[r["id"]]
        checked = check_contract(r["fields"], dataset.pages_for(doc))
        scored = [score_field(f, checked[f.key], doc["gold"][f.key]) | {
            "gold": doc["gold"][f.key]["answer"], "pred": checked[f.key]["answer"],
            "present": checked[f.key]["present"], "flags": checked[f.key]["flags"]}
            for f in FIELDS]
        per_doc.append({"id": r["id"], "file": doc["file"], "pages": doc["pages"],
                        "error": r["error"], "checked": checked, "fields": scored,
                        "tokens_in": r["tokens_in"], "tokens_out": r["tokens_out"],
                        "latency_s": r["latency_s"]})
    return {"split": split, "model": settings.model, "prompt": PROMPT_VERSION,
            "summary": summarize(per_doc, settings), "docs": per_doc}


def _pct(a: int, b: int) -> str:
    return f"{100 * a / b:.1f}%" if b else "n/a"


def _policy(per_doc: list[dict], fields: list[dict], wrong: list[dict], key: str, sfx: str) -> dict:
    """What one review policy catches and what it costs."""
    clean_docs = [d for d in per_doc if not any(f[key] for f in d["fields"])]
    return {
        f"wrong_fields_flagged{sfx}": f"{sum(f[key] for f in wrong)} of {len(wrong)}",
        f"correct_fields_flagged{sfx}": _pct(sum(f[key] for f in fields if f["outcome"] == "correct"),
                                             len(fields) - len(wrong)),
        f"straight_through_contracts{sfx}": _pct(len(clean_docs), len(per_doc)),
        f"straight_through_with_a_wrong_field{sfx}": sum(
            any(f["outcome"] == "wrong" for f in d["fields"]) for d in clean_docs),
    }


def summarize(per_doc: list[dict], settings: llm.Settings) -> dict:
    fields = [f for d in per_doc for f in d["fields"] if f["outcome"] != "excluded"]
    wrong = [f for f in fields if f["outcome"] == "wrong"]
    by_field = {}
    for spec in FIELDS:
        fs = [f for d in per_doc for f in d["fields"] if f["field"] == spec.key]
        scored = [f for f in fs if f["outcome"] != "excluded"]
        by_field[spec.key] = {
            "scored": len(scored), "correct": sum(f["outcome"] == "correct" for f in scored),
            "invented": sum(f.get("reason") == "invented" for f in scored),
            "missed": sum(f.get("reason") == "missed" for f in scored),
            "mismatch": sum(f.get("reason") in ("mismatch", "unreadable answer") for f in scored),
            "excluded": len(fs) - len(scored)}
    yn = [f for f in fields if "gold_yes" in f]
    tp = sum(f["gold_yes"] and f["outcome"] == "correct" for f in yn)
    fp = sum(not f["gold_yes"] and f["outcome"] == "wrong" for f in yn)
    fn = sum(f["gold_yes"] and f["outcome"] == "wrong" for f in yn)
    quotes = [q for d in per_doc for c in d["checked"].values() for q in c["quotes"]]
    with_ev = [f for f in fields if "evidence_on_label" in f]
    lat =sorted(d["latency_s"] for d in per_doc if d["latency_s"] is not None)
    tin = statistics.mean(d["tokens_in"] for d in per_doc) if per_doc else 0
    tout = statistics.mean(d["tokens_out"] for d in per_doc) if per_doc else 0
    return {
        "contracts": len(per_doc), "failed_runs": sum(bool(d["error"]) for d in per_doc),
        "fields_scored": len(fields), "field_accuracy": _pct(len(fields) - len(wrong), len(fields)),
        "excluded_labels": sum(v["excluded"] for v in by_field.values()),
        "yesno_precision": _pct(tp, tp + fp), "yesno_recall": _pct(tp, tp + fn),
        "invented": sum(v["invented"] for v in by_field.values()),
        "evidence_on_labelled_clause": _pct(sum(f["evidence_on_label"] for f in with_ev), len(with_ev)),
        "quotes": len(quotes), "quotes_ok": sum(q["status"] == "ok" for q in quotes),
        "quotes_page_corrected": sum(q["status"] == "page_corrected" for q in quotes),
        "quotes_not_found": sum(q["status"] == "not_found" for q in quotes),
        **_policy(per_doc, fields, wrong, "flagged", ""),
        **_policy(per_doc, fields, wrong, "flagged_wide", "_wide"),
        "tokens_in_mean": round(tin), "tokens_out_mean": round(tout),
        "cost_per_contract_usd": settings.cost(tin, tout),
        "latency_p50_s": round(statistics.median(lat), 1) if lat else None,
        "latency_max_s": round(lat[-1], 1) if lat else None,
        "by_field": by_field,
    }
