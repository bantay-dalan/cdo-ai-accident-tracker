from typing import get_args

import pytest
from google.genai._interactions import APIError

from app import classifier
from app.classifier import PROMPT
from app.schemas import AccidentType, ClassifyRequest, LLMOutput, Severity, Vehicle
from eval.run_eval import cost_in_dollars, is_correct, load_reports, run

REPORTS = load_reports()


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


@pytest.mark.parametrize(
    "field, expected, actual, correct",
    [
        ("type", "collision", "collision", True),
        ("type", "collision", "other", False),
        ("vehicles", ["car", "bus"], ["bus", "car"], True),
        ("vehicles", ["car", "bus"], ["car"], False),
        ("place_name", "Carmen", " carmen", True),
        ("place_name", "Carmen", "Bulua", False),
        ("place_name", None, None, True),
        ("place_name", None, "Carmen", False),
        ("place_name", "Carmen", None, False),
    ],
)
def test_is_correct(field, expected, actual, correct):
    assert is_correct(field, expected, actual) is correct


def test_cost_uses_both_prices():
    assert cost_in_dollars(1_000_000, 1_000_000) == pytest.approx(0.30 + 2.50)


def test_run_adds_up_the_results(monkeypatch):
    """One right answer, one with a wrong severity, and one failure."""
    monkeypatch.setenv("LLM_MODEL", "test-model")
    monkeypatch.setattr(classifier, "record_usage", None)  # put back after the test
    answers = iter(["injury", "minor", None])

    def fake_gemini(text):
        severity = next(answers)
        if severity is None:
            raise APIError("Gemini is busy", request=None, body=None)
        classifier.record_usage(1000, 100)
        return LLMOutput(
            type="collision",
            vehicles=["car"],
            severity=severity,
            place_text="Carmen",
            people_mentioned=True,
            llm_confidence=0.9,
        )

    monkeypatch.setattr("app.main.ask_gemini_with_retry", fake_gemini)
    expected = {
        "type": "collision",
        "vehicles": ["car"],
        "severity": "injury",
        "place_name": "Carmen",
    }
    results = run([{"text": "a test report", "expected": expected}] * 3, pause=0)

    assert results["correct"] == {"type": 2, "severity": 1, "vehicles": 2, "place_name": 2}
    assert results["failed"] == 1
    # Two calls worked, but the cost is shared by all three reports.
    assert results["cost_per_report"] == pytest.approx(cost_in_dollars(2000, 200) / 3)
