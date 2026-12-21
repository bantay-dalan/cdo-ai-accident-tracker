# Bantay Dalan

**Road accident tracker for Cagayan de Oro City.** People report an accident in plain words — English, Bisaya or Taglish — and AI reads the report, fills in the type, vehicles, severity and place, and pins it on a map.

> *Bantay Dalan* is Bisaya for "watch the road".

## How it works

```
[Frontend]  --->  [Backend API]  --->  [PostgreSQL + PostGIS]
 React + Leaflet   Node + Express
                        |
                        v
                   [AI service]  --->  LLM
                   Python + FastAPI
```

The frontend only talks to the backend. Only the backend calls the AI service.

## Tech stack

| Part | Tech |
| --- | --- |
| Frontend | React, Vite, Tailwind CSS, Leaflet + OpenStreetMap |
| Backend + API | Node.js, Express |
| Database | PostgreSQL + PostGIS (Supabase) |
| AI service | Python, FastAPI, Pydantic, an LLM with JSON output |
| Hosting | Vercel (frontend), Render (backend, AI service) |

## Repository structure

```
cdo-ai-accident-tracker/
├── frontend/          React app (map, report form, list)
├── backend/           Express API + database
├── ai-service/        FastAPI service: /classify, locations, evaluation
└── docs/
    ├── api.md         API contract — everyone follows this
    └── roles/         brief for each role (also good context for AI assistants)
```

## Team

| Role | Member | Brief |
| --- | --- | --- |
| Frontend | [@Sidnaur](https://github.com/Sidnaur) | [docs/roles/frontend.md](docs/roles/frontend.md) |
| Backend + API | [@Aarongel205](https://github.com/Aarongel205) | [docs/roles/backend-api.md](docs/roles/backend-api.md) |
| AI integration | [@CedBentuzal](https://github.com/CedBentuzal) | [docs/roles/ai-integration.md](docs/roles/ai-integration.md) |

## How we work

1. **Read [`docs/api.md`](docs/api.md) first.** Never change the contract without telling the team.
2. Pick an Issue, then make a branch: `feature/...`, `fix/...` or `ai/...`.
3. Open a Pull Request; one teammate reviews it before merging. No direct pushes to `main`.
4. Pull `main` often.
5. Secrets go in `.env` only. Each part has a `.env.example`.

## Running it locally

Each part has its own README with setup steps:
- [frontend/README.md](frontend/README.md)
- [backend/README.md](backend/README.md)
- [ai-service/README.md](ai-service/README.md)

## Status

In development — MVP: report form, AI classification, map and list.
