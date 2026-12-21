# CDO Accident Tracker — Project Overview & API Contract

> **How to use this file:** this is the shared file for the whole team. Give it to your AI assistant together with your role guide in `docs/roles/`. It is the official API contract, already agreed by the team.
>
> Related files: [GitHub guide](github-guide.md) · Role guides: [frontend](roles/frontend.md) · [backend](roles/backend-api.md) · [AI integration](roles/ai-integration.md)

## 1. What we are building

A simple website that tracks **road accidents around Cagayan de Oro City (CDO)**.

- A person types what happened, for example: *"motorcycle hit a jeep near Limketkai, one injured"*.
- **AI** reads the text and fills in the accident **type**, **vehicles**, **severity** and **place**, and finds the place on the map.
- Everyone can see accidents as **pins on a map** and in a **list of recent accidents**.

## 2. Team and roles

| Role | Owns | Folder |
| --- | --- | --- |
| Frontend ([@Sidnaur](https://github.com/Sidnaur)) | Everything the user sees: map, report form, list, details page | `frontend/` |
| Backend + API ([@Aarongel205](https://github.com/Aarongel205)) | API routes, database, rules, calling the AI service | `backend/` |
| AI integration ([@CedBentuzal](https://github.com/CedBentuzal)) | AI service: reading reports, finding locations, testing accuracy | `ai-service/` |

## 3. Tech stack

| Part | Choice |
| --- | --- |
| Frontend | React + Vite + Tailwind CSS |
| Map | Leaflet + OpenStreetMap tiles (free, no API key) |
| Backend + API | Node.js + Express |
| Database | PostgreSQL + PostGIS (hosted on Supabase) |
| AI service | Python + FastAPI |
| LLM | An LLM API that supports JSON (structured) output |
| Geocoding | Our own CDO places list first, then Nominatim (OpenStreetMap) as a fallback |
| Hosting | Frontend on Vercel; backend and AI service on Render |

## 4. How the parts connect

```
[Frontend]  --HTTP-->  [Backend API]  --SQL-->  [PostgreSQL + PostGIS]
                            |
                            | HTTP (only the backend calls this)
                            v
                       [AI service]  --> LLM API
```

- The **frontend only talks to the backend**. It never calls the AI service or the LLM directly.
- Only the backend and the AI service hold API keys, in `.env` files.

## 5. Scope

**MVP (must have):**
1. Report form: describe the accident and where it happened
2. AI fills in type, vehicles, severity, place and map location
3. Map with pins, colored by severity
4. List of recent accidents with filters (today / this week / all, by severity)

**Nice to have (only after the MVP works):** duplicate detection, a daily AI summary, a hotspot heat map.

---

## 6. API contract (the agreement everyone follows)

> **Rule:** the team has agreed on this contract. Never change these shapes or names on your own. If something must change, discuss it with the team first, then update this file in a Pull Request.

### 6.1 The Accident object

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

| Field | Type | Allowed values / notes |
| --- | --- | --- |
| `id` | number | Set by the database |
| `description` | string | The original text the user typed |
| `type` | string | `collision`, `self_accident`, `pedestrian`, `other` |
| `vehicles` | string[] | Any of: `motorcycle`, `car`, `jeepney`, `multicab`, `tricycle`, `truck`, `bus`, `bicycle`, `van`, `other` |
| `severity` | string | `minor`, `injury`, `fatal`, `unknown` |
| `place_name` | string or null | A readable place name |
| `lat`, `lng` | number or null | Map location; `null` if not found |
| `status` | string | `reported`, `needs_review`, `verified` |
| `ai_confidence` | number | 0 to 1 |
| `reported_at` | ISO date-time | When the accident happened (the user can set it; default is now) |
| `created_at` | ISO date-time | When the report was saved |

### 6.2 Backend API (called by the frontend)

Base URL: `http://localhost:5000/api` (local) — the hosted URL is added later.

**`GET /api/accidents`** — list of accidents, newest first

| Query parameter | Example | Meaning |
| --- | --- | --- |
| `since` | `today`, `week`, `all` | Time filter (default: `week`) |
| `severity` | `injury` | Only this severity |
| `near` | `8.4846,124.6531` | Only accidents near this point |
| `radius_m` | `1000` | Distance for `near`, in meters (default 1000) |

Response `200`:
```json
{ "count": 2, "accidents": [ { /* Accident */ }, { /* Accident */ } ] }
```

**`GET /api/accidents/:id`** — one accident. Response `200`: an Accident object. Response `404` if not found.

**`POST /api/accidents`** — report a new accident

Request body:
```json
{ "description": "motorcycle hit a jeep near Limketkai, one injured", "reported_at": "2026-12-22T08:15:00+08:00" }
```
- `description` is required (10 to 500 characters).
- `reported_at` is optional (default: now).
- Optional `lat` and `lng`, if the user tapped the map. These are used if the AI finds no place.

What the backend does: saves the report → calls the AI service `/classify` → saves the AI result → returns the Accident.
Response `201`: the new Accident object.
If the AI service fails, the backend still saves the report with `status: "needs_review"` and `severity: "unknown"`.

**`PATCH /api/accidents/:id`** — correct or verify an accident
Body may contain any of: `type`, `vehicles`, `severity`, `place_name`, `lat`, `lng`, `status`. Response `200`: the updated Accident.

**Errors (all routes):**
```json
{ "error": { "code": "VALIDATION_ERROR", "message": "description must be 10 to 500 characters" } }
```
Codes: `VALIDATION_ERROR` (400), `NOT_FOUND` (404), `SERVER_ERROR` (500).

### 6.3 AI service API (called only by the backend)

Base URL: `http://localhost:8000`

**`POST /classify`**

Request:
```json
{ "text": "motorcycle hit a jeep near Limketkai, one injured", "reported_at": "2026-12-22T08:15:00+08:00" }
```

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
- `location_source`: `cdo_places`, `geocoder` or `none`.
- `needs_review` is `true` when the AI is not sure (low confidence or no location found).
- The backend sets the accident's `status` to `needs_review` when `needs_review` is `true`.

**`GET /health`** → `{ "status": "ok" }`

---

## 7. How we work together

- The contract is agreed, so everyone builds **at the same time**:
  - Frontend uses a fake `accidents.json` in the exact Accident shape.
  - Backend uses a fake AI function that returns the exact `/classify` shape.
  - AI integration tests `/classify` alone with sample reports.
- **One repo** with `frontend/`, `backend/`, `ai-service/`, `docs/api.md`.
- **Tasks** are GitHub Issues on the [Bantay Dalan tasks](https://github.com/orgs/bantay-dalan/projects) board. Frontend = #1–10, backend = #11–20, AI = #21–30.
- **One branch per task** (`feature/...`, `fix/...`, `ai/...`), then a **Pull Request** with `Fixes #<number>`, then **Enable auto-merge**. It merges when **one teammate approves**. Nobody pushes directly to `main`.
- **Pull `main` often.**
- **Check-ins:** 15 minutes, 2–3 times a week: what I did, what's next, what's blocking me.
- **Integration day:** once a week, run everything together and fix what doesn't connect.
- **Secrets:** API keys and database passwords go in `.env` files only. Commit a `.env.example` with empty values.

## 8. Milestones

| When | Goal |
| --- | --- |
| End of week 1 | Repo, task board and contract ready (done) |
| End of week 2 | Each part works alone, with fake data |
| End of week 3 | All parts connected: report → AI → map |
| Week 4+ | AI improvements, testing, README, demo |
