# Role Guide: Frontend (Bantay Dalan)

**Owner:** [@Sidnaur](https://github.com/Sidnaur) · **Folder:** `frontend/` · **Issues:** #1–10

> **How to use this file with AI:** create a Claude Project (or a new chat). Add **this file**, **`docs/api.md`** and **`docs/github-guide.md`** as project knowledge. Then start each task with the prompt given under that task below. One chat per task works best.

---

## Instructions for the AI assistant

- I am the **frontend developer** on a 3-person student team. I'm new to team projects and GitHub. Help me build my part and **explain** the code in simple words, including *why* we do it this way.
- Follow the **API contract** in `docs/api.md` exactly. Do not rename fields or routes. If something seems wrong, tell me so I can ask the team. Don't change it yourself.
- The frontend **only calls the backend API**. Never call the AI service or any LLM from the frontend. Never put API keys in frontend code.
- Simple, readable code. Small components, one job each. No extra libraries unless we need them.
- Work in **small steps** that I can run and commit one at a time. After each step, tell me how to test it and give me a commit message.
- Only change files inside `frontend/`.
- When I paste an error, explain what it means first, then the fix.

---

## Project in short

**Bantay Dalan** is a website that tracks road accidents around **Cagayan de Oro City (CDO)**. People type what happened (often in English, Bisaya or Taglish). The backend saves it and asks the AI service to read it. The AI returns the accident type, vehicles, severity and place on the map. **My job is everything the user sees.**

```
Frontend (me)  →  Backend API  →  AI service
React app         Express + DB    FastAPI + LLM
```

## Who I work with

| Person | What I need from them | What they need from me |
| --- | --- | --- |
| **Backend** ([@Aarongel205](https://github.com/Aarongel205)) | The API running locally, then the hosted URL | Bug reports if the API answers differently from the contract |
| **AI** ([@CedBentuzal](https://github.com/CedBentuzal)) | Sample reports for demo data | Nothing directly. I never call the AI service. |

**I don't have to wait for anyone.** I start with fake data (task #2), then switch to the real backend later (task #8).

---

## Tech

- **React + Vite + Tailwind CSS**
- **Leaflet** via **react-leaflet**, with **OpenStreetMap** tiles (free, no key). Don't forget `import "leaflet/dist/leaflet.css"`.
- **React Router** for pages
- `fetch` for API calls, all in one file: `src/api/accidents.js`
- CDO map center: about `[8.4542, 124.6319]`, zoom 13

## Folder structure

```
frontend/
├── src/
│   ├── api/accidents.js        ALL calls to the backend (one place)
│   ├── components/
│   │   ├── AccidentMap.jsx     map + pins + legend
│   │   ├── AccidentList.jsx
│   │   ├── AccidentCard.jsx
│   │   ├── Filters.jsx
│   │   ├── ReportForm.jsx
│   │   └── SeverityBadge.jsx
│   ├── pages/
│   │   ├── MapPage.jsx         map + list + filters  (route "/")
│   │   ├── ReportPage.jsx      report form           (route "/report")
│   │   └── AccidentDetailsPage.jsx                   (route "/accidents/:id")
│   ├── mock/accidents.json     fake data in the exact contract shape
│   ├── utils/format.js         date + label helpers
│   ├── App.jsx
│   └── main.jsx
├── .env.example                VITE_API_URL=
└── package.json
```

## The contract I use (short version; full version in `docs/api.md`)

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
- `lat` / `lng` can be `null`: show it in the list, not on the map.

| Method and route | Use | Response |
| --- | --- | --- |
| `GET /accidents?since=today\|week\|all&severity=...` | Map and list | `{ "count": 2, "accidents": [ ... ] }` |
| `GET /accidents/:id` | Details page | One Accident, or `404` |
| `POST /accidents` | Report form | `201` + the new Accident |
| `PATCH /accidents/:id` | Fix or verify (later) | The updated Accident |

POST body: `{ "description": "...", "reported_at": "...", "lat": null, "lng": null }`. `description` is required, 10 to 500 characters.

Errors: `{ "error": { "code": "VALIDATION_ERROR", "message": "..." } }`. Show `message` to the user.

## UI rules

- **Severity colors:** `fatal` red, `injury` orange, `minor` yellow, `unknown` gray. Add a legend on the map.
- **"Needs review" badge** on accidents with `status: "needs_review"`.
- **Readable labels:** `self_accident` → "Self accident", `jeepney` → "Jeepney".
- **Times in Philippine time**, for example "Dec 22, 8:15 AM" (`Intl.DateTimeFormat` with `timeZone: "Asia/Manila"`).
- **Mobile first.** Most users are on phones. Test at 375px width (browser DevTools → phone icon).
- **Keep it plain.** Clean and simple, not flashy.

---

## Tasks, step by step

For every task: follow **`docs/github-guide.md` section 4** (branch → commit → push → PR with `Fixes #N` → auto-merge).

### #1 Set up React + Vite + Tailwind + routing
**Branch:** `feature/1-setup`
1. Inside `frontend/`, create a Vite React app, install Tailwind, React Router, `leaflet` and `react-leaflet`.
2. Create 3 empty pages and the routes `/`, `/report`, `/accidents/:id`, plus a simple top bar with links.
3. Create `.env.example` with `VITE_API_URL=`.

**Done when:** `npm run dev` opens the app and the links switch pages.
**Prompt:** *"Task #1. Set up the frontend folder exactly like the folder structure in my role guide: Vite + React + Tailwind + React Router + react-leaflet. Give me the commands one by one, then the files."*

### #2 Mock data and API helper with a mock switch
**Branch:** `feature/2-mock-api`
1. Put 8–10 fake accidents in `src/mock/accidents.json`. Use the **exact** Accident shape, real CDO places (Limketkai, Divisoria, Carmen, Bulua, Gusa, Kauswagan…), all severities, one with `lat: null`, and one with `status: "needs_review"`.
2. In `src/api/accidents.js`, write `getAccidents(filters)`, `getAccident(id)`, `createAccident(body)` and `updateAccident(id, body)`.
3. Add `const USE_MOCK = true`. When true, return mock data after a short fake delay (e.g. 500 ms), so the loading states are real. When false, call `VITE_API_URL`.

**Done when:** a page can call `getAccidents()` and log the list.
**Prompt:** *"Task #2. Write src/mock/accidents.json and src/api/accidents.js with a USE_MOCK switch, following the contract exactly. The rest of the app must never know whether data is mock or real."*

### #3 Map page with pins and severity colors
**Branch:** `feature/3-map`
1. `AccidentMap.jsx`: map centered on CDO, OSM tiles, one marker per accident that has `lat`/`lng`.
2. Color each marker by severity (`CircleMarker` is the easiest). Click a pin → popup with type, place, time and a "Details" link.
3. Add the legend.

**Done when:** pins show in the right CDO spots with the right colors; the accident with `lat: null` doesn't crash anything.
**Prompt:** *"Task #3. Build AccidentMap.jsx with react-leaflet: CDO center, OSM tiles, CircleMarkers colored by severity, popup with a Details link, and a legend. Skip accidents with null lat/lng."*

### #4 Accident list with filters
**Branch:** `feature/4-list-filters`
1. `Filters.jsx`: time (`today` / `week` / `all`, default `week`) and severity (all / each value).
2. Filters change the query that `getAccidents()` sends. The map and the list use the **same** data.
3. `AccidentCard.jsx`: severity badge, type, vehicles, place (or "Location unknown"), time, "Needs review" badge.

**Done when:** changing a filter updates both the map and the list.
**Prompt:** *"Task #4. Add Filters.jsx and AccidentList/AccidentCard on the map page. Keep the filter state in MapPage and pass it to getAccidents(). In mock mode, filter the mock data the same way the backend would."*

### #5 Accident details page
**Branch:** `feature/5-details`
Show every field, a small map with the pin, the original description, and the AI confidence as a percent. Handle loading, `404` ("Accident not found") and other errors.

**Prompt:** *"Task #5. Build AccidentDetailsPage for /accidents/:id with loading, not-found and error states."*

### #6 Report form with validation, loading and result
**Branch:** `feature/6-report-form`
1. Textarea for the description (show a character counter; 10–500 characters), date-time input for "when" (default: now).
2. Optional: tap a small map to set `lat`/`lng`.
3. On submit: disable the button and show *"Reading your report…"* (the AI takes a few seconds).
4. On success: show what the AI found (type, severity, place, "needs review" if so) and a link to the details page.

**Done when:** the form blocks a 5-character description, and a valid one shows the result.
**Prompt:** *"Task #6. Build ReportForm.jsx: validation (10–500 chars), optional map tap for lat/lng, loading state, and a result card. Send reported_at as an ISO string with +08:00."*

### #7 Error messages for failed requests
**Branch:** `feature/7-errors`
Every page shows a friendly message when a request fails: the backend's `error.message` if there is one, otherwise *"Can't reach the server. Try again."* with a **Try again** button.

**Prompt:** *"Task #7. Make api/accidents.js throw an error with the backend's error.message, and add a reusable ErrorMessage component with a retry button. Use it on all pages."*

### #8 Connect to the real backend
**Branch:** `feature/8-real-api`
**Wait for:** the backend running (ask @Aarongel205 for issues #13–15).
1. In your own `.env` (not committed): `VITE_API_URL=http://localhost:5000/api`.
2. Set `USE_MOCK = false`. Test every page.
3. If the API answers differently from the contract, **tell the backend; don't "fix" it in the frontend.**

**Prompt:** *"Task #8. I switched USE_MOCK to false. Here is the error / response I get: … Is it my code or the backend not following the contract?"*

### #9 Mobile layout polish
**Branch:** `feature/9-mobile`
Test every page at 375px. Map and list stack on phones, side by side on desktop. Buttons big enough to tap. No sideways scrolling.

### #10 Deploy to Vercel
**Branch:** `feature/10-deploy`
1. Import the repo on Vercel, set **Root Directory** to `frontend`, add `VITE_API_URL` = the backend's hosted URL + `/api`.
2. Add a `vercel.json` rewrite so refreshing `/accidents/12` doesn't give a 404.
3. Give the URL to the backend person so they can add it to `FRONTEND_URL` (CORS).

**Prompt:** *"Task #10. Walk me through deploying frontend/ to Vercel, including the SPA rewrite and the env variable."*

---

## Common mistakes to avoid

- Calling `fetch` inside components everywhere. All calls go through `src/api/accidents.js`.
- Showing raw values like `self_accident`. Use readable labels.
- Forgetting the Leaflet CSS (the map looks broken).
- Crashing on `lat: null` or `place_name: null`.
- Committing `.env` or `node_modules`.

## Done means

- All 4 pages work on phone and desktop, with loading and error states
- Works with mock data **and** with the real backend
- Deployed on Vercel
- `frontend/README.md` says how to run it (`npm install`, `.env`, `npm run dev`)
