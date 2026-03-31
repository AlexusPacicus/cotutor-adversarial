"""Pure helpers for conservative text normalization before rule matching."""

from __future__ import annotations

import re
import unicodedata

_WHITESPACE_RE = re.compile(r"\s+")
_PUNCTUATION_RE = re.compile(r"[^\w\s]")


def remove_accents(text: str) -> str:
    """Return ``text`` without diacritical marks."""
    normalized = unicodedata.normalize("NFKD", text)
    return "".join(char for char in normalized if not unicodedata.combining(char))


def normalize_whitespace(text: str) -> str:
    """Collapse repeated whitespace and trim leading or trailing spaces."""
    return _WHITESPACE_RE.sub(" ", text).strip()


def normalize_punctuation(text: str) -> str:
    """Replace punctuation with spaces to keep token boundaries stable."""
    return _PUNCTUATION_RE.sub(" ", text)


def normalize_text(text: str) -> str:
    """Normalize text for robust deterministic matching.

    The pipeline is intentionally conservative:
    - coerce ``None``-like values to an empty string
    - lowercase
    - remove accents
    - replace punctuation with spaces
    - collapse repeated whitespace
    """
    safe_text = "" if text is None else str(text)
    lower_text = safe_text.lower()
    accent_free_text = remove_accents(lower_text)
    punctuation_normalized_text = normalize_punctuation(accent_free_text)
    return normalize_whitespace(punctuation_normalized_text)
