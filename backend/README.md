# Backend + API

Node.js + Express + PostgreSQL/PostGIS. See the brief: [docs/roles/backend-api.md](../docs/roles/backend-api.md) and the contract: [docs/api.md](../docs/api.md).

## Setup (to be filled in by the backend member)

```bash
cd backend
npm install
cp .env.example .env   # set DATABASE_URL, AI_SERVICE_URL
npm run dev
```

Leave `AI_SERVICE_URL` empty to use the fake AI client.
