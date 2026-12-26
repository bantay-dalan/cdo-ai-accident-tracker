import json
from pathlib import Path
from typing import get_args

import pytest

from app.classifier import PROMPT
from app.schemas import AccidentType, ClassifyRequest, Severity, Vehicle

REPORTS_FILE = Path(__file__).parent.parent / "eval" / "test_reports.json"
REPORTS = json.loads(REPORTS_FILE.read_text(encoding="utf-8"))


def test_there_are_at_least_20_reports_in_all_languages():
    assert len(REPORTS) >= 20
    assert {report["language"] for report in REPORTS} == {"english", "bisaya", "taglish"}


@pytest.mark.parametrize("report", REPORTS, ids=lambda report: report["text"][:30])
def test_reports_are_valid(report):
    """A typo in an answer would count as Gemini's mistake, so check them here."""
    expected = report["expected"]
    ClassifyRequest(text=report["text"])
    assert set(expected) == {"type", "vehicles", "severity", "place_name"}
    assert expected["type"] in get_args(AccidentType)
    assert expected["severity"] in get_args(Severity)
    assert set(expected["vehicles"]) <= set(get_args(Vehicle))
    # An example Gemini has already seen would make the score look too good.
    assert report["text"] not in PROMPT
