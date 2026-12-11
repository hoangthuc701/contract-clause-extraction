"""Check every quote against the PDF text and decide which fields need a person.

The model's citations are claims. A quote is accepted only if its letters and digits occur
in the document; a quote found on another page has its page number corrected. A field is
flagged for review when its evidence does not hold up or its answer cannot be read.
"""
from __future__ import annotations

import re

from .fields import FIELDS, Field
from .normalize import PARSERS
from .pdf_text import norm

# Pieces shorter than this, after normalisation, are too short to locate on their own.
MIN_PIECE = 12


def locate(quote: str, pages_norm: list[str]) -> int | None:
    """1-based page where the quote's text starts, or None if it is not in the document.

    A quote the model shortened with '...' is accepted if every piece is found, in order.
    """
    pieces = [norm(p) for p in re.split(r"\.\.\.|…|\[\.\.\.\]", quote)]
    pieces = [p for p in pieces if p]
    if not pieces or (len(pieces) > 1 and any(len(p) < MIN_PIECE for p in pieces)):
        return None
    full = "".join(pages_norm)
    starts = [0]
    for t in pages_norm:
        starts.append(starts[-1] + len(t))
    pos = 0
    first = None
    for p in pieces:
        hit = full.find(p, pos)
        if hit < 0:
            return None
        first = hit if first is None else first
        pos = hit + len(p)
    return next(i for i in range(len(pages_norm)) if starts[i + 1] > first) + 1


def check_field(f: Field, pred: dict | None, pages_norm: list[str]) -> dict:
    """Verify one field's quotes and list its flags."""
    if not isinstance(pred, dict):
        return {"present": None, "answer": None, "quotes": [], "flags": ["missing_in_reply"]}
    present = pred.get("present") is True
    quotes, flags = [], []
    for q in pred.get("quotes") or []:
        if not isinstance(q, dict) or not str(q.get("text", "")).strip():
            continue
        claimed = q.get("page")
        found = locate(str(q["text"]), pages_norm)
        status = ("not_found" if found is None else
                  "ok" if found == claimed else "page_corrected")
        quotes.append({"text": q["text"], "page": found or claimed, "claimed_page": claimed,
                       "status": status})
    if present and not quotes:
        flags.append("no_quote")
    if any(q["status"] == "not_found" for q in quotes):
        flags.append("quote_not_found")
    confidence = str(pred.get("confidence", "")).lower()
    if confidence in ("low", "medium"):
        flags.append(f"{confidence}_confidence")
    answer = pred.get("answer")
    if present and f.kind == "value" and PARSERS[f.kind_detail](answer) is None:
        flags.append("unreadable_answer")
    return {"present": present, "answer": answer, "confidence": pred.get("confidence"),
            "quotes": quotes, "flags": flags}


def check_contract(fields: dict, pages: list[str]) -> dict:
    pages_norm = [norm(t) for t in pages]
    return {f.key: check_field(f, fields.get(f.key), pages_norm) for f in FIELDS}
