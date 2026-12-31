# Data Pipeline with LLM Analysis

[![CI](https://github.com/jotapeeeeeeee/PipelineData-AI-Driven/actions/workflows/ci.yml/badge.svg)](https://github.com/jotapeeeeeeee/PipelineData-AI-Driven/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3-000000?logo=flask)
![Ollama](https://img.shields.io/badge/LLM-Ollama%20(local)-111111)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)

A Flask API that pulls economic indicator history from an external API, cleans and enriches it, flags anomalies, writes portable reports (CSV, Markdown, HTML) and asks a **local LLM** (Ollama) to summarize the result. Everything runs on your machine: no data is sent to a cloud LLM.

---

## Architecture

```mermaid
flowchart LR
    C["Client / n8n cron"] -->|"POST /analyze"| A["Flask API (app.py)"]
    A --> L["DailyRateLimiter"]
    L --> X["api_client: statisticsoftheworld"]
    X --> P1["cleaning"]
    P1 --> P2["transformation"]
    P2 --> P3["anomalies (z-score + IQR)"]
    P3 --> R["reporting: CSV / MD / HTML"]
    P3 --> O["Ollama (qwen3:8b)"]
    O --> R
    O -->|"summary JSON"| C
```

| Stage | Module | What it does |
| :--- | :--- | :--- |
| Ingestion | [`api_client.py`](api_client.py) | Calls the history endpoint with the key in the `X-API-Key` header, 15 s timeout, typed errors (`ExternalAPIError`, `RateLimitExceeded`). |
| Rate limiting | [`rate_limiter.py`](rate_limiter.py) | Thread-safe budget of `API_RATE_LIMIT` calls per UTC day, reset at midnight UTC. |
| Cleaning | [`pipeline/cleaning.py`](pipeline/cleaning.py) | Normalizes column names, validates `year`/`value`, casts types, drops invalid rows, deduplicates by year and sorts. |
| Transformation | [`pipeline/transformation.py`](pipeline/transformation.py) | Adds `value_change`, `value_change_pct`, `rolling_mean` and `value_zscore`. |
| Anomalies | [`pipeline/anomalies.py`](pipeline/anomalies.py) | Flags outliers by z-score and IQR and combines them into `is_anomaly`. |
| Reporting | [`pipeline/reporting.py`](pipeline/reporting.py) | Writes `<indicator>_<country>.{csv,md,html}` to `REPORTS_DIR` with sanitized file names. |
| Summary | [`app.py`](app.py) | Builds a prompt with a data sample, stats and anomaly count, and calls Ollama. |

The cleaning, transformation, anomaly and reporting stages are pure functions with no network access, so they are fully unit-tested offline.

---

## Quick start

### 1. Configure

```bash
cp .env.example .env
# edit .env and set SOTW_API_KEY
```

| Variable | Default | Description |
| :--- | :--- | :--- |
| `SOTW_API_KEY` | – | API key, sent only as the `X-API-Key` header. Never commit it. |
| `SOTW_API_URL` | `https://statisticsoftheworld.com/api/v2/history` | History endpoint. |
| `OLLAMA_URL` | `http://ollama:11434/api/generate` | Ollama generate endpoint. |
| `OLLAMA_MODEL` | `qwen3:8b` | Model used for the summary. |
| `API_RATE_LIMIT` | `1000` | Max external API calls per UTC day. |
| `REPORTS_DIR` | `reports` | Output folder for reports. |

### 2. Run with Docker Compose

```bash
docker compose up -d --build
docker compose exec ollama ollama pull qwen3:8b   # first run only
```

Services:

- **app**: Flask API on `http://localhost:5000`
- **ollama**: local LLM on `http://localhost:11434`
- **n8n**: scheduler UI on `http://localhost:5005`

### 3. Call the API

```bash
curl -X POST http://localhost:5000/analyze \
  -H "Content-Type: application/json" \
  -d '{"indicator":"NY.GDP.MKTP.CD","country":"USA","question":"What is the overall trend?"}'
```

Responses:

| Status | When |
| :--- | :--- |
| `200` | `{"summary": "...", "requests_used_today": N}` |
| `400` | `indicator`, `country` or `question` is missing |
| `429` | Daily API budget exhausted |
| `502` | External API, schema validation or Ollama failed |

Reports are written to `reports/` (mounted as a volume).

---

## Scheduling with n8n

1. Open `http://localhost:5005`.
2. Add a **Schedule Trigger** (for example `0 1 * * *`, daily at 01:00).
3. Add an **HTTP Request** node: `POST http://app:5000/analyze` with the JSON body above.
4. Optionally forward the summary with an **Email**, **Slack** or **Telegram** node.

---

## Development

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m pytest -q
```

Tests in [`tests/test_pipeline.py`](tests/test_pipeline.py) use fake sessions and the fixture [`data/sample_api_response.json`](data/sample_api_response.json), so no API key, network or Ollama instance is needed. They cover request parameters and auth header, HTTP error handling, UTC day reset of the limiter, schema validation, IQR outlier detection and report generation. CI runs them on every push via GitHub Actions.

### Project structure

```
.
├── app.py                  # Flask API + Ollama summary
├── api_client.py           # External API client
├── rate_limiter.py         # Daily UTC rate limiter
├── pipeline/
│   ├── cleaning.py
│   ├── transformation.py
│   ├── anomalies.py
│   └── reporting.py
├── data/sample_api_response.json
├── tests/test_pipeline.py
├── config.yaml
├── Dockerfile
├── docker-compose.yml
├── .env.example
└── .github/workflows/ci.yml
```

---

## Security notes

- Secrets live only in `.env` (git-ignored); the API key is never logged or embedded in URLs.
- All outbound calls have explicit timeouts; upstream failures map to `502` instead of leaking stack traces.
- Report file names are sanitized before writing to disk.
- Ollama runs locally, so analyzed data never leaves your infrastructure.

## Roadmap

- Pin `ollama` and `n8n` image versions instead of `latest`.
- Run the app container as a non-root user and add a `/health` endpoint.
- Cache API responses to save rate-limit budget.
- Add charts (Matplotlib) to the HTML report.
- Export Prometheus metrics (latency, errors, LLM calls).

---

Built by [Juan Pablo Toledo](https://github.com/jotapeeeeeeee).
