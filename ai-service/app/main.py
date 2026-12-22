"""FastAPI app for the Bantay Dalan AI service."""

from dotenv import load_dotenv
from fastapi import FastAPI

from app.schemas import ClassifyRequest, ClassifyResponse

# Reads ai-service/.env, where the LLM key and model name go from task #22 on.
load_dotenv()

app = FastAPI(title="Bantay Dalan AI service")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/classify")
def classify(request: ClassifyRequest) -> ClassifyResponse:
    # FAKE: the same answer for every report, so the backend can connect early.
    # Task #22 replaces this with the real LLM call.
    return ClassifyResponse(
        type="collision",
        vehicles=["motorcycle", "jeepney"],
        severity="injury",
        place_name="Limketkai Center",
        lat=8.4846,
        lng=124.6531,
        location_source="cdo_places",
        confidence=0.86,
        needs_review=False,
        model="fake",
        latency_ms=0,
    )
