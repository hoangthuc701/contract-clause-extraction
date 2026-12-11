"""Turn model answers and CUAD labels into comparable values.

CUAD writes dates as m/d/yy, durations as free text ("successive 1 year", "90 days"), places
as names and parties as 'Name ("Alias"); Name ("Alias")'. The model is asked for ISO dates
and short durations. Each parser returns None when it cannot read the value.
"""
from __future__ import annotations

import re
from datetime import date

PERPETUAL = "perpetual"

UNIT_DAYS = {"day": 1, "business day": 1, "week": 7, "month": 30, "year": 365}
WORD_NUM = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7,
            "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "fifteen": 15,
            "thirty": 30, "sixty": 60, "ninety": 90}


def parse_date(value) -> date | str | None:
    """ISO 'YYYY-MM-DD' or CUAD 'm/d/yy' -> date; 'perpetual' -> 'perpetual'."""
    if not isinstance(value, str):
        return None
    v = value.strip().lower()
    if PERPETUAL in v:
        return PERPETUAL
    m = re.fullmatch(r"(\d{4})-(\d{1,2})-(\d{1,2})", v)
    if m:
        y, mo, d = map(int, m.groups())
    else:
        m = re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{2}|\d{4})", v)
        if not m:
            return None
        mo, d, y = map(int, m.groups())
        if y < 100:  # CUAD contracts were filed 1993-2020
            y += 2000 if y <= 40 else 1900
    try:
        return date(y, mo, d)
    except ValueError:
        return None


def parse_duration(value) -> int | str | None:
    """'successive 1 year', '90 days', 'six (6) months' -> days; 'perpetual' -> 'perpetual'."""
    if not isinstance(value, str):
        return None
    v = value.strip().lower()
    if PERPETUAL in v or "indefinite" in v:
        return PERPETUAL
    v = re.sub(r"\b(" + "|".join(WORD_NUM) + r")\b", lambda m: str(WORD_NUM[m.group(1)]), v)
    v = re.sub(r"\(\s*\d+\s*\)", " ", v) if re.search(r"\d+\s*\(\s*\d+\s*\)", v) else v
    m = re.search(r"(\d+(?:\.\d+)?)\s*(business day|day|week|month|year)s?", v)
    if not m:
        return None
    return round(float(m.group(1)) * UNIT_DAYS[m.group(2)])


def durations_match(a: int | str, b: int | str) -> bool:
    """Equal within 5%, so '12 months' (360 days) matches '1 year' (365)."""
    if isinstance(a, str) or isinstance(b, str):
        return a == b
    return abs(a - b) <= max(2, 0.05 * max(a, b))


PLACE_NOISE = r"\b(the|state|commonwealth|of|laws|law|province|country|federal|united states|usa|us)\b"


def place_key(value) -> str | None:
    if not isinstance(value, str) or not value.strip():
        return None
    v = re.sub(PLACE_NOISE, " ", value.lower())
    key = re.sub(r"[^a-z]+", "", v)
    return key or None


def places_match(a: str, b: str) -> bool:
    return a == b or (min(len(a), len(b)) >= 4 and (a in b or b in a))


PARTY_NOISE = {"inc", "incorporated", "llc", "l", "ltd", "limited", "corp", "corporation", "co",
               "company", "plc", "lp", "llp", "sa", "ag", "gmbh", "the", "and", "nv", "bv", "a",
               "an", "pty", "s", "de", "cv", "pte", "sas", "srl", "spa", "kk"}


def party_key(name: str) -> str:
    """'Corio Inc. ("CORIO")' -> 'corio'. Drops aliases, punctuation and company suffixes."""
    v = re.sub(r"\([^)]*\)|\"[^\"]*\"|“[^”]*”", " ", name.lower())
    tokens = [t for t in re.findall(r"[a-z0-9]+", v) if t not in PARTY_NOISE]
    return "".join(tokens)


def parse_parties(value) -> list[str] | None:
    """A list of names (model) or a ';'-joined CUAD label -> distinct party keys."""
    if isinstance(value, str):
        # CUAD labels sometimes carry the defined-term sentence as an extra item
        # ('individually referred to as a "Party", collectively ... "Parties"'); it is not a party.
        value = [v for v in value.split(";")
                 if not re.search(r"\b(collectively|individually|referred to as)\b", v, re.I)]
    if not isinstance(value, list):
        return None
    keys = []
    for item in value:
        k = party_key(str(item))
        if k and k not in keys:
            keys.append(k)
    return keys or None


def party_matches(a: str, b: str) -> bool:
    return a == b or (min(len(a), len(b)) >= 4 and (a in b or b in a))


# Parser for each Field.kind_detail of a value field.
PARSERS = {"date": parse_date, "duration": parse_duration, "place": place_key,
           "parties": parse_parties}
