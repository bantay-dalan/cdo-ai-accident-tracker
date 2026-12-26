from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from app import classifier

GOOD_JSON = (
    '{"type": "other", "vehicles": [], "severity": "unknown", "place_text": null,'
    ' "people_mentioned": false, "llm_confidence": 0.5}'
)


@pytest.fixture
def token_counts(monkeypatch):
    """Swap in a pretend Gemini library and collect the token counts."""
    monkeypatch.setenv("LLM_API_KEY", "test-key")
    monkeypatch.setenv("LLM_MODEL", "test-model")
    counts = []
    monkeypatch.setattr(classifier, "record_usage", lambda *tokens: counts.append(tokens))

    def answer_with(output_text, thought_tokens):
        usage = SimpleNamespace(
            total_input_tokens=900, total_output_tokens=60, total_thought_tokens=thought_tokens
        )
        interaction = SimpleNamespace(output_text=output_text, usage=usage)
        fake_client = SimpleNamespace(
            interactions=SimpleNamespace(create=lambda **kwargs: interaction)
        )
        monkeypatch.setattr(classifier.genai, "Client", lambda **kwargs: fake_client)
        return counts

    return answer_with


@pytest.mark.parametrize("thought_tokens, output_tokens", [(None, 60), (40, 100)])
def test_thinking_counts_as_output(token_counts, thought_tokens, output_tokens):
    counts = token_counts(GOOD_JSON, thought_tokens)
    classifier.ask_gemini("a report")
    assert counts == [(900, output_tokens)]


def test_a_bad_answer_is_still_counted(token_counts):
    counts = token_counts("not json", None)
    with pytest.raises(ValidationError):
        classifier.ask_gemini("a report")
    assert counts == [(900, 60)]
