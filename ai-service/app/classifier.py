"""Sends a report to Gemini and returns a checked answer."""

import os
from pathlib import Path

from google import genai
from google.genai import types

from app.schemas import LLMOutput

# The rules for Gemini, loaded once when the service starts.
PROMPT = (Path(__file__).parent / "prompts" / "classify.txt").read_text(encoding="utf-8")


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
    # Never trust the AI blindly: this raises an error if a value isn't allowed.
    return LLMOutput.model_validate_json(interaction.output_text)
