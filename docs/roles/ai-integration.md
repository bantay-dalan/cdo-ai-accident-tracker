# Role Brief: AI Integration — CDO Accident Tracker

> **How to use this file:** give this file to your AI assistant at the start of a chat, together with `docs/api.md`. This file is enough for the AI to understand your part.

## Instructions for the AI assistant

- I am the **AI integration developer** on a 3-person student team. Help me build my part and help me **understand** it. Explain new things in simple words, and explain *why* we choose each approach.
- Follow the **API contract** in this file exactly. Do not rename fields or routes. If something in the contract seems wrong, tell me so I can ask the team; don't change it yourself.
- Keep the LLM API key in `.env`. Never write keys in code.
- Never trust the LLM output blindly: always **validate** it in code.
- Prefer simple, readable code. Work in small steps that I can test and commit one at a time.
- Help me **measure** results with a test set, not guess.

## Project in short

A website that tracks road accidents around **Cagayan de Oro City (CDO)**. People type what happened, often in **English, Bisaya/Cebuano or Taglish**. My **AI service** reads the text and returns structured data (type, vehicles, severity, place, map location). The backend calls my service; the frontend never calls it directly.

## My job

1. **`POST /classify`**: read a report and return clean, validated JSON
2. **Find the location**: turn place names like "near Limketkai" or "sa Carmen market" into map coordinates
3. **Confidence**: say when the AI is not sure (`needs_review`)
4. **Measure accuracy** with a test set
5. Nice to have, later: duplicate detection, daily summary

## Tech

- Python 3.11+ and **FastAPI** (+ `uvicorn`)
- **Pydantic** models to validate the LLM output
- An LLM API that supports **JSON / structured output** (key in `.env`)
- `httpx` for calling the geocoder
- Geocoder fallback: **Nominatim** (OpenStreetMap). Follow its usage rules: set a User-Agent, at most 1 request per second, and cache results.

## Suggested folder structure

```
ai-service/
├── app/
│   ├── main.py              FastAPI app: /classify, /health
│   ├── schemas.py           Pydantic models (request + response)
│   ├── classifier.py        prompt + LLM call + validation + retry
│   ├── locations.py         CDO places lookup + geocoder fallback
│   ├── prompts/classify.txt the prompt, kept in its own file
│   └── data/cdo_places.json our CDO places list
├── eval/
│   ├── test_reports.json    50+ sample reports with correct answers
│   └── run_eval.py          measures accuracy, speed and cost
├── .env.example             LLM_API_KEY=  LLM_MODEL=
└── requirements.txt
```

## API contract — what I provide (to the backend)

Base URL: `http://localhost:8000`

**`POST /classify`** request:
```json
{ "text": "motorcycle hit a jeep near Limketkai, one injured", "reported_at": "2026-12-22T08:15:00+08:00" }
```
(`reported_at` is optional.)

Response `200`:
```json
{
  "type": "collision",
  "vehicles": ["motorcycle", "jeepney"],
  "severity": "injury",
  "place_name": "Limketkai Center",
  "lat": 8.4846,
  "lng": 124.6531,
  "location_source": "cdo_places",
  "confidence": 0.86,
  "needs_review": false,
  "model": "name-of-llm-model",
  "latency_ms": 1240
}
```

| Field | Allowed values |
| --- | --- |
| `type` | `collision`, `self_accident`, `pedestrian`, `other` |
| `vehicles` | any of `motorcycle`, `car`, `jeepney`, `multicab`, `tricycle`, `truck`, `bus`, `bicycle`, `van`, `other` |
| `severity` | `minor`, `injury`, `fatal`, `unknown` |
| `place_name` | string or `null` |
| `lat`, `lng` | number or `null` (must be inside the CDO area, see below) |
| `location_source` | `cdo_places`, `geocoder`, `none` |
| `confidence` | 0 to 1 |
| `needs_review` | `true` when not sure |

Errors: `422` for a bad request (FastAPI default); `502` if the LLM fails after one retry. The backend handles errors by saving the report as `needs_review`, so **fail clearly; never invent data**.

**`GET /health`** → `{ "status": "ok" }`

## How `/classify` should work

1. **LLM step: extract only.** Ask the LLM for `type`, `vehicles`, `severity`, the **place text as written** (for example "Limketkai") and a confidence. Give it the exact allowed values. Ask for JSON only.
   - Severity rules for the prompt: someone died → `fatal`; someone hurt or brought to hospital → `injury`; only damage → `minor`; not mentioned → `unknown`.
   - Include 3–5 short examples in the prompt, including Bisaya and Taglish ones.
2. **Validate** the JSON with Pydantic. If invalid, **retry once**. If it is still invalid, return `502`.
3. **Location step: code, not the LLM.** Don't ask the LLM for coordinates; it guesses.
   - Look up the place text in `data/cdo_places.json` (match names and aliases, ignore case and small spelling differences).
   - If not found, try Nominatim with the place text + ", Cagayan de Oro".
   - **Check the result is inside CDO** (roughly lat 8.35 to 8.60, lng 124.45 to 124.80). If outside or not found → `lat` / `lng` = `null`, `location_source` = `none`.
4. **`needs_review` = true** when: confidence < 0.6, OR no location found, OR severity is `unknown` while the text mentions people.

## CDO places list (`data/cdo_places.json`)

Start with 40–60 places: barangays, malls, schools, markets and main roads. Example format:
```json
[
  { "name": "Limketkai Center", "aliases": ["limketkai", "lkc"], "lat": 8.4846, "lng": 124.6531 },
  { "name": "Divisoria", "aliases": ["divisoria", "divi"], "lat": 0.0, "lng": 0.0 }
]
```
Get real coordinates from OpenStreetMap (right-click → "Show address"). **Check every coordinate before using it.** The numbers above are examples only.

## Test set and measuring (this is the most important part for my portfolio)

`eval/test_reports.json`: 50+ realistic reports with the correct answers:
```json
{ "text": "naay naligsan nga motor sa Carmen, gidala sa hospital", "expected": { "type": "collision", "vehicles": ["motorcycle"], "severity": "injury", "place_name": "Carmen" } }
```
- Mix English, Bisaya and Taglish; short and long; some with typos; some with no place; some with no injuries.

`eval/run_eval.py` should print:
- Accuracy for `type`, `severity`, `vehicles` and place (place = correct place found, or correctly `null`)
- Average and slowest `latency_ms`
- Estimated cost per report (if using a paid API)

**Run it before and after every improvement** and keep a results table in the README, for example: *"place accuracy 62% → 91% after adding the CDO places list"*.

## Working before the backend is ready

Test `/classify` alone with Postman, `curl`, or the FastAPI docs page at `http://localhost:8000/docs`. Share your test reports with the team early; the frontend can use them as demo data.

## Task list (make each one a GitHub Issue)

1. Set up FastAPI, `/health`, `.env`, Pydantic schemas
2. First version of `/classify`: prompt + LLM call + JSON output
3. Validation + one retry + clear errors
4. Test set (first 20 reports) + `run_eval.py`; record the baseline numbers
5. CDO places list + lookup
6. Nominatim fallback + CDO bounds check + caching
7. Confidence and `needs_review` rules
8. Grow the test set to 50+, re-run, record the improvement
9. Deploy to Render; give the backend the URL
10. Nice to have: duplicate detection, daily summary

## Done means

- `/classify` always returns the exact contract shape, or a clear error
- No API keys in GitHub; `.env.example` is committed
- Test set and eval script in the repo, results table in the README
- README section: how to run the AI service and the evaluation
