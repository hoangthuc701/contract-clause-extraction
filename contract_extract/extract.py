"""One model call per contract: every field, each with a verbatim quote and its page."""
from __future__ import annotations

import json
import time

from . import llm
from .fields import FIELDS
from .pdf_text import numbered

PROMPT_VERSION = "v2"

SYSTEM = """You review commercial contracts. You read the whole contract and answer a fixed list \
of questions. Every answer must be backed by text copied from the contract.

Rules:
- Quotes are copied character for character from the contract, from the page they appear on \
(pages are marked "=== Page N ==="). Do not paraphrase, fix typos or join text from different \
places into one quote. Keep each quote under 60 words; quote the sentence that decides the answer.
- At most 2 quotes per field.
- If the contract does not contain the clause or the value, set "present": false, "answer": null \
and "quotes": []. Saying a clause is absent is a valid, expected answer. Never guess.
- For yes/no questions, "present": true means the clause exists; "answer" stays null.
- "confidence": "high" when the text is unambiguous, "medium" when you had to interpret, "low" \
when the wording is unclear, the text looks garbled, or the value had to be computed from \
missing information.
- Reply with one JSON object and nothing else."""


def _questions() -> str:
    return "\n".join(f'- "{f.key}" ({f.kind}): {f.question}' for f in FIELDS)


SCHEMA = """{"fields": {
  "parties": {"present": true, "answer": ["Acme Corp.", "Beta Labs, LLC"], "confidence": "high",
              "quotes": [{"page": 1, "text": "..."}]},
  "agreement_date": {"present": true, "answer": "2014-05-08", "confidence": "high", "quotes": [...]},
  "exclusivity": {"present": false, "answer": null, "confidence": "high", "quotes": []},
  ... every other question key ...
}}"""


def build_messages(pages: list[str]) -> list[dict]:
    user = (f"Questions:\n{_questions()}\n\nReply shape (one entry per question key):\n"
            f"{SCHEMA}\n\nContract:\n\n{numbered(pages)}")
    return [{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}]


def parse_reply(text: str) -> dict:
    """The {"fields": {...}} object from a reply, tolerating code fences and stray prose."""
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end <= start:
        raise ValueError("no JSON object in reply")
    data = json.loads(text[start:end + 1])
    fields = data.get("fields", data)
    if not isinstance(fields, dict):
        raise ValueError("'fields' is not an object")
    return fields


def extract(pages: list[str], settings: llm.Settings) -> dict:
    """Run the model on one contract.

    Returns the parsed fields plus usage. A reply that is not valid JSON gets one repair
    request; if that fails too, the error is recorded and fields is empty (nothing is dropped
    silently: every field then counts as unanswered).
    """
    messages = build_messages(pages)
    t0 = time.perf_counter()
    text, tin, tout = llm.complete(settings, messages)
    calls, error = 1, None
    try:
        fields = parse_reply(text)
    except (ValueError, json.JSONDecodeError) as e:
        repair = messages + [
            {"role": "assistant", "content": text},
            {"role": "user", "content": f"That reply was not valid JSON ({e}). Send the same "
                                        "answers again as one valid JSON object, nothing else."},
        ]
        text, tin2, tout2 = llm.complete(settings, repair)
        tin, tout, calls = tin + tin2, tout + tout2, 2
        try:
            fields = parse_reply(text)
        except (ValueError, json.JSONDecodeError) as e2:
            fields, error = {}, f"unparseable reply: {e2}"
    return {"fields": fields, "raw": text, "error": error, "calls": calls,
            "tokens_in": tin, "tokens_out": tout,
            "latency_s": round(time.perf_counter() - t0, 2)}
