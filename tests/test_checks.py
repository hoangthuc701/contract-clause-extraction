"""Deterministic parts: label/answer parsing, quote location, scoring."""
from datetime import date

from contract_extract.extract import parse_reply
from contract_extract.fields import BY_KEY
from contract_extract.normalize import (durations_match, parse_date, parse_duration,
                                        parse_parties, place_key, places_match)
from contract_extract.pdf_text import norm
from contract_extract.scoring import score_field
from contract_extract.verify import check_field, locate

PAGES = ["THIS AGREEMENT is made on May 8, 2014 between Acme Corp. (\"Acme\") and Beta, LLC.",
         "12. Governing Law. This Agreement shall be governed by the laws of the State of "
         "New York.\n13. Assign-\nment. Neither party may assign this Agreement without consent."]
PN = [norm(p) for p in PAGES]


def test_dates():
    assert parse_date("5/8/14") == date(2014, 5, 8)
    assert parse_date("10/29/99") == date(1999, 10, 29)
    assert parse_date("2014-05-08") == date(2014, 5, 8)
    assert parse_date("Perpetual") == "perpetual"
    assert parse_date("06/[]/2010") is None


def test_durations():
    assert parse_duration("successive 1 year") == 365
    assert parse_duration("six (6) months") == 180
    assert parse_duration("90 days") == 90
    assert parse_duration("perpetual") == "perpetual"
    assert durations_match(parse_duration("12 months"), parse_duration("1 year"))
    assert not durations_match(parse_duration("30 days"), parse_duration("60 days"))


def test_places_and_parties():
    assert places_match(place_key("the State of New York"), place_key("New York"))
    assert not places_match(place_key("New York"), place_key("Delaware"))
    assert parse_parties('Corio Inc. ("CORIO"); Commerce One, Inc. ("COMMERCE ONE")') == [
        "corio", "commerceone"]


def test_locate_across_line_breaks_and_pages():
    assert locate("Neither party may assign this Agreement without consent", PN) == 2
    assert locate("13. Assignment. Neither party", PN) == 2          # hyphenated line break
    assert locate("THIS AGREEMENT is made ... between Acme Corp.", PN) == 1  # shortened with '...'
    assert locate("between Acme Corp. ... Beta, LLC", PN) is None     # a piece too short to trust
    assert locate("Either party may assign freely", PN) is None


def test_check_field_corrects_page_and_flags_invented_quote():
    f = BY_KEY["governing_law"]
    out = check_field(f, {"present": True, "answer": "New York", "confidence": "high",
                          "quotes": [{"page": 1, "text": "governed by the laws of the State of New York"}]}, PN)
    assert out["quotes"][0]["status"] == "page_corrected" and out["quotes"][0]["page"] == 2
    assert out["flags"] == []
    out = check_field(f, {"present": True, "answer": "Delaware", "confidence": "high",
                          "quotes": [{"page": 2, "text": "governed by the laws of Delaware"}]}, PN)
    assert "quote_not_found" in out["flags"]
    out = check_field(f, {"present": True, "answer": "New York", "quotes": []}, PN)
    assert "no_quote" in out["flags"]


def test_scoring_outcomes():
    f = BY_KEY["anti_assignment"]
    checked = {"present": True, "answer": None, "flags": [],
               "quotes": [{"text": "Neither party may assign this Agreement without consent",
                           "status": "ok"}]}
    gold = {"answer": "Yes", "spans": ["Neither party may assign this Agreement without consent."]}
    s = score_field(f, checked, gold)
    assert s["outcome"] == "correct" and s["evidence_on_label"]
    s = score_field(f, checked, {"answer": "No", "spans": []})
    assert s["outcome"] == "wrong" and s["reason"] == "invented"
    d = BY_KEY["agreement_date"]
    s = score_field(d, {"present": True, "answer": "2014-05-08", "flags": [], "quotes": []},
                    {"answer": "06/[]/2010", "spans": []})
    assert s["outcome"] == "excluded"


def test_medium_confidence_only_counts_for_the_wide_review_policy():
    f = BY_KEY["exclusivity"]
    gold = {"answer": "No", "spans": []}
    s = score_field(f, {"present": False, "answer": None, "flags": ["medium_confidence"],
                        "quotes": []}, gold)
    assert not s["flagged"] and s["flagged_wide"]
    s = score_field(f, {"present": False, "answer": None, "flags": ["low_confidence"],
                        "quotes": []}, gold)
    assert s["flagged"] and s["flagged_wide"]


def test_parse_reply_tolerates_fences():
    assert parse_reply('```json\n{"fields": {"parties": {"present": true}}}\n```') == {
        "parties": {"present": True}}
