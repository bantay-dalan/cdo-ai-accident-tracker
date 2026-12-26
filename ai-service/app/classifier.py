"""Sends a report to Gemini and returns a checked answer."""

import logging
import os
from pathlib import Path

from google import genai
from google.genai import types

# The library keeps this error in a private module. If an upgrade moves it, the
# service fails to start and the tests fail, so we would notice right away.
from google.genai._interactions import APIError
from pydantic import ValidationError

from app.schemas import LLMOutput

logger = logging.getLogger(__name__)

# The rules for Gemini, loaded once when the service starts.
PROMPT = (Path(__file__).parent / "prompts" / "classify.txt").read_text(encoding="utf-8")


def record_usage(input_tokens: int, output_tokens: int) -> None:
    """Log how many tokens one call used, because tokens are what Gemini bills."""
    logger.info("Gemini used %d input and %d output tokens", input_tokens, output_tokens)


def ask_gemini(text: str) -> LLMOutput:
    client = genai.Client(
        api_key=os.environ["LLM_API_KEY"],
        # 1 attempt = no hidden retries. The library would call Gemini up to 5
        # times when it is busy, which can take longer than the backend waits.
        http_options=types.HttpOptions(
            retry_options=types.HttpRetryOptions(attempts=1)
        ),
    )
    interaction = client.interactions.create(
        model=os.environ["LLM_MODEL"],
        # Our rules and the user's report stay separate, because we can't trust
        # what people type.
        system_instruction=PROMPT,
        input=text,
        store=False,
        # Seconds. The backend stops waiting after 15, so this leaves room for
        # one retry.
        timeout=6,
        # Ask Gemini to answer in the LLMOutput shape.
        response_format={
            "type": "text",
            "mime_type": "application/json",
            "schema": LLMOutput.model_json_schema(),
        },
    )
    # Before the check below, because a bad answer costs money too.
    usage = interaction.usage
    if usage:
        # Gemini bills its thinking as output.
        record_usage(
            usage.total_input_tokens or 0,
            (usage.total_output_tokens or 0) + (usage.total_thought_tokens or 0),
        )
    # Never trust the AI blindly: this raises an error if a value isn't allowed.
    return LLMOutput.model_validate_json(interaction.output_text)


def ask_gemini_with_retry(text: str) -> LLMOutput:
    """Ask Gemini, and ask once more if the first try fails.

    Only two errors are caught: ValidationError (the answer isn't allowed) and
    APIError (Gemini is slow, busy or down). A bug in our own code still shows.
    """
    try:
        return ask_gemini(text)
    except (ValidationError, APIError) as error:
        # Only the error's name, so the report never ends up in the logs.
        logger.warning("Gemini failed (%s), trying again", type(error).__name__)
    # If this second try fails too, the error goes to whoever called us.
    return ask_gemini(text)
