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

## Evaluation

`eval/test_reports.json` has 20 sample reports in English, Bisaya and Taglish with the correct answers. To measure how well `/classify` does on them (about 3 minutes, uses the real Gemini):

```bash
python -m eval.run_eval
```

Run it before and after every change to the prompt, the model or the location lookup, and add a row here.

| Version | Type | Severity | Vehicles | Place | Avg latency | Slowest | Cost per report |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Baseline (2026-12-26, `gemini-3.5-flash-lite`) | 100% | 100% | 100% | 75% | 2.5 s | 5.5 s | $0.00037 |

- **Place** needs the official name, such as "Limketkai Center". Gemini only copies what the person typed, so all 5 misses are names like "Limketkai" or "Cogon". The CDO places list should fix these.
- **Cost** is what the paid tier would charge. We use the free tier, so we pay nothing.
- 20 reports is a small test and most of them are clearly written, so 100% does not mean Gemini is never wrong. The set will grow to 50+ with harder reports.
