# 🌫️ Cambodia Air Quality Data Pipeline

A near-real-time air quality monitoring pipeline for five Cambodian cities — built with **Python, PySpark, PostgreSQL, and Power BI**.

Originally built on SQL Server, this project was rebuilt end-to-end on **PostgreSQL** to gain hands-on, deeper understanding of open-source database tooling, JDBC connectivity, and Spark pipeline engineering.

---

## 📌 Project Goal

Turn raw, forecast-based pollution data into a clear, always-current view of air quality across **Phnom Penh, Siem Reap, Battambang, Kampot, and Sihanoukville** — so anyone viewing the dashboard can quickly answer: *is the air dangerous right now, and where?*

---

## 🏗️ Architecture

```
Open-Meteo API → Python Ingestion → PySpark Processing → PostgreSQL → SQL Aggregation → Power BI
```

| Stage | Tool | Purpose |
|---|---|---|
| 1. Extract | Python (`requests`) | Pull hourly pollutant forecasts for 5 cities |
| 2. Transform | PySpark | Clean data, extract date/hour/month, compute AQI category |
| 3. Load | PySpark → JDBC | Write cleaned records into PostgreSQL |
| 4. Aggregate | PostgreSQL (SQL) | Compute city-level averages & dangerous-AQI counts |
| 5. Visualize | Power BI | Interactive dashboard |

---

## 📊 Data Source

Data comes from the [Open-Meteo Air Quality API](https://open-meteo.com/en/docs/air-quality-api), which provides **CAMS (Copernicus Atmosphere Monitoring Service) forecast model data** — not live sensor readings. Each pull returns a rolling **120-hour window (5 days × 24 hours)** of hourly pollutant forecasts per city, refreshed twice daily by the underlying model.

**Pollutants tracked:** PM10, PM2.5, Carbon Monoxide, Nitrogen Monoxide, Sulphur Dioxide, Ozone

Each hourly record is classified into an **AQI category** (Good, Moderate, Unhealthy for Sensitive Groups, Unhealthy, Very Unhealthy, Hazardous) using standard PM2.5 breakpoints.

---

## 🗄️ Database Schema (PostgreSQL)

**`raw_air_quality`** — fact table, one row per city per hour
```sql
CREATE TABLE raw_air_quality (
    id SERIAL PRIMARY KEY,
    city VARCHAR(50) NOT NULL,
    timestamp TIMESTAMP NOT NULL,
    pm10 NUMERIC,
    pm2_5 NUMERIC,
    carbon_monoxide NUMERIC,
    nitrogen_monoxide NUMERIC,
    sulphur_dioxide NUMERIC,
    ozone NUMERIC,
    aqi_category VARCHAR(30),
    date DATE,
    hour INT,
    month INT,
    UNIQUE (city, timestamp)
);
```

**`city_summary`** — average pollutant levels per city
**`dangerous_aqi_count`** — count of unhealthy-or-worse hours per city

Both aggregate tables are refreshed using PostgreSQL's `INSERT ... ON CONFLICT DO UPDATE` upsert pattern, and `dangerous_aqi_count` uses `COUNT(*) FILTER (WHERE ...)` for clean conditional aggregation.

---

## 📈 Power BI Dashboard

![alt text](<Screenshot 2026-07-10 193912.png>)

The dashboard includes:

- **KPI cards** — Total Records (600), Avg PM2.5 (4.72), Avg PM10 (6.65), Avg CO (130.84)
- **City slicer** — filter the entire dashboard by one or more of the 5 cities
- **Pollutants by City** (clustered bar) — compares multiple pollutant averages side by side per city
- **Avg PM2.5 by City** (horizontal bar) — ranks cities by average PM2.5, Phnom Penh highest
- **Sum of PM2.5 by Day and City** (line chart) — tracks pollutant trend across the 5-day forecast window per city
- **Air Quality by City** (donut chart) — proportion of hours in each AQI category; **94.5% Good**, **3.33% Hazardous**, remainder Moderate

---

## ⚙️ Tech Stack

`Python` · `Open-Meteo API` · `PySpark` · `Apache Spark` · `PostgreSQL` · `pgAdmin` · `JDBC` · `Power BI` · `VS Code` · `Git Bash`

---

## 🚧 Technical Challenges Solved

Rebuilding this on Windows + PostgreSQL surfaced real engineering problems, each debugged rather than avoided:

- **Windows App Execution Alias conflict** — Windows redirected PySpark's background Python worker calls to a Microsoft Store stub, breaking worker connections. Fixed by disabling the alias in Windows Settings and explicitly pinning `PYSPARK_PYTHON` / `PYSPARK_DRIVER_PYTHON` to `sys.executable`.
- **Hadoop/winutils dependency** — Attaching the PostgreSQL JDBC driver via `spark.jars` triggered Spark's internal file-fetch-and-chmod logic, requiring `winutils.exe` (a Hadoop Windows shim) that wasn't installed. Solved by attaching the driver via `spark.driver.extraClassPath` / `spark.executor.extraClassPath` instead — bypassing Spark's file-distribution mechanism entirely, with no extra Hadoop install needed.
- **JDBC authentication failure** — Diagnosed a `password authentication failed` error to a mix-up between the pgAdmin master password and the actual PostgreSQL superuser password.

---

## 📁 Project Structure

```
cambodia-air-quality/
├── data/
│   └── raw_air_quality.json       # Raw ingested data from Open-Meteo
├── drivers/
│   └── postgresql-42.7.13.jar     # JDBC driver for Spark → PostgreSQL
├── ingest.py                       # Stage 1: API ingestion
├── process.py                      # Stage 2: PySpark cleaning & AQI categorization
├── load_to_postgres.py             # Stage 3: Write to PostgreSQL via JDBC
└── README.md
```

---

## 🚀 How to Run

```bash
# 1. Set up environment
python -m venv venv_air
source venv_air/Scripts/activate
pip install requests pyspark

# 2. Ingest data from Open-Meteo
python ingest.py

# 3. Process & clean with PySpark
python process.py

# 4. Load into PostgreSQL
python load_to_postgres.py
```

Then run the SQL aggregation queries in pgAdmin (see `raw_air_quality` → `city_summary` / `dangerous_aqi_count`), and connect Power BI via ODBC to visualize.

---

## ✅ Outcome

600 hourly records ingested, cleaned, categorized, stored, aggregated, and visualized end-to-end — with record counts independently verified at every stage. This project demonstrates not just following a pipeline blueprint, but migrating core infrastructure (SQL Server → PostgreSQL) and debugging real platform-specific issues along the way.
