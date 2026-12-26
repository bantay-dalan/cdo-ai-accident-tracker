import pytest
from fastapi.testclient import TestClient
from google.genai._interactions import APIError
from pydantic import ValidationError

from app.main import app
from app.schemas import ClassifyResponse, LLMOutput

client = TestClient(app)

REPORT = "motorcycle hit a jeep near Limketkai, one injured"

# What our pretend Gemini answers.
GEMINI_ANSWER = {
    "type": "collision",
    "vehicles": ["motorcycle", "jeepney"],
    "severity": "injury",
    "place_text": "Limketkai",
    "people_mentioned": True,
    "llm_confidence": 0.86,
}


@pytest.fixture(autouse=True)
def fake_gemini(monkeypatch):
    """Swap in a pretend Gemini, so tests are free and need no key or internet."""
    monkeypatch.setenv("LLM_MODEL", "test-model")
    monkeypatch.setattr("app.classifier.ask_gemini", lambda text: LLMOutput(**GEMINI_ANSWER))


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.parametrize(
    "body",
    [
        {"text": REPORT},
        {"text": REPORT, "reported_at": "2026-12-22T08:15:00+08:00"},
        {"text": "a" * 10},
        {"text": "a" * 500},
    ],
)
def test_classify_returns_contract_shape(body):
    response = client.post("/classify", json=body)
    assert response.status_code == 200
    data = response.json()
    # The time changes on every run, so only check that it isn't negative.
    assert data.pop("latency_ms") >= 0
    assert data == {
        "type": "collision",
        "vehicles": ["motorcycle", "jeepney"],
        "severity": "injury",
        "place_name": "Limketkai",
        "lat": None,
        "lng": None,
        "location_source": "none",
        "confidence": 0.86,
        "needs_review": True,
        "model": "test-model",
    }


@pytest.mark.parametrize(
    "body",
    [
        {},
        {"text": "a" * 9},
        {"text": "a" * 501},
        {"text": REPORT, "reported_at": "not a date"},
    ],
)
def test_classify_rejects_bad_requests(body):
    assert client.post("/classify", json=body).status_code == 422


def bad_answer():
    """Gemini answers with a type we don't allow."""
    return LLMOutput(**(GEMINI_ANSWER | {"type": "crash"}))


def gemini_down():
    raise APIError("Gemini is busy", request=None, body=None)


def our_own_bug():
    raise KeyError("a mistake in our code")


def good_answer():
    return LLMOutput(**GEMINI_ANSWER)


@pytest.fixture
def gemini_tries(monkeypatch):
    """Choose what each call to Gemini does, and count the calls."""

    def set_tries(*tries):
        calls = []

        def fake(text):
            calls.append(text)
            return tries[len(calls) - 1]()

        monkeypatch.setattr("app.classifier.ask_gemini", fake)
        return calls

    return set_tries


@pytest.mark.parametrize("first_try", [bad_answer, gemini_down])
def test_classify_retries_once_and_works(gemini_tries, first_try):
    calls = gemini_tries(first_try, good_answer)
    response = client.post("/classify", json={"text": REPORT})
    assert response.status_code == 200
    assert response.json()["type"] == "collision"
    assert calls == [REPORT, REPORT]


@pytest.mark.parametrize("problem", [bad_answer, gemini_down])
def test_classify_returns_502_after_two_failures(gemini_tries, problem):
    # The third try would work, so this also proves we stop after two.
    calls = gemini_tries(problem, problem, good_answer)
    response = client.post("/classify", json={"text": REPORT})
    assert response.status_code == 502
    # Only a message, no made-up accident data.
    assert list(response.json()) == ["detail"]
    assert len(calls) == 2


def test_our_own_bugs_are_not_hidden(gemini_tries):
    calls = gemini_tries(our_own_bug)
    with pytest.raises(KeyError):
        client.post("/classify", json={"text": REPORT})
    assert len(calls) == 1


LLM_ANSWER = {
    "type": "collision",
    "vehicles": ["motorcycle", "jeepney", "motorcycle"],
    "severity": "injury",
    "place_text": None,
    "people_mentioned": True,
    "llm_confidence": 0.9,
}


def test_llm_output_removes_duplicate_vehicles():
    assert LLMOutput(**LLM_ANSWER).vehicles == ["motorcycle", "jeepney"]


@pytest.mark.parametrize(
    "bad",
    [
        {"type": "crash"},
        {"vehicles": ["airplane"]},
        {"severity": "bad"},
        {"llm_confidence": 1.5},
    ],
)
def test_llm_output_rejects_bad_values(bad):
    with pytest.raises(ValidationError):
        LLMOutput(**(LLM_ANSWER | bad))


def test_response_rejects_point_outside_cdo():
    answer = client.post("/classify", json={"text": REPORT}).json()
    with pytest.raises(ValidationError):
        ClassifyResponse(**(answer | {"lat": 14.6, "lng": 121.0}))
