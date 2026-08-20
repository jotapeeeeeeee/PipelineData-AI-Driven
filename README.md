# 🧠 Data Pipeline with LLM Analysis

> Un pipeline **end‑to‑end** para ingesta, limpieza, transformación, análisis con LLM (Ollama), detección de anomalías y generación automatizada de reportes.  
> Todo orquestado con **Docker**, **n8n** y un **API REST** en Python.

![Python](https://img.shields.io/badge/Python-3.10-blue?logo=python)
![Pandas](https://img.shields.io/badge/Pandas-2.0-green?logo=pandas)
![Ollama](https://img.shields.io/badge/Ollama-Local-orange)
![Docker](https://img.shields.io/badge/Docker-Compose-blue?logo=docker)
![n8n](https://img.shields.io/badge/n8n-Workflow-purple)

---

## 📖 Índice

- [Visión General](#visión-general)
- [Arquitectura del Pipeline](#arquitectura-del-pipeline)
- [Componentes del Proyecto](#componentes-del-proyecto)
  - [1. Ingestión de Datos](#1-ingestión-de-datos)
  - [2. Limpieza de Datos](#2-limpieza-de-datos)
  - [3. Transformación](#3-transformación)
  - [4. Análisis con LLM](#4-análisis-con-llm)
  - [5. Detección de Anomalías](#5-detección-de-anomalías)
  - [6. Generación de Reportes](#6-generación-de-reportes)
  - [7. Envío Automático](#7-envío-automático)
- [Tecnologías Utilizadas](#tecnologías-utilizadas)
- [Estructura del Proyecto](#estructura-del-proyecto)
- [Configuración y Despliegue](#configuración-y-despliegue)
  - [Requisitos Previos](#requisitos-previos)
  - [Docker Compose](#docker-compose)
  - [Dockerfile y Dependencias](#dockerfile-y-dependencias)
- [Ejemplo de Uso](#ejemplo-de-uso)
  - [Dataset de Muestra](#dataset-de-muestra)
  - [Ejecución Manual](#ejecución-manual)
  - [Ejemplo de Output](#ejemplo-de-output)
- [Automatización con n8n](#automatización-con-n8n)
- [Funcionalidades Adicionales](#funcionalidades-adicionales)
- [Contribución](#contribución)
- [Licencia](#licencia)

---

## Visión General

Este proyecto implementa un **pipeline de datos inteligente** que combina el procesamiento tradicional con el análisis semántico de un LLM local (Ollama). Está diseñado para:

- **Automatizar** la limpieza y transformación de datos.
- **Detectar** anomalías mediante métodos estadísticos.
- **Generar** reportes enriquecidos (Markdown, HTML, PDF) con gráficos.
- **Enviar** notificaciones y archivos adjuntos por correo o Slack/Telegram.
- **Programar** ejecuciones periódicas con **n8n**.

Ideal para equipos de datos, analistas o cualquier persona que necesite un flujo robusto y extensible para el análisis de series temporales o conjuntos de datos tabulares.

---

## Arquitectura del Pipeline

```
[API statisticsoftheworld] → [Ingestión con requests] → [Limpieza/Transformación (Pandas)] → [Análisis LLM (Ollama)] → [Detección de Anomalías] → [Reportes] → [n8n/Envío]
```

Cada etapa está desacoplada y puede ser modificada o extendida de forma independiente.

---

## Componentes del Proyecto

### 1. Ingestión de Datos
- Soporte para **CSV** y **JSON**.
- Uso de `pandas` para una lectura eficiente.
- Configuración de rutas de entrada mediante `config.yaml`.
- Validación inicial de esquema.

### 2. Limpieza de Datos
- Manejo de valores nulos (`df.dropna()` o imputación).
- Tipado automático con `pandas`.
- Validación de esquemas (schema validation) para garantizar la consistencia.

### 3. Transformación
- Agrupaciones y agregaciones (media, suma, conteos).
- Creación de *features* derivadas (ej. promedios móviles).
- Normalización y escalado de datos.

### 4. Análisis con LLM
- Función `analyze_data()` que recibe:
  - Una muestra de los datos.
  - Estadísticas descriptivas (media, desviación, cuartiles).
  - Una pregunta del usuario (vía API o interfaz CLI).
- Integración con **Ollama** (modelo local, ejemplo `llama3.2`) para generar análisis semántico y contexto adicional.

### 5. Detección de Anomalías
- Métodos estadísticos:
  - **Z‑score**: valores que superan 3 desviaciones estándar.
  - **IQR (Rango Intercuartílico)**: outlier si está fuera de [Q1 − 1.5·IQR, Q3 + 1.5·IQR].
- La función `pipeline.anomalies.detect_anomalies()` añade marcas por método y una marca combinada `is_anomaly`.
- Los umbrales se pueden modificar al invocar la función mediante `zscore_threshold` e `iqr_multiplier`.

### 6. Generación de Reportes
- Plantillas en **Markdown** y **HTML**.
- Exportación de los datos procesados a **CSV**.
- Cada análisis genera archivos `.md`, `.html` y `.csv` en `REPORTS_DIR` (por defecto `reports/`).
- El reporte se genera antes de Ollama y se actualiza con el resumen del modelo cuando Ollama responde.
- Los reportes se almacenan en `./reports/`.

### 7. Envío Automático
- **SMTP** (Gmail/Outlook) para envío de correos con el reporte adjunto.
- Notificaciones a **Slack** y **Telegram** vía webhooks.
- Archivos adjuntos (PDF o HTML) generados automáticamente.

---

## Tecnologías Utilizadas

| Tecnología     | Propósito                                           |
|----------------|-----------------------------------------------------|
| **Python 3.10**| Lenguaje principal y lógica del pipeline.           |
| **Pandas**     | Manipulación y limpieza de datos.                   |
| **Requests**   | Comunicación con la API de Ollama y webhooks.      |
| **Matplotlib / Plotly** | Generación de gráficos estáticos e interactivos. |
| **Ollama**     | LLM local para análisis semántico.                  |
| **n8n**        | Orquestación y programación de tareas.              |
| **Docker**     | Contenerización y despliegue fácil.                 |
| **Prometheus / Grafana** (opcional) | Monitorización y métricas.                |

---

## Estructura del Proyecto

```
my-data-project/
├── data/
│   └── sample_api_response.json # Respuesta para pruebas locales
├── reports/                # Reportes generados (PDF, HTML, CSV)
├── Dockerfile              # Construcción de la imagen de la app
├── docker-compose.yml      # Orquestación de servicios
├── app.py                  # API REST y análisis con Ollama
├── api_client.py           # Cliente statisticsoftheworld
├── rate_limiter.py         # Límite diario UTC
├── pipeline/
│   ├── cleaning.py         # Validación, tipado, nulos y orden
│   ├── transformation.py   # Features derivadas y tendencia
│   └── anomalies.py        # Detección por z-score e IQR
├── config.yaml             # Configuración base
├── .env.example            # Variables de entorno documentadas
├── tests/                  # Pruebas unitarias sin llamadas externas
└── README.md               # Este documento
```

---

## Configuración y Despliegue

### Requisitos Previos
- **Docker** y **Docker Compose** instalados.
- (Opcional) **Ollama** localmente o mediante el contenedor incluido.
- (Opcional) Credenciales de SMTP / Slack / Telegram para notificaciones.

### Docker Compose

El archivo `docker-compose.yml` levanta tres servicios:

```yaml
version: '3.8'

services:
  app:
    build: .
    ports:
      - "5000:5000"
    volumes:
      - ./data:/app/data
      - ./reports:/app/reports
    depends_on:
      - ollama
      - n8n

  ollama:
    image: ghcr.io/ollama/ollama:latest
    ports:
      - "11434:11434"
    volumes:
      - ./models:/models

  n8n:
    image: n8n/n8n:latest
    ports:
      - "5005:5005"
    volumes:
      - ./n8n-workflow:/root/.n8n
```

- **app**: El pipeline y la API REST.
- **ollama**: Servicio LLM local.
- **n8n**: Automatización y scheduler (accesible en `http://localhost:5005`).

### Dockerfile y Dependencias

**Dockerfile** (mínimo):
```dockerfile
FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["python", "app.py"]
```

**requirements.txt**:
```
pandas
requests
matplotlib
plotly
pyyaml
flask
```

---

## Ejemplo de Uso

### Configuración de la API externa

Copia `.env.example` como `.env` y sustituye `SOTW_API_KEY`. La clave se envía únicamente como cabecera `X-API-Key`; nunca se incluye en el código. `API_RATE_LIMIT` limita las llamadas de ingesta por día UTC y el contador se reinicia al cambiar la fecha.

La petición esperada es `POST /analyze`:

```json
{
  "indicator": "NY.GDP.MKTP.CD",
  "country": "USA",
  "question": "¿Cuál es la tendencia de los datos?"
}
```

La app devuelve un `400` si faltan campos, un `502` si la API externa o Ollama fallan, y el resumen junto con `requests_used_today` si todo funciona.

### Limpieza y transformación

La respuesta `data` se convierte en un `DataFrame` y pasa por dos módulos deterministas:

1. `pipeline.cleaning`: normaliza nombres, valida `year`/`value`, convierte tipos, elimina filas inválidas, deduplica por año y ordena cronológicamente.
2. `pipeline.transformation`: calcula `value_change`, `value_change_pct`, `rolling_mean` y `value_zscore`.
3. `pipeline.anomalies`: marca anomalías por z-score e IQR y las combina en `is_anomaly`.
4. `pipeline.reporting`: genera los reportes Markdown, HTML y CSV.

Estas etapas no llaman a la red, por lo que se pueden probar con el fixture de `data/sample_api_response.json` o con un `DataFrame` construido desde `data`.

### Dataset de Muestra

`data/sample.csv`:
```csv
timestamp,value
2023-01-01,100
2023-01-02,150
2023-01-03,200
2023-01-04,250
2023-01-05,300
```

### Ejecución Manual

1. Clona el repositorio, copia `.env.example` a `.env` y configura la clave.
2. Levanta los servicios con:
   ```bash
   docker-compose up -d
   ```
3. Realiza una petición POST a la API para iniciar el análisis:
   ```bash
   curl -X POST http://localhost:5000/analyze \
        -H "Content-Type: application/json" \
        -d '{"indicator":"NY.GDP.MKTP.CD","country":"USA","question":"¿Cuál es la tendencia general de los datos?"}'
   ```

      Para validar sin credenciales ni servicios externos, ejecuta `pytest`.

### Ejemplo de Output

**Resumen Automático** (devuelto por el LLM):
```
El valor promedio es de 200. La desviación estándar es de 70.71. Se detectaron 2 valores atípicos.
```

**Reporte PDF** generado:
- Gráfico de tendencia (línea).
- Tabla de estadísticas descriptivas.
- Anomalías destacadas con color.

---

## Automatización con n8n

1. Accede a `http://localhost:5005` para configurar un workflow.
2. Crea un **Cron Trigger** (ej. `0 1 * * *` para ejecución diaria a las 1 AM).
3. Añade un nodo **HTTP Request** que llame a la API de la app:
   - URL: `http://app:5000/analyze`
   - Método: `POST`
   - Body: `{"question": "¿Cuál es la tendencia de los datos?"}`
4. Conecta un nodo **Email** (o Slack/Telegram) para enviar el reporte adjunto.

**Ejemplo de configuración del workflow**:
```json
{
  "workflow": {
    "id": "daily-analysis",
    "name": "Daily Data Analysis",
    "triggers": [
      {
        "type": "cron",
        "configuration": {
          "minutes": "0",
          "hours": "1"
        }
      }
    ],
    "nodes": [
      {
        "type": "httpRequest",
        "name": "analyzeData",
        "httpRequest": {
          "url": "http://app:5000/analyze",
          "method": "POST",
          "body": {
            "question": "¿Cuál es la tendencia de los datos?"
          }
        }
      },
      {
        "type": "email",
        "name": "sendReport",
        "email": {
          "to": "user@example.com",
          "subject": "Reporte Diario",
          "body": "Adjunto el reporte de análisis",
          "attachments": [
            {
              "filePath": "/app/reports/daily_report.pdf"
            }
          ]
        }
      }
    ]
  }
}
```

---

## Funcionalidades Adicionales

- **API REST** para recibir datos externos (vía POST con JSON).
- **Webhook** para integración con otras herramientas (ej. Zapier, Make).
- **Monitoring** con Prometheus y Grafana (métricas de tiempo de ejecución, errores, uso de LLM).
- Posibilidad de **agregar nuevos métodos de detección** o **modelos de ML** sin modificar el núcleo.

---

## Contribución

¡Las contribuciones son bienvenidas! Si deseas mejorar el proyecto:

1. Haz un *fork* del repositorio.
2. Crea una rama para tu funcionalidad (`git checkout -b feature/nueva-funcionalidad`).
3. Realiza tus cambios y escribe pruebas si es posible.
4. Envía un *pull request* con una descripción clara.

---

## Licencia

Este proyecto se distribuye bajo la licencia **MIT**. Consulta el archivo `LICENSE` para más detalles.

---

> **Hecho con ❤️** para equipos que desean combinar el poder del análisis de datos tradicional con la inteligencia artificial local.  
> ¿Preguntas o sugerencias? Abre un *issue* en el repositorio o contacta al equipo de desarrollo.
