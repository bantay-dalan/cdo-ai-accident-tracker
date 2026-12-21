# Role Guide: Backend + API (Bantay Dalan)

**Owner:** [@Aarongel205](https://github.com/Aarongel205) · **Folder:** `backend/` · **Issues:** #11–20

> **How to use this file with AI:** create a Claude Project (or a new chat). Add **this file**, **`docs/api.md`** and **`docs/github-guide.md`** as project knowledge. Then start each task with the prompt given under that task below. One chat per task works best.

---

## Instructions for the AI assistant

- I am the **backend + API developer** on a 3-person student team. Help me build my part and **explain** the code in simple words, including *why* we do it this way.
- Follow the **API contract** in `docs/api.md` exactly: route names, field names, status codes and the error shape. If something seems wrong, tell me so I can ask the team. Don't change it yourself.
- **Never lose a report.** If the AI service fails, the report is still saved.
- **Never trust input.** Validate every request body and query parameter. Use parameterized SQL (`$1, $2`), never string-joined SQL.
- Secrets (`DATABASE_URL`, etc.) only in `.env`. Never in code, logs or responses. Never send stack traces to the frontend.
- Simple, readable code. Work in **small steps** I can run and commit one at a time. After each step, tell me how to test it and give me a commit message.
- Only change files inside `backend/`.

---

## Project in short

**Bantay Dalan** tracks road accidents around **Cagayan de Oro City (CDO)**. People type what happened. **My backend** receives the report, asks the AI service to read it, saves the result in the database, and serves the data to the frontend.

```
Frontend  →  Backend API (me)  →  AI service
React         Express + DB         FastAPI + LLM
```

## Who I work with

| Person | What I need from them | What they need from me |
| --- | --- | --- |
| **Frontend** ([@Sidnaur](https://github.com/Sidnaur)) | Their hosted URL (for CORS) | The API running locally (#13–15), then the hosted URL (#20) |
| **AI** ([@CedBentuzal](https://github.com/CedBentuzal)) | `/classify` running locally, then its hosted URL | A backend that calls `/classify` and handles failures (#15, #16, #18) |

**I don't have to wait for anyone.** I use a fake AI client (task #15) until the real AI service is ready (task #18).

---

## Tech

- **Node.js + Express**
- **PostgreSQL + PostGIS** on **Supabase**, with the `pg` package
- **zod** for validation
- `cors`, `dotenv`
- Tests: **Jest + Supertest**

## Folder structure

```
backend/
├── src/
│   ├── server.js                 starts Express
│   ├── app.js                    builds the app (so tests can import it)
│   ├── routes/accidents.js       the routes
│   ├── controllers/accidents.js  what each route does
│   ├── services/aiClient.js      calls the AI service (has a fake mode)
│   ├── db/
│   │   ├── pool.js               database connection
│   │   ├── schema.sql            table + indexes
│   │   └── seed.sql              sample CDO accidents
│   ├── middleware/errorHandler.js
│   └── validation/accident.js    zod schemas
├── tests/accidents.test.js
├── .env.example                  DATABASE_URL=  AI_SERVICE_URL=  PORT=5000  FRONTEND_URL=
└── package.json
```

## Database table

```sql
CREATE EXTENSION IF NOT EXISTS postgis;

CREATE TABLE accidents (
  id            SERIAL PRIMARY KEY,
  description   TEXT NOT NULL,
  type          TEXT NOT NULL DEFAULT 'other'
                CHECK (type IN ('collision','self_accident','pedestrian','other')),
  vehicles      TEXT[] NOT NULL DEFAULT '{}',
  severity      TEXT NOT NULL DEFAULT 'unknown'
                CHECK (severity IN ('minor','injury','fatal','unknown')),
  place_name    TEXT,
  location      GEOGRAPHY(Point, 4326),        -- PostGIS point (lng, lat)
  status        TEXT NOT NULL DEFAULT 'reported'
                CHECK (status IN ('reported','needs_review','verified')),
  ai_confidence REAL NOT NULL DEFAULT 0,
  reported_at   TIMESTAMPTZ NOT NULL DEFAULT now(),
  created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX accidents_location_idx ON accidents USING GIST (location);
CREATE INDEX accidents_reported_at_idx ON accidents (reported_at DESC);
```
- Save a point: `ST_SetSRID(ST_MakePoint($lng, $lat), 4326)::geography`. **Longitude first.**
- Read it back: `ST_Y(location::geometry) AS lat, ST_X(location::geometry) AS lng`.
- "Near" search: `ST_DWithin(location, ST_MakePoint($lng, $lat)::geography, $radius_m)`.

## The contract I provide (short version; full version in `docs/api.md`)

| Method and route | Does | Response |
| --- | --- | --- |
| `GET /api/accidents` | List, newest first. Query: `since` (`today`/`week`/`all`, default `week`), `severity`, `near` (`lat,lng`), `radius_m` (default 1000) | `200 { "count": n, "accidents": [...] }` |
| `GET /api/accidents/:id` | One accident | `200` Accident, or `404` |
| `POST /api/accidents` | New report (steps in #15) | `201` Accident |
| `PATCH /api/accidents/:id` | Update any of `type`, `vehicles`, `severity`, `place_name`, `lat`, `lng`, `status` | `200` Accident |

- Each Accident has exactly the fields in `docs/api.md` §6.1: `confidence` from the AI is returned as `ai_confidence`; `location` is returned as `lat` / `lng`.
- "Today" and "week" use **Philippine time** (UTC+8).
- **Errors, always this shape:** `{ "error": { "code": "VALIDATION_ERROR", "message": "..." } }`. Codes: `VALIDATION_ERROR` (400), `NOT_FOUND` (404), `SERVER_ERROR` (500).

## The contract I use (the AI service)

`POST {AI_SERVICE_URL}/classify` with `{ "text": "...", "reported_at": "..." }` returns:
```json
{
  "type": "collision", "vehicles": ["motorcycle", "jeepney"], "severity": "injury",
  "place_name": "Limketkai Center", "lat": 8.4846, "lng": 124.6531,
  "location_source": "cdo_places", "confidence": 0.86, "needs_review": false,
  "model": "name-of-llm-model", "latency_ms": 1240
}
```
`lat` / `lng` / `place_name` can be `null`. Errors: `422` (bad request) or `502` (LLM failed).

---

## Tasks, step by step

For every task: follow **`docs/github-guide.md` section 4** (branch → commit → push → PR with `Fixes #N` → auto-merge).

### #11 Set up Express, .env, CORS and error handler
**Branch:** `feature/11-setup`
1. `npm init`, install `express cors dotenv zod pg`, and `nodemon` as a dev dependency.
2. `app.js` + `server.js`, `GET /api/health` → `{ "status": "ok" }`.
3. CORS: allow only `FRONTEND_URL` (plus `http://localhost:5173` in development).
4. `errorHandler.js`: turns every error into the contract error shape. Unknown errors → `SERVER_ERROR` with a generic message; log the details on the server only.
5. `.env.example` with empty values.

**Done when:** `npm run dev` starts and `/api/health` answers; an unknown route returns the JSON error shape.
**Prompt:** *"Task #11. Set up backend/ exactly like the folder structure in my role guide: Express app with CORS from FRONTEND_URL, /api/health, and an error handler that always returns the contract error shape."*

### #12 Supabase database with PostGIS, schema and seed data
**Branch:** `feature/12-database`
1. Create a Supabase project (free). Enable the **postgis** extension.
2. Save the table above as `src/db/schema.sql` and run it in Supabase's SQL editor.
3. `seed.sql`: 10–15 accidents around real CDO places, different severities, times spread over the last 2 weeks, one with no location, one `needs_review`.
4. `pool.js` connects with `DATABASE_URL` (in `.env` only; share it with the team privately, never in GitHub).

**Done when:** `SELECT count(*) FROM accidents` works from Node.
**Prompt:** *"Task #12. Help me set up Supabase with PostGIS, write schema.sql (from my role guide) and a seed.sql with realistic CDO accidents, and a pg pool in pool.js."*

### #13 GET /api/accidents with filters
**Branch:** `feature/13-list`
1. Validate the query with zod. Bad values → `400 VALIDATION_ERROR`.
2. `since`: `today` = since midnight Philippine time; `week` = last 7 days; `all` = no limit.
3. `severity`, and `near` + `radius_m` with `ST_DWithin`.
4. Newest first by `reported_at`. Return `{ count, accidents }` in the exact Accident shape.

**Test:** `curl "http://localhost:5000/api/accidents?since=all&severity=injury"`
**Prompt:** *"Task #13. Write GET /api/accidents with zod-validated filters since/severity/near/radius_m, parameterized SQL with PostGIS, and a toAccident(row) function that returns the exact contract shape."*

### #14 GET /api/accidents/:id
**Branch:** `feature/14-get-one`
Validate that `id` is a positive integer (`400` if not). Not found → `404 NOT_FOUND`. Reuse `toAccident(row)`.

### #15 POST /api/accidents with validation and the fake AI client
**Branch:** `feature/15-create`
1. Validate the body: `description` required, 10–500 characters (trim first); `reported_at` optional ISO date (default now); `lat` / `lng` optional numbers.
2. `aiClient.classify(text, reported_at)`: **if `AI_SERVICE_URL` is empty, return a fake result** in the exact `/classify` shape. Otherwise call the real service.
3. Use the AI's `lat`/`lng`. If they're `null`, use the user's `lat`/`lng` if sent.
4. `status` = `needs_review` if the AI says `needs_review: true`, otherwise `reported`. Save `confidence` as `ai_confidence`.
5. Insert and return `201` with the saved Accident.

**Test:** `curl -X POST localhost:5000/api/accidents -H "Content-Type: application/json" -d '{"description":"motorcycle hit a jeep near Limketkai, one injured"}'`
**Prompt:** *"Task #15. Write POST /api/accidents following the steps in my role guide, with services/aiClient.js that has a fake mode when AI_SERVICE_URL is empty."*

### #16 Handle AI service failure
**Branch:** `feature/16-ai-failure`
1. Call `/classify` with a **15-second timeout** (`AbortController`).
2. If it times out, can't connect, or returns a non-200: **still save the report** with `type: "other"`, `vehicles: []`, `severity: "unknown"`, `status: "needs_review"`, `ai_confidence: 0`, and the user's `lat`/`lng` if sent. Return `201`.
3. Also check the AI response shape with zod. If it's wrong, treat it as a failure.
4. Log the reason on the server.

**Test:** set `AI_SERVICE_URL=http://localhost:9999` (nothing running there) and post a report. It must still be saved.
**Prompt:** *"Task #16. Add a 15s timeout and full failure handling to aiClient.classify so a report is never lost, plus zod validation of the AI response."*

### #17 PATCH /api/accidents/:id
**Branch:** `feature/17-patch`
Allow only `type`, `vehicles`, `severity`, `place_name`, `lat`, `lng`, `status`, each validated against the allowed values. Unknown fields → `400`. `lat` and `lng` must be sent together. Return the updated Accident.

### #18 Connect to the real AI service
**Branch:** `feature/18-real-ai`
**Wait for:** @CedBentuzal's `/classify` (issues #21–23).
1. Run the AI service locally (`http://localhost:8000`) and set `AI_SERVICE_URL` in your `.env`.
2. Post 5–10 real reports (English, Bisaya, Taglish) and check what's saved.
3. If the AI answers differently from the contract, **tell the AI person; don't patch around it.**

### #19 Basic route tests
**Branch:** `feature/19-tests`
Jest + Supertest. Mock `aiClient` in tests. At least: list works, bad filter → 400, get one → 404 for a missing id, post with short description → 400, **post with AI failure still returns 201 + `needs_review`**, patch with a bad severity → 400.
**Prompt:** *"Task #19. Set up Jest + Supertest using app.js, mock aiClient, and write the tests listed in my role guide."*

### #20 Deploy to Render
**Branch:** `feature/20-deploy`
1. New **Web Service** on Render, **Root Directory** `backend`, start command `npm start`.
2. Environment variables: `DATABASE_URL`, `AI_SERVICE_URL` (the AI's hosted URL), `FRONTEND_URL` (the Vercel URL).
3. Give the hosted URL to the frontend.
4. Free hosting can **sleep when idle**, so the first request after a while can be slow. That's why the 15s timeout and the failure handling in #16 matter.

---

## Common mistakes to avoid

- Putting latitude first in `ST_MakePoint` (it's **lng, lat**).
- Building SQL with string `+` or template strings (SQL injection). Always `$1, $2`.
- Returning database rows directly (`location` as binary, `confidence` instead of `ai_confidence`). Always go through `toAccident(row)`.
- Forgetting Philippine time for `today`.
- Letting one AI error crash the request, or worse, losing the report.
- Committing `.env` (it has the database password).

## Done means

- Every route matches the contract exactly (names, shapes, status codes)
- A report is never lost, even when the AI fails
- Tests pass; deployed on Render
- `backend/README.md` says how to run it and set up the database
