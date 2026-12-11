"""Markdown report of a scored run: headline numbers, per-field table, every disagreement."""
from __future__ import annotations

import json
from pathlib import Path

LABELS = {
    "field_accuracy": "field accuracy (against CUAD labels as given)",
    "yesno_precision": "yes/no clauses: precision", "yesno_recall": "yes/no clauses: recall",
    "invented": "fields where the model claimed a clause or value the label says is absent",
    "evidence_on_labelled_clause": "correct answers whose quote points at the labelled clause",
    "quotes_not_found": "quotes not found in the PDF text",
    "quotes_page_corrected": "quotes found on a different page than cited (page fixed)",
    "wrong_fields_flagged": "strict review: wrong fields flagged",
    "correct_fields_flagged": "strict review: correct fields flagged (review cost)",
    "straight_through_contracts": "strict review: contracts with no flag at all",
    "straight_through_with_a_wrong_field": "... of which contain a wrong field (escaped)",
    "wrong_fields_flagged_wide": "wide review (+ medium confidence): wrong fields flagged",
    "correct_fields_flagged_wide": "wide review: correct fields flagged (review cost)",
    "straight_through_contracts_wide": "wide review: contracts with no flag at all",
    "straight_through_with_a_wrong_field_wide": "... of which contain a wrong field (escaped)",
}


def _short(v, n: int = 70) -> str:
    s = json.dumps(v, ensure_ascii=False) if not isinstance(v, str) else v
    return (s[:n] + "…" if len(s) > n else s).replace("|", "/").replace("\n", " ")


def write(result: dict, path: Path) -> None:
    s = result["summary"]
    lines = [f"# Eval: {result['split']}, {result['model']}, prompt {result['prompt']}", "",
             f"{s['contracts']} contracts, {s['failed_runs']} failed runs, "
             f"{s['fields_scored']} fields scored, {s['excluded_labels']} excluded "
             "(label unreadable).", "", "| metric | value |", "|---|---|"]
    for key, label in LABELS.items():
        lines.append(f"| {label} | {s[key]} |")
    cost = s["cost_per_contract_usd"]
    lines += [f"| quotes checked | {s['quotes']} ({s['quotes_ok']} on the cited page) |",
              f"| tokens in / out per contract | {s['tokens_in_mean']} / {s['tokens_out_mean']} |",
              f"| cost per contract | {'n/a' if cost is None else f'${cost:.4f}'} |",
              f"| latency p50 / max | {s['latency_p50_s']} s / {s['latency_max_s']} s |", "",
              "## By field", "", "| field | scored | correct | invented | missed | wrong value | excluded |",
              "|---|---|---|---|---|---|---|"]
    for key, v in s["by_field"].items():
        acc = f"{v['correct']} ({100 * v['correct'] / v['scored']:.0f}%)" if v["scored"] else "0"
        lines.append(f"| {key} | {v['scored']} | {acc} | {v['invented']} | {v['missed']} | "
                     f"{v['mismatch']} | {v['excluded']} |")
    lines += ["", "## Every disagreement", "",
              "| doc | field | label | model | why | flagged |", "|---|---|---|---|---|---|"]
    for d in result["docs"]:
        if d["error"]:
            lines.append(f"| {d['id']} | (all) | | | run failed: {_short(d['error'])} | |")
        for f in d["fields"]:
            if f["outcome"] == "wrong":
                pred = f["pred"] if f["present"] else "(absent)"
                if f["field"] in ("parties",) or "gold_yes" not in f:
                    gold = f["gold"] or "(absent)"
                else:
                    gold, pred = ("yes" if f["gold_yes"] else "no"), ("yes" if f["present"] else "no")
                lines.append(f"| {d['id']} | {f['field']} | {_short(gold)} | {_short(pred)} | "
                             f"{f['reason']} | {', '.join(f['flags']) or 'no'} |")
    path.parent.mkdir(exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
