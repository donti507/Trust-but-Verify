"""Offline FpML businessCenterScheme names, aliases and strict rejection."""
from importlib.resources import files

import pytest

from trustswap.common import normalise


def reference_rows():
    text = files("trustswap.ref").joinpath("business_centers.txt").read_text(encoding="utf-8")
    return [line.split("|") for line in text.splitlines() if line.strip() and not line.startswith("#")]


def test_complete_fpml_snapshot_and_every_alias():
    rows = reference_rows()
    assert len(rows) == len({row[0] for row in rows}) == 210
    aliases = {}
    for code, *names in rows:
        for alias in (code, *names):
            key = "".join(alias.casefold().split())
            assert key not in aliases or aliases[key] == code, f"Ambiguous alias: {alias}"
            aliases[key] = code
            assert normalise.normalise_business_centers(alias) == [code], (code, alias)
            variant = " \t" + alias.swapcase().replace(" ", "  \t") + " \n"
            assert normalise.normalise_business_centers(variant) == [code], (code, variant)


@pytest.mark.parametrize("text,expected", [
    ("New York City", ["USNY"]), ("NYC", ["USNY"]),
    ("New York, New York", ["USNY"]), ("New York, New York and NYC", ["USNY"]),
    (" new  york CITY , nyc, USNY ", ["USNY"]),
    ("TARGET2", ["EUTA"]), ("TARGET Settlement Day", ["EUTA"]),
    ("TARGET2 Settlement Day and TARGET", ["EUTA"]),
    ("Chicago", ["USCH"]), ("USCH", ["USCH"]),
    ("Sydney, Zurich and Chicago", ["AUSY", "CHZU", "USCH"]),
    ("London, United Kingdom and New York, New York", ["GBLO", "USNY"]),
    ("Port of Spain, Trinidad and Tobago and London", ["GBLO", "TTPS"]),
    ("Guatemala City", ["GTGC"]),
    ("Abu Dhabi Business Day and Abu Dhabi Settlement Day", ["AEAB", "AEAD"]),
    ("GBP-ICESWAP", ["GBP-ICESWAP"]),
])
def test_business_center_variants(text, expected):
    assert normalise.normalise_business_centers(text) == expected


@pytest.mark.parametrize("text", ["Atlantis", "USCHI", "ZZZZ", "Abu Dhabi", "", "London,", "NYC and Atlantis"])
def test_unknown_or_ambiguous_names_still_raise(text):
    with pytest.raises(ValueError, match="Unknown business center"):
        normalise.normalise_business_centers(text)


def test_business_center_reference_is_loaded(tmp_path, monkeypatch):
    reference = tmp_path / "business_centers.txt"
    reference.write_text("# fixture\nTEST|Example City|Example City, Example Country\n", encoding="utf-8")
    monkeypatch.setattr(normalise, "_BUSINESS_CENTER_CODES", reference)
    assert normalise.normalise_business_centers("Example City, Example Country and TEST") == ["TEST"]
    with pytest.raises(ValueError, match="Unknown business center"):
        normalise.normalise_business_centers("New York")
