from __future__ import annotations

import os
from typing import Any

import requests
from flask import Flask, jsonify, request

from api_client import ExternalAPIError, RateLimitExceeded, fetch_data_from_api
from pipeline import detect_anomalies, generate_reports, prepare_history_data
from pipeline.cleaning import DataSchemaError
from rate_limiter import DailyRateLimiter


app = Flask(__name__)
limiter = DailyRateLimiter(int(os.getenv("API_RATE_LIMIT", "1000")))


def analyze_data(
    indicator: str,
    country: str,
    question: str,
    *,
    session: requests.Session | Any = requests,
) -> str:
    """Build an analysis prompt and ask Ollama for a semantic summary."""
    raw_data = fetch_data_from_api(indicator, country, session=session, limiter=limiter)
    if raw_data.empty:
        return "La API no devolvio datos."
    data = detect_anomalies(prepare_history_data(raw_data))
    report_options = {
        "output_dir": os.getenv("REPORTS_DIR", "reports"),
        "indicator": indicator,
        "country": country,
        "question": question,
    }
    generate_reports(data, **report_options)
    sample = data.head(10).to_markdown(index=False)
    stats = data.describe(include="all").to_markdown()
    anomaly_count = int(data["is_anomaly"].sum())
    prompt = (
        f"Datos:\n{sample}\n\nEstadisticas:\n{stats}"
        f"\n\nAnomalias detectadas: {anomaly_count}"
        f"\n\nPregunta: {question}"
    )
    ollama_url = os.getenv("OLLAMA_URL", "http://localhost:11434/api/generate")
    response = session.post(
        ollama_url,
        json={"model": os.getenv("OLLAMA_MODEL", "qwen3:8b"), "prompt": prompt, "stream": False},
        timeout=60,
    )
    response.raise_for_status()
    result = response.json()
    summary = str(result.get("response", "No se recibio respuesta de Ollama."))
    generate_reports(data, summary=summary, **report_options)
    return summary


@app.post("/analyze")
def analyze_endpoint():
    body = request.get_json(silent=True) or {}
    missing = [field for field in ("indicator", "country", "question") if not body.get(field)]
    if missing:
        return jsonify({"error": f"missing fields: {', '.join(missing)}"}), 400
    try:
        summary = analyze_data(body["indicator"], body["country"], body["question"])
    except RateLimitExceeded as exc:
        return jsonify({"error": str(exc)}), 429
    except DataSchemaError as exc:
        return jsonify({"error": str(exc)}), 502
    except ExternalAPIError as exc:
        return jsonify({"error": str(exc)}), 502
    except requests.RequestException as exc:
        return jsonify({"error": f"Ollama request failed: {exc}"}), 502
    return jsonify({"summary": summary, "requests_used_today": limiter.count})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))