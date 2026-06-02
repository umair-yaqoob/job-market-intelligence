# Job Market Intelligence Pipeline

Real-time data pipeline that ingests remote tech job postings from multiple sources, transforms them with dbt, and surfaces actionable insights: which skills are in demand, which companies are hiring most, and what the market pays.

## Architecture

```
RemoteOK API (no key required)
We Work Remotely RSS feeds
        │
        ▼
  ingest.py (Python / requests / feedparser)
        │  upsert into
        ▼
  PostgreSQL — raw schema
  (Docker container, port 5433)
        │
        ▼
  dbt models
   ├── staging/   (views — clean & standardise raw postings)
   └── marts/     (tables — skill demand, company hiring, salary insights)
        │
        ▼
  Power BI Dashboard
   ├── Skill Demand Rankings
   ├── Company Hiring Activity
   └── Salary Distribution by Role
```

## Tech Stack

| Layer | Tool |
|---|---|
| Ingestion | Python 3.11, requests, feedparser |
| Storage | PostgreSQL 15 (Docker) |
| Transformation | dbt-core 1.7, dbt-postgres |
| Visualisation | Power BI Desktop |

## Data Sources

| Source | API Type | Key Required |
|---|---|---|
| [RemoteOK](https://remoteok.com/api) | REST JSON | No |
| [We Work Remotely](https://weworkremotely.com) | RSS Feed | No |

Both sources are free and public. Run `ingest.py` on any schedule to keep the data fresh.

## Quick Start

### 1. Prerequisites

- Docker Desktop running
- Python 3.9+
- dbt-postgres (`pip install dbt-postgres`)

### 2. Clone and install

```bash
git clone https://github.com/umair-yaqoob/job-market-intelligence.git
cd job-market-intelligence
pip install -r requirements.txt
```

### 3. Start PostgreSQL

```bash
docker-compose up -d
# Verify it is running:
docker ps
```

Note: this project uses port **5433** to avoid conflicting with Project 1.

### 4. Run ingestion

```bash
python -m ingestion.ingest
```

Expected output:
```
=== Job Market Intelligence — Ingestion ===

Fetching from RemoteOK...
  [remoteok] Fetched 300 jobs.
  -> 300 new rows loaded into raw.raw_jobs

Fetching from We Work Remotely...
  [weworkremotely] Fetched 150 jobs.
  -> 150 new rows loaded into raw.raw_jobs

=== Done. 450 total new rows loaded. ===
```

Re-running skips already-loaded postings (upsert on source + source_id).

### 5. Configure dbt

```bash
# Windows
copy dbt_project\profiles.yml %USERPROFILE%\.dbt\profiles.yml

# Mac/Linux
cp dbt_project/profiles.yml ~/.dbt/profiles.yml
```

### 6. Run dbt

```bash
cd dbt_project
dbt deps
dbt run
dbt test
```

Expected:
```
Running 5 models ... OK
Finished running 5 models in 3.1s
```

### 7. Connect Power BI

Open Power BI Desktop → Get Data → PostgreSQL:
- Server: `localhost:5433`
- Database: `jobmarket_db`
- Load tables: `marts.fct_job_postings`, `marts.dim_skills`, `marts.fct_company_hiring`, `marts.fct_salary_insights`

## dbt Models

```
models/
├── staging/
│   ├── sources.yml
│   └── stg_jobs.sql              — clean & standardise raw postings
└── marts/
    ├── schema.yml
    ├── fct_job_postings.sql      — all postings with role categories
    ├── dim_skills.sql            — skill demand rankings (unnested tags)
    ├── fct_company_hiring.sql    — companies ranked by hiring activity
    └── fct_salary_insights.sql   — salary distribution by role
```

## Key Questions This Answers

| Question | Model |
|---|---|
| Which skills appear in the most job postings? | `dim_skills` |
| Which companies are hiring data engineers right now? | `fct_company_hiring` |
| What does a data engineering role pay? | `fct_salary_insights` |
| How many remote roles are posted per day? | `fct_job_postings` |

## Project Structure

```
job-market-intelligence/
├── docker-compose.yml        # PostgreSQL container (port 5433)
├── requirements.txt
├── .gitignore
├── ingestion/
│   ├── config.py             # DB connection + source URLs
│   ├── ingest.py             # Main runner — fetches all sources and upserts
│   └── sources/
│       ├── remoteok.py       # RemoteOK REST API client
│       └── weworkremotely.py # We Work Remotely RSS client
└── dbt_project/
    ├── dbt_project.yml
    ├── profiles.yml           # Copy to ~/.dbt/profiles.yml
    └── models/
        ├── staging/
        └── marts/
```

---

*Part of a data engineering portfolio. See also:*
- *Project 1: [Ecommerce Analytics Pipeline](../ecommerce-analytics-pipeline)*
- *Project 3: [Cloud Pipeline on GCP/BigQuery](../ecommerce-pipeline-gcp)*
