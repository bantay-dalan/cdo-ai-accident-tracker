# Bantay Dalan

**Road accident tracker for Cagayan de Oro City.** People report an accident in plain words (English, Bisaya or Taglish). AI reads the report, fills in the type, vehicles, severity and place, and pins it on a map.

*Bantay Dalan* is Bisaya for "watch the road".

**Live demo:** coming soon · **Task board:** [Bantay Dalan tasks](https://github.com/orgs/bantay-dalan/projects) · **API contract:** [docs/api.md](docs/api.md)

## Features

**MVP**
- Report an accident by typing what happened and where
- AI fills in the type, vehicles, severity and place, and finds it on the map
- Map of accidents, colored by severity
- List of recent accidents with filters (today, this week, by severity)
- Reports the AI isn't sure about are marked "Needs review"

**Later**
- Duplicate detection (merge reports of the same accident)
- Daily AI summary
- Hotspot map

## How it works

```
[Frontend]  --->  [Backend API]  --->  [PostgreSQL + PostGIS]
 React + Leaflet   Node + Express
                        |
                        v
                   [AI service]  --->  LLM
                   Python + FastAPI
```

The frontend only talks to the backend. Only the backend calls the AI service, and only the backend and AI service hold API keys.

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
├── frontend/          React app: map, report form, list
├── backend/           Express API + database
├── ai-service/        FastAPI service: /classify, locations, evaluation
└── docs/
    ├── api.md         API contract (everyone follows this)
    ├── github-guide.md  how we use GitHub, step by step (start here if you're new)
    └── roles/         step-by-step guide for each role (feed it to your AI assistant)
```

## Team

| Role | Member | Issues | Brief |
| --- | --- | --- | --- |
| Frontend | [@Sidnaur](https://github.com/Sidnaur) | [frontend](../../issues?q=is%3Aissue+label%3Afrontend) | [docs/roles/frontend.md](docs/roles/frontend.md) |
| Backend + API | [@Aarongel205](https://github.com/Aarongel205) | [backend](../../issues?q=is%3Aissue+label%3Abackend) | [docs/roles/backend-api.md](docs/roles/backend-api.md) |
| AI integration | [@CedBentuzal](https://github.com/CedBentuzal) | [ai](../../issues?q=is%3Aissue+label%3Aai) | [docs/roles/ai-integration.md](docs/roles/ai-integration.md) |

## Getting started

```bash
git clone https://github.com/bantay-dalan/cdo-ai-accident-tracker.git
cd cdo-ai-accident-tracker
```

Then follow the setup steps for your part:
- [frontend/README.md](frontend/README.md)
- [backend/README.md](backend/README.md)
- [ai-service/README.md](ai-service/README.md)

Each part has a `.env.example`. Copy it to `.env` and fill in your own values. Never commit `.env`.

## How we work

1. **New to GitHub? Read [docs/github-guide.md](docs/github-guide.md) first.** Then read [docs/api.md](docs/api.md) and your role guide. Never change the contract without telling the team.
2. **Pick an Issue** from the [task board](https://github.com/orgs/bantay-dalan/projects) and assign it to yourself.
3. **Make a branch** from the latest `main`:
   ```bash
   git checkout main
   git pull
   git checkout -b feature/map-page      # or fix/..., ai/..., docs/...
   ```
4. **Commit and push** your branch, then **open a Pull Request** into `main`. Write `Fixes #<issue number>` in the description.
5. Click **Enable auto-merge** on the PR. When **one teammate approves** and there are no conflicts, it merges by itself.
6. **Review each other's PRs within a day**, so nobody's work gets stuck.

Rules: no direct pushes to `main`, no API keys in code, and pull `main` often.

## Milestones

| When | Goal |
| --- | --- |
| Week 1 | Contract agreed, repo and task board set up ✅ |
| Week 2 | Each part works on its own, with fake data |
| Week 3 | All parts connected: report → AI → map |
| Week 4+ | AI improvements, testing, deployment, demo |

## Status

In development: working toward the MVP.
