# Enterprise Batch Data Platform (Level 1)

A modular ETL pipeline that ingests data from a REST API, validates it against 
business rules, and loads it into a PostgreSQL database. Built as the foundation 
for a larger enterprise-style batch data platform.

## Architecture

REST API → Raw JSON (landing layer) → Validation (pandas) → PostgreSQL

1. **Extract** (`ingest.py`) — calls a REST API and persists the raw, untouched 
   response to disk before any processing. This preserves an audit trail — if 
   downstream logic has a bug, the pipeline can be replayed from raw data without 
   re-calling the API.
2. **Transform / Validate** (`validate.py`) — loads the raw JSON into a pandas 
   DataFrame and applies data quality rules:
   - Confirms required columns (`id`, `name`, `email`) exist at all — protects 
     against schema drift if the API changes its response shape
   - Drops rows with nulls in any required column
   - Drops duplicate rows based on `id`
3. **Load** (`load.py`) — connects to PostgreSQL via `psycopg2`, creates the 
   target table if it doesn't exist, and inserts validated rows using 
   `ON CONFLICT (id) DO NOTHING` for idempotent re-runs (safe to run multiple 
   times without duplicating data).

## Tech stack
Python, pandas, psycopg2, PostgreSQL, Docker, python-dotenv

## Setup
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
docker run --name de-postgres -e POSTGRES_PASSWORD=yourpassword -e POSTGRES_DB=enterprise_batch -p 5432:5432 -d postgres
cp .env.example .env   # then fill in your own values
```

## Run
```bash
python -m src.load
```
This runs the full pipeline: fetch → validate → load.

## Design decisions worth noting
- **Three layers of duplicate protection**: pandas `drop_duplicates`, Postgres 
  `PRIMARY KEY` constraint, and `ON CONFLICT DO NOTHING` on insert — mirrors how 
  production pipelines guard against reprocessing the same data.
- **Config isolated from code**: all credentials load from `.env` via 
  `python-dotenv`, never hardcoded.
- **Logging over print statements**: every stage logs timestamped, leveled 
  output, so pipeline runs are auditable after the fact — critical for anything 
  that runs unattended on a schedule.

## Challenges overcome
Diagnosed a port conflict between two native Windows PostgreSQL services 
(versions 17 and 18) and Docker's Postgres container, all competing for port 
5432. Used `netstat -ano` to identify competing PIDs, `tasklist` to resolve 
them to process names, and stopped the native services to let Docker bind 
cleanly — a good example of systematic network-layer debugging rather than 
guessing.

## Roadmap
- **Level 2**: multi-source ingestion, incremental loading, Airflow orchestration
- **Level 3**: Raw/Processed/Curated layers, Snowflake, Docker packaging, 
  audit logging — plus an ELT rebuild of this same pipeline (load raw to the 
  warehouse first, transform in-SQL)
