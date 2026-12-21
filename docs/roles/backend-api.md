# Role Brief: Backend + API — CDO Accident Tracker

> **How to use this file:** give this file to your AI assistant at the start of a chat, together with `docs/api.md`. This file is enough for the AI to understand your part.

## Instructions for the AI assistant

- I am the **backend and API developer** on a 3-person student team. Help me build my part and help me **understand** the code. Explain new things in simple words.
- Follow the **API contract** in this file exactly. Do not rename fields, routes or error codes. If something in the contract seems wrong, tell me so I can ask the team; don't change it yourself.
- Keep secrets (database URL, AI service URL) in `.env`. Never write them in code.
- Validate all input. Use parameterized SQL queries (never build SQL by joining strings).
- Prefer simple, readable code. Work in small steps that I can test and commit one at a time.

## Project in short

A website that tracks road accidents around **Cagayan de Oro City**. People type what happened; my backend saves it, asks the **AI service** to read it, saves the result, and gives the data to the frontend for the **map** and **list**.

## My job

1. The **API** that the frontend calls (routes below)
2. The **database**: tables, saving, searching by time, severity and location
3. **Calling the AI service** when a new report comes in, and handling it when the AI fails

## Tech

- Node.js + Express
- PostgreSQL + **PostGIS** (hosted on Supabase), using the `pg` package
- Validation: `zod` (or manual checks)
- `cors`, `dotenv`

## Suggested folder structure

```
backend/
├── src/
│   ├── server.js                 starts Express
│   ├── routes/accidents.js       the routes
│   ├── controllers/accidents.js  what each route does
│   ├── services/aiClient.js      calls the AI service (has a fake mode)
│   ├── db/
│   │   ├── pool.js               database connection
│   │   ├── schema.sql            table + indexes
│   │   └── seed.sql              sample CDO accidents for testing
│   ├── middleware/errorHandler.js
│   └── validation/accident.js
├── .env.example                  DATABASE_URL=  AI_SERVICE_URL=  PORT=5000  FRONTEND_URL=
└── package.json
```

## Database table (starting point)

```sql
CREATE EXTENSION IF NOT EXISTS postgis;

CREATE TABLE accidents (
  id            SERIAL PRIMARY KEY,
  description   TEXT NOT NULL,
  type          TEXT NOT NULL DEFAULT 'other',
  vehicles      TEXT[] NOT NULL DEFAULT '{}',
  severity      TEXT NOT NULL DEFAULT 'unknown',
  place_name    TEXT,
  location      GEOGRAPHY(Point, 4326),        -- PostGIS point (lng, lat)
  status        TEXT NOT NULL DEFAULT 'reported',
  ai_confidence REAL NOT NULL DEFAULT 0,
  reported_at   TIMESTAMPTZ NOT NULL DEFAULT now(),
  created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX accidents_location_idx ON accidents USING GIST (location);
CREATE INDEX accidents_reported_at_idx ON accidents (reported_at DESC);
```
- Return `lat` / `lng` to the frontend with `ST_Y(location::geometry)` and `ST_X(location::geometry)`.
- "Near" search: `ST_DWithin(location, ST_MakePoint(lng, lat)::geography, radius_m)`.
- Add CHECK constraints for `type`, `severity` and `status` using the allowed values below.

## API contract — what I provide (to the frontend)

Base path: `/api`. All responses are JSON.

**Accident object:**
```json
{
  "id": 12,
  "description": "motorcycle hit a jeep near Limketkai, one injured",
  "type": "collision",
  "vehicles": ["motorcycle", "jeepney"],
  "severity": "injury",
  "place_name": "Limketkai Center",
  "lat": 8.4846,
  "lng": 124.6531,
  "status": "reported",
  "ai_confidence": 0.86,
  "reported_at": "2026-12-22T08:15:00+08:00",
  "created_at": "2026-12-22T08:16:02+08:00"
}
```
- `type`: `collision`, `self_accident`, `pedestrian`, `other`
- `vehicles`: any of `motorcycle`, `car`, `jeepney`, `multicab`, `tricycle`, `truck`, `bus`, `bicycle`, `van`, `other`
- `severity`: `minor`, `injury`, `fatal`, `unknown`
- `status`: `reported`, `needs_review`, `verified`

**Routes:**

| Method and route | Does | Response |
| --- | --- | --- |
| `GET /api/accidents` | List, newest first. Query: `since` (`today`/`week`/`all`, default `week`), `severity`, `near` (`lat,lng`), `radius_m` (default 1000) | `200 { "count": n, "accidents": [...] }` |
| `GET /api/accidents/:id` | One accident | `200` Accident, or `404` |
| `POST /api/accidents` | New report (steps below) | `201` Accident |
| `PATCH /api/accidents/:id` | Update any of `type`, `vehicles`, `severity`, `place_name`, `lat`, `lng`, `status` | `200` Accident |

"Today" and "week" use **Philippine time** (UTC+8).

**`POST /api/accidents` steps:**
1. Validate the body: `description` required, 10 to 500 characters; `reported_at` optional (default now); `lat` / `lng` optional, numbers.
2. Call the AI service `POST /classify` with `{ text, reported_at }` (**timeout: 15 seconds**).
3. Use the AI's `lat` / `lng`. If the AI found none, use the user's `lat` / `lng` if sent.
4. Set `status` to `needs_review` if the AI says `needs_review: true`, otherwise `reported`.
5. **If the AI service fails or times out:** still save the report with `severity: "unknown"`, `type: "other"`, `status: "needs_review"`, `ai_confidence: 0`. Never lose a report.
6. Return `201` with the saved Accident.

**Errors (always this shape):**
```json
{ "error": { "code": "VALIDATION_ERROR", "message": "description must be 10 to 500 characters" } }
```
Codes: `VALIDATION_ERROR` (400), `NOT_FOUND` (404), `SERVER_ERROR` (500). Never send stack traces to the frontend.

## API contract — what I use (the AI service)

Base URL: `process.env.AI_SERVICE_URL`, for example `http://localhost:8000`.

**`POST /classify`** request:
```json
{ "text": "motorcycle hit a jeep near Limketkai, one injured", "reported_at": "2026-12-22T08:15:00+08:00" }
```
Response:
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
Save `confidence` as `ai_confidence`. `lat` / `lng` can be `null`.

## Working before the AI service is ready

In `services/aiClient.js`, add a fake mode: when `process.env.AI_SERVICE_URL` is empty, return a fixed fake result in the exact `/classify` shape (for example the response above). Later, set the URL in `.env` and the real service is used. Nothing else changes.

## Task list (make each one a GitHub Issue)

1. Set up Express, `.env`, CORS (allow only `FRONTEND_URL`), error handler
2. Supabase project, enable PostGIS, run `schema.sql`, add `seed.sql`
3. `GET /api/accidents` with filters (since, severity, near)
4. `GET /api/accidents/:id`
5. `POST /api/accidents` with validation and the fake AI client
6. AI failure handling (timeout, service down) → `needs_review`
7. `PATCH /api/accidents/:id`
8. Connect to the real AI service
9. Basic tests for each route (for example with Jest + Supertest)
10. Deploy to Render; give the frontend the hosted URL

## Done means

- Every route matches the contract exactly (names, shapes, status codes)
- A report is never lost, even when the AI fails
- No secrets in GitHub; `.env.example` is committed
- README section: how to run the backend and set up the database
