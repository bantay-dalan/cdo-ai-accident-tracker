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

`/classify` returns a fixed fake answer for now (`"model": "fake"`), in the exact contract shape.

Run the tests: `pytest`

## Evaluation results

| Version | Type | Severity | Vehicles | Place | Avg latency |
| --- | --- | --- | --- | --- | --- |
| Baseline | – | – | – | – | – |
