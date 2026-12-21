# Role Brief: Frontend — CDO Accident Tracker

> **How to use this file:** give this file to your AI assistant at the start of a chat, together with `docs/api.md`. This file is enough for the AI to understand your part.

## Instructions for the AI assistant

- I am the **frontend developer** on a 3-person student team. Help me build my part and help me **understand** the code. Explain new things in simple words.
- Follow the **API contract** in this file exactly. Do not rename fields or routes. If something in the contract seems wrong, tell me so I can ask the team; don't change it yourself.
- The frontend **only calls the backend API**. Never call the AI service or any LLM from the frontend, and never put API keys in frontend code.
- Prefer simple, readable code over clever code. Small components, one job each.
- Work in small steps that I can test and commit one at a time.

## Project in short

A website that tracks road accidents around **Cagayan de Oro City**. People type what happened; AI (on the server) fills in type, vehicles, severity and place; the site shows accidents on a **map** and in a **list**.

## My job

Everything the user sees:
1. **Map page**: accidents as pins, colored by severity
2. **Report form**: type what happened and when, optionally tap the map
3. **Accident list**: newest first, with filters
4. **Accident details**: all fields of one accident

## Tech

- React + Vite + Tailwind CSS
- **Leaflet** with **react-leaflet** and **OpenStreetMap** tiles (free, no key)
- Fetching data: `fetch` or axios, with one shared API file
- Map center for CDO: about `lat 8.4542, lng 124.6319`, zoom 13

## Suggested folder structure

```
frontend/
├── src/
│   ├── api/accidents.js        all calls to the backend (one place)
│   ├── components/
│   │   ├── AccidentMap.jsx
│   │   ├── AccidentList.jsx
│   │   ├── AccidentCard.jsx
│   │   ├── ReportForm.jsx
│   │   └── Filters.jsx
│   ├── pages/
│   │   ├── MapPage.jsx
│   │   ├── ReportPage.jsx
│   │   └── AccidentDetailsPage.jsx
│   ├── mock/accidents.json     fake data in the exact contract shape
│   ├── App.jsx
│   └── main.jsx
├── .env.example                VITE_API_URL=
└── package.json
```

## API contract (what I use)

Base URL: `import.meta.env.VITE_API_URL`, for example `http://localhost:5000/api`.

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
- `severity`: `minor`, `injury`, `fatal`, `unknown`
- `status`: `reported`, `needs_review`, `verified`
- `lat` / `lng` can be `null` (location not found): show these in the list but not on the map.

**Routes:**

| Method and route | Use | Response |
| --- | --- | --- |
| `GET /accidents?since=today\|week\|all&severity=...` | Map and list | `{ "count": 2, "accidents": [ ... ] }` |
| `GET /accidents/:id` | Details page | One Accident (404 if missing) |
| `POST /accidents` | Report form | `201` + the new Accident |
| `PATCH /accidents/:id` | Fix or verify (later) | Updated Accident |

**POST body:**
```json
{ "description": "motorcycle hit a jeep near Limketkai, one injured", "reported_at": "2026-12-22T08:15:00+08:00", "lat": null, "lng": null }
```
- `description` is required, 10 to 500 characters (check this in the form too).
- `lat` / `lng` are optional: send them if the user tapped the map.

**Errors:** `{ "error": { "code": "VALIDATION_ERROR", "message": "..." } }` → show `message` to the user.

## Working before the backend is ready

1. Put 8–10 fake accidents in `src/mock/accidents.json` (exact shape above, CDO locations).
2. In `src/api/accidents.js`, use a switch: `const USE_MOCK = true`. When true, return the mock data; when false, call the real API.
3. When the backend is ready, set `USE_MOCK = false`. Nothing else should need to change.

## UI details

- **Severity colors:** `fatal` = red, `injury` = orange, `minor` = yellow, `unknown` = gray. Add a small legend on the map.
- **Status badge:** show "Needs review" on accidents with `status: "needs_review"`.
- **After submitting a report:** show a loading state (AI takes a few seconds), then show the result: what the AI found (type, severity, place) and the pin on the map.
- **Mobile first:** most people will use phones. The map and form must work on a small screen.
- Show times in Philippine time, for example "Dec 22, 8:15 AM".

## Task list (make each one a GitHub Issue)

1. Set up React + Vite + Tailwind + routing
2. Mock data file and `api/accidents.js` with the mock switch
3. Map page with pins and severity colors
4. Accident list with filters (today / week / all, severity)
5. Accident details page
6. Report form with validation, loading state and result
7. Error messages for failed requests
8. Connect to the real backend (`USE_MOCK = false`)
9. Mobile layout polish
10. Deploy to Vercel

## Done means

- Works with the real backend, on desktop and phone
- No API keys in frontend code
- README section: how to run the frontend
