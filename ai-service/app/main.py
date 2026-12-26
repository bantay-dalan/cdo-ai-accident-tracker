"""FastAPI app for the Bantay Dalan AI service."""

import logging
import os
import time

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from google.genai._interactions import APIError
from pydantic import ValidationError

from app.classifier import ask_gemini_with_retry
from app.schemas import ClassifyRequest, ClassifyResponse

# Reads ai-service/.env, where the LLM key and model name go from task #22 on.
load_dotenv()

logger = logging.getLogger(__name__)

app = FastAPI(title="Bantay Dalan AI service")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/classify")
def classify(request: ClassifyRequest) -> ClassifyResponse:
    start = time.perf_counter()
    try:
        answer = ask_gemini_with_retry(request.text)
    except (ValidationError, APIError) as error:
        # Fail clearly instead of making up an answer. The backend then saves
        # the report as needs_review.
        logger.error("Gemini failed twice (%s)", type(error).__name__)
        raise HTTPException(
            status_code=502, detail="The AI could not read this report. Try again later."
        ) from error
    latency_ms = round((time.perf_counter() - start) * 1000)

    return ClassifyResponse(
        type=answer.type,
        vehicles=answer.vehicles,
        severity=answer.severity,
        place_name=answer.place_text,
        # No coordinates until task #25 adds the location lookup, so every
        # report needs a human check for now.
        lat=None,
        lng=None,
        location_source="none",
        confidence=answer.llm_confidence,
        needs_review=True,
        model=os.environ["LLM_MODEL"],
        latency_ms=latency_ms,
    )
