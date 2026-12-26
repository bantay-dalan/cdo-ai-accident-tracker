"""Measures how good /classify is: accuracy, speed and cost.

Run it from the ai-service folder:  python -m eval.run_eval
It calls the real Gemini, so it needs LLM_API_KEY and LLM_MODEL in .env.
"""

import json
import time
from pathlib import Path

from fastapi import HTTPException

from app import classifier
from app.main import classify
from app.schemas import ClassifyRequest

REPORTS_FILE = Path(__file__).parent / "test_reports.json"
FIELDS = ["type", "severity", "vehicles", "place_name"]

# Seconds between reports, so we stay under the free tier's limit per minute.
PAUSE = 5

# US dollars per 1 million tokens for gemini-3.5-flash-lite on the paid tier,
# checked 2026-12-26 at https://ai.google.dev/gemini-api/docs/pricing
# Change these if LLM_MODEL changes.
INPUT_PRICE = 0.30
OUTPUT_PRICE = 2.50


def load_reports() -> list[dict]:
    return json.loads(REPORTS_FILE.read_text(encoding="utf-8"))


def is_correct(field: str, expected, actual) -> bool:
    if field == "vehicles":
        # The order doesn't matter, but every vehicle must be there.
        return set(expected) == set(actual)
    if field == "place_name" and expected and actual:
        # "carmen" and "Carmen" are the same place.
        return expected.casefold() == actual.strip().casefold()
    return expected == actual


def cost_in_dollars(input_tokens: int, output_tokens: int) -> float:
    return (input_tokens * INPUT_PRICE + output_tokens * OUTPUT_PRICE) / 1_000_000


def run(reports: list[dict], pause: float = PAUSE) -> dict:
    """Send every report through /classify and add up the results."""
    correct = dict.fromkeys(FIELDS, 0)
    seconds = []
    tokens = []
    failed = 0
    # From here on, collect the token counts instead of logging them.
    classifier.record_usage = lambda *counts: tokens.append(counts)

    for number, report in enumerate(reports, start=1):
        if number > 1:
            time.sleep(pause)
        print(f"{number}. {report['text'][:70]}")
        start = time.perf_counter()
        try:
            answer = classify(ClassifyRequest(text=report["text"]))
        except HTTPException:
            # No answer counts as wrong in every field, like for a real user.
            answer = None
            failed += 1
            print("   NO ANSWER: Gemini failed twice")
        seconds.append(time.perf_counter() - start)
        if answer is None:
            continue

        for field in FIELDS:
            expected, actual = report["expected"][field], getattr(answer, field)
            if is_correct(field, expected, actual):
                correct[field] += 1
            else:
                print(f"   WRONG {field}: expected {expected}, got {actual}")

    total_cost = cost_in_dollars(sum(t[0] for t in tokens), sum(t[1] for t in tokens))
    return {
        "reports": len(reports),
        "correct": correct,
        "failed": failed,
        "average_seconds": sum(seconds) / len(seconds),
        "slowest_seconds": max(seconds),
        "cost_per_report": total_cost / len(reports),
    }


def print_results(results: dict) -> None:
    total = results["reports"]
    print(f"\nResults for {total} reports")
    for field, count in results["correct"].items():
        print(f"  {field:<11} {count / total:.0%} ({count}/{total})")
    print(f"  No answer   {results['failed']}")
    print(f"  Average     {results['average_seconds']:.1f} s")
    print(f"  Slowest     {results['slowest_seconds']:.1f} s")
    print(f"  Cost        ${results['cost_per_report']:.5f} per report on the paid tier")


if __name__ == "__main__":
    print_results(run(load_reports()))
