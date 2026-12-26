# AI service

Python + FastAPI. Reads accident reports and returns structured data for the backend. See the brief: [docs/roles/ai-integration.md](../docs/roles/ai-integration.md) and the contract: [docs/api.md](../docs/api.md).

## Setup

```bash
cd ai-service
python -m venv .venv
.venv\Scripts\activate        # Windows  (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
cp .env.example .env          # set LLM_API_KEY and LLM_MODEL
uvicorn app.main:app --reload --port 8000
```

Docs page: http://localhost:8000/docs

`/classify` sends the report to Gemini and returns the answer in the exact contract shape. `lat` and `lng` are `null` until the location lookup is added.

If Gemini is slow, down or gives an answer we don't allow, the service asks one more time. If that fails too, it returns `502` with a short message and no accident data. A bad request returns `422`.

Run the tests: `pytest`

## Evaluation results

| Version | Type | Severity | Vehicles | Place | Avg latency |
| --- | --- | --- | --- | --- | --- |
| Baseline | – | – | – | – | – |
