"""Shapes of the data going in and out of the AI service.

ClassifyRequest and ClassifyResponse follow docs/api.md section 6.3 exactly.
Don't rename fields here without asking the team.
"""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, field_validator

AccidentType = Literal["collision", "self_accident", "pedestrian", "other"]
Vehicle = Literal[
    "motorcycle",
    "car",
    "jeepney",
    "multicab",
    "tricycle",
    "truck",
    "bus",
    "bicycle",
    "van",
    "other",
]
Severity = Literal["minor", "injury", "fatal", "unknown"]
LocationSource = Literal["cdo_places", "geocoder", "none"]


def remove_duplicates(vehicles: list[Vehicle]) -> list[Vehicle]:
    """Keep the first of each vehicle, in the original order."""
    return list(dict.fromkeys(vehicles))


class ClassifyRequest(BaseModel):
    """What the backend sends to POST /classify."""

    text: str = Field(
        min_length=10,
        max_length=500,
        examples=["motorcycle hit a jeep near Limketkai, one injured"],
    )
    reported_at: datetime | None = Field(
        default=None, examples=["2026-12-22T08:15:00+08:00"]
    )


class LLMOutput(BaseModel):
    """What the LLM must return. Internal only, never sent to the backend."""

    type: AccidentType
    vehicles: list[Vehicle]
    severity: Severity
    place_text: str | None
    people_mentioned: bool
    llm_confidence: float = Field(ge=0, le=1)

    _unique_vehicles = field_validator("vehicles")(remove_duplicates)


class ClassifyResponse(BaseModel):
    """What POST /classify returns to the backend."""

    type: AccidentType
    vehicles: list[Vehicle]
    severity: Severity
    place_name: str | None
    # Limits are the CDO bounds, so a point outside the city is never returned.
    lat: float | None = Field(ge=8.35, le=8.60)
    lng: float | None = Field(ge=124.45, le=124.80)
    location_source: LocationSource
    confidence: float = Field(ge=0, le=1)
    needs_review: bool
    model: str
    latency_ms: int = Field(ge=0)

    _unique_vehicles = field_validator("vehicles")(remove_duplicates)
