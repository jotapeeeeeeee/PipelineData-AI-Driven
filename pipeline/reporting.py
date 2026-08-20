"""Generate portable reports from the prepared history DataFrame."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd


def generate_reports(
    data: pd.DataFrame,
    *,
    output_dir: str | Path = "reports",
    indicator: str = "unknown",
    country: str = "unknown",
    question: str = "",
    summary: str = "",
) -> dict[str, str]:
    """Write Markdown, HTML, and CSV reports and return their paths."""
    if not isinstance(data, pd.DataFrame):
        raise TypeError("data must be a pandas DataFrame")
    if data.empty:
        raise ValueError("cannot generate reports from an empty DataFrame")

    directory = Path(output_dir)
    directory.mkdir(parents=True, exist_ok=True)
    stem = f"{_safe_name(indicator)}_{_safe_name(country)}"
    csv_path = directory / f"{stem}.csv"
    markdown_path = directory / f"{stem}.md"
    html_path = directory / f"{stem}.html"

    data.to_csv(csv_path, index=False)
    stats = data.describe(include="all").to_markdown()
    anomaly_count = int(data["is_anomaly"].sum()) if "is_anomaly" in data else 0
    title = f"Reporte de {indicator} para {country}"
    markdown = (
        f"# {title}\n\n"
        f"- Pregunta: {question or 'No especificada'}\n"
        f"- Filas procesadas: {len(data)}\n"
        f"- Anomalias detectadas: {anomaly_count}\n\n"
        f"## Resumen del modelo\n\n{summary or 'No disponible.'}\n\n"
        f"## Estadisticas\n\n{stats}\n\n"
        "## Datos procesados\n\n"
        f"{data.to_markdown(index=False)}\n"
    )
    markdown_path.write_text(markdown, encoding="utf-8")

    html = (
        "<!doctype html>\n<html lang=\"es\"><head>"
        f"<meta charset=\"utf-8\"><title>{title}</title></head><body>"
        f"<h1>{title}</h1><p><strong>Pregunta:</strong> "
        f"{_escape_html(question or 'No especificada')}</p>"
        f"<p><strong>Filas:</strong> {len(data)} | "
        f"<strong>Anomalias:</strong> {anomaly_count}</p>"
        f"<h2>Resumen del modelo</h2><p>{_escape_html(summary or 'No disponible.')}</p>"
        f"<h2>Datos procesados</h2>{data.to_html(index=False, border=1)}"
        "</body></html>\n"
    )
    html_path.write_text(html, encoding="utf-8")
    return {"csv": str(csv_path), "markdown": str(markdown_path), "html": str(html_path)}


def _safe_name(value: str) -> str:
    return "".join(character if character.isalnum() or character in "-_" else "_" for character in str(value))


def _escape_html(value: Any) -> str:
    text = str(value)
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")