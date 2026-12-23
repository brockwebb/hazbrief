# ruff: noqa: E501  (docstring and comments kept whole)
"""HB-220: the pitch deck is held to its file record.

The pitch deck (`docs/submission/pitch_deck.pdf` and `.html`) is made by hand from
`docs/submission/pitch_src/`, so nothing here rebuilds it; these tests hold it to its record
(`docs/submission/pitch_deck.accepted.yaml`): each file is the recorded bytes, every number the
deck prints is still in the held file it was read from, the times it prints are the recorded
runs', and the PDF has its 15 pages.
"""

from __future__ import annotations

import hashlib
import html
import re
from pathlib import Path

import pytest
import yaml

REPO = Path(__file__).resolve().parents[1]
RECORD = REPO / "docs" / "submission" / "pitch_deck.accepted.yaml"
PDF = REPO / "docs" / "submission" / "pitch_deck.pdf"
HTML = REPO / "docs" / "submission" / "pitch_deck.html"
DISCLAIMER = (
    "The views expressed are the author's own and do not necessarily represent the views of "
    "the U.S. Census Bureau or the U.S. Department of Commerce."
)


def _record() -> dict:
    return yaml.safe_load(RECORD.read_text(encoding="utf-8"))


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _html_text() -> str:
    """The deck's visible text: no style or script, no tags, entities resolved."""
    raw = HTML.read_text(encoding="utf-8")
    raw = re.sub(r"<(script|style)\b[^>]*>.*?</\1>", " ", raw, flags=re.S | re.I)
    text = html.unescape(re.sub(r"<[^>]+>", " ", raw))
    return re.sub(r"\s+", " ", text)


def _readme_tool_rows() -> int:
    """The rows of README's Tools table (its first table after `## Tools`)."""
    section = (REPO / "README.md").read_text(encoding="utf-8").split("\n## Tools\n", 1)
    assert len(section) == 2, "README has no '## Tools' section"
    rows = []
    for line in section[1].splitlines():
        if line.startswith("|"):
            rows.append(line)
        elif rows:
            break
    return len(rows[2:])  # the header and its rule are not tools


ALL_FILES = [f["path"] for f in _record()["files"] + _record()["sources"]]


@pytest.mark.parametrize("rel", ALL_FILES)
def test_each_file_is_the_accepted_bytes(rel: str) -> None:
    want = {f["path"]: f["sha256"] for f in _record()["files"] + _record()["sources"]}
    path = REPO / rel
    assert path.is_file(), f"{rel} is not in the tree"
    assert _sha256(path) == want[rel], f"{rel} is not the accepted file"


def test_the_record_says_when_the_deck_was_first_shown_and_revised() -> None:
    # revised for publication: the record no longer names who accepted it or in what session
    acc = _record()["accepted"]
    assert acc == {"first_shown": "2026-11-22", "revised": "2026-12-23"}
    assert "Revised 23 December 2026" in _html_text()


def test_slide_1_carries_the_disclaimer() -> None:
    slides = HTML.read_text(encoding="utf-8").split('<section class="s">')[1:]
    assert len(slides) == 15
    assert DISCLAIMER in html.unescape(slides[0])


def test_the_times_it_prints_are_the_recorded_runs() -> None:
    runs = _record()["times"]
    first = [r["first_cloud_s"] / 60 for r in runs]
    last = [r["last_section_s"] / 60 for r in runs]
    assert round(min(first) * 2) / 2 == 1.5 and round(max(first)) == 3
    assert round(min(last)) == 11 and round(max(last)) == 18
    assert (
        "the first gas cloud in 1.5 to 3 minutes, everything in 11 to 18"
        in _html_text()
    )


def test_the_cloud_slide_states_its_result() -> None:
    text = _html_text()
    assert "In that one trial our gas cloud read low, by about three times." in text
    assert (
        "It still needs more work to be validated, with more experts in the field."
        in text
    )


@pytest.mark.parametrize("n", _record()["numbers"], ids=lambda n: n["printed"])
def test_each_number_is_printed_and_still_held(n: dict) -> None:
    assert n["printed"] in _html_text(), f"the deck no longer prints {n['printed']!r}"
    held = REPO / n["file"]
    assert held.is_file(), f"{n['file']} is gone"
    if n["match"] == "exact":
        assert n["held"] in held.read_text(encoding="utf-8"), (
            f"{n['file']} no longer holds {n['held']!r}"
        )
    elif n["match"] == "rounded":
        # The deck prints "about 66" a day; base_rates.tsv holds 66.5, which is 24,265 / 365
        # = 66.48 at one decimal. The printed whole number is within half a unit of the held
        # value, and 24,265 / 365 rounds to 66.
        assert re.search(rf"\t{re.escape(n['held'])}\t", held.read_text("utf-8")), (
            f"{n['file']} no longer holds {n['held']!r}"
        )
        assert abs(float(n["printed"]) - float(n["held"])) <= 0.5
        assert round(24265 / 365) == int(n["printed"])
    elif n["match"] == "count":
        # "Seven tools": README's Tools table has one row per tool.
        words = {"Seven": 7}
        assert _readme_tool_rows() == words[n["printed"].split()[0]]
    else:
        pytest.fail(f"unknown match {n['match']!r}")


def test_the_pdf_has_fifteen_pages() -> None:
    import pypdfium2 as pdfium

    doc = pdfium.PdfDocument(str(PDF))
    try:
        assert len(doc) == 15 == _record()["files"][0]["pages"]
    finally:
        doc.close()


@pytest.mark.parametrize("phrase", ["the author", "the operator"])
def test_the_deck_names_no_author_or_operator(phrase: str) -> None:
    # the disclaimer says "the author's own" and names nobody; the phrase stays out of everything else
    assert phrase not in _html_text().replace(DISCLAIMER, "").lower()
