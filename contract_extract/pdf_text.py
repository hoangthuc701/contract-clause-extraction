"""PDF -> per-page text, and the text normalisation used to check quotes against it."""
from __future__ import annotations

import logging
import re
from pathlib import Path

from pypdf import PdfReader

logging.getLogger("pypdf").setLevel(logging.ERROR)  # malformed-xref warnings are noise here

# Below this many letters/digits the PDF is treated as a scan with no text layer.
MIN_TEXT_CHARS = 2000


def read_pages(path: str | Path) -> list[str]:
    """Text of each page, in order. Pages with no text layer come back as ''."""
    return [page.extract_text() or "" for page in PdfReader(str(path)).pages]


def norm(text: str) -> str:
    """Lowercase letters and digits only.

    PDF text layers break lines mid-word, drop or double spaces and swap quote styles, so a
    quote is compared on its letters and digits alone.
    """
    return re.sub(r"[^a-z0-9]+", "", text.lower())


def has_text_layer(pages: list[str]) -> bool:
    return len(norm(" ".join(pages))) >= MIN_TEXT_CHARS


def numbered(pages: list[str]) -> str:
    """The document as the model sees it: every page under a '=== Page N ===' marker."""
    return "\n\n".join(f"=== Page {i} ===\n{t.strip()}" for i, t in enumerate(pages, 1))
