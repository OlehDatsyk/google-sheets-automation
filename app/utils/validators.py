"""Small validation helpers shared across services."""

from __future__ import annotations

import re

_SPREADSHEET_ID_PATTERN = re.compile(r"^[a-zA-Z0-9_-]{20,60}$")
_A1_RANGE_PATTERN = re.compile(r"^[A-Za-z]+[0-9]+(:[A-Za-z]+[0-9]+)?$")


def is_valid_spreadsheet_id(value: str) -> bool:
    """Return True if the value looks like a plausible Google Sheets ID."""
    return bool(_SPREADSHEET_ID_PATTERN.match(value.strip()))


def is_valid_a1_range(value: str) -> bool:
    """Return True if the value looks like a valid A1 notation range, e.g. 'A1:D10'."""
    return bool(_A1_RANGE_PATTERN.match(value.strip()))


def safe_float(value: str, default: float = 0.0) -> float:
    """Parse a string as a float, stripping common formatting characters."""
    cleaned = value.replace(",", "").replace("$", "").replace("%", "").strip()
    try:
        return float(cleaned)
    except ValueError:
        return default
