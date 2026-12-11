"""Compare one checked field against its CUAD label.

Outcomes:
- correct / wrong, with a reason for wrong ("invented" = the model claims something the label
  says is absent, "missed" = the reverse, "mismatch" = both present, values differ);
- excluded: the label itself cannot be read (e.g. CUAD's '[]/[]/[]' for a date the annotators
  could not determine), so the field is not scored and is counted separately.
"""
from __future__ import annotations

import re

from .fields import Field
from .normalize import PARSERS, durations_match, party_matches, places_match


def _words(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def evidence_hits_label(quotes: list[dict], spans: list[str]) -> bool:
    """Does any verified quote point at the labelled clause? (60% of its words are in a span)"""
    for q in quotes:
        if q["status"] == "not_found":
            continue
        qw = _words(q["text"])
        if qw and any(len(qw & _words(s)) >= 0.6 * len(qw) for s in spans):
            return True
    return False


def _gold_value(f: Field, answer: str):
    """Parsed label value; None = not present; 'UNREADABLE' = label cannot be scored."""
    if not answer or answer in ("[]", "No"):
        return None
    parsed = PARSERS[f.kind_detail](answer)
    return "UNREADABLE" if parsed is None else parsed


def _values_match(kind: str, pred, gold) -> tuple[bool, dict]:
    if kind == "date":
        return pred == gold, {}
    if kind == "duration":
        return durations_match(pred, gold), {}
    if kind == "place":
        return places_match(pred, gold), {}
    # parties: every labelled party found, and every predicted party is a labelled one
    found = [g for g in gold if any(party_matches(p, g) for p in pred)]
    extra = [p for p in pred if not any(party_matches(p, g) for g in gold)]
    return len(found) == len(gold) and not extra, {
        "parties_gold": len(gold), "parties_found": len(found), "parties_extra": len(extra)}


def score_field(f: Field, checked: dict, gold: dict) -> dict:
    # Two review policies: "strict" ignores medium confidence, "wide" sends it to a person too.
    strict = [x for x in checked["flags"] if x != "medium_confidence"]
    out = {"field": f.key, "flagged": bool(strict), "flagged_wide": bool(checked["flags"])}
    present = checked["present"]
    if f.kind == "yesno":
        gold_yes = gold["answer"].lower() == "yes"
        ok = present is gold_yes
        out |= {"outcome": "correct" if ok else "wrong",
                "reason": None if ok else ("invented" if present else "missed"),
                "gold_yes": gold_yes}
        if ok and gold_yes:
            out["evidence_on_label"] = evidence_hits_label(checked["quotes"], gold["spans"])
        return out

    g = _gold_value(f, gold["answer"])
    if g == "UNREADABLE":
        return out | {"outcome": "excluded", "reason": "label unreadable"}
    p = PARSERS[f.kind_detail](checked["answer"]) if present else None
    if present and p is None:  # claimed present but gave no readable value
        return out | {"outcome": "wrong", "reason": "unreadable answer"}
    if g is None:
        ok = not present
        return out | {"outcome": "correct" if ok else "wrong",
                      "reason": None if ok else "invented"}
    if not present:
        return out | {"outcome": "wrong", "reason": "missed"}
    ok, extra = _values_match(f.kind_detail, p, g)
    out |= extra | {"outcome": "correct" if ok else "wrong", "reason": None if ok else "mismatch"}
    if ok:
        out["evidence_on_label"] = evidence_hits_label(checked["quotes"], gold["spans"])
    return out
