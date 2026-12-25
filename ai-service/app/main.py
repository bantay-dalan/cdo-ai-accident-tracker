"""FastAPI app for the Bantay Dalan AI service."""

import os
import time

from dotenv import load_dotenv
from fastapi import FastAPI

from app.classifier import ask_gemini
from app.schemas import ClassifyRequest, ClassifyResponse

# Reads ai-service/.env, where the LLM key and model name go from task #22 on.
load_dotenv()

app = FastAPI(title="Bantay Dalan AI service")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/classify")
def classify(request: ClassifyRequest) -> ClassifyResponse:
    start = time.perf_counter()
    answer = ask_gemini(request.text)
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
