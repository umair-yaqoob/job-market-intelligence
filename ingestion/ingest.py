"""
ingest.py
---------
Main ingestion script.

Pulls job postings from all configured sources and loads them into
PostgreSQL, skipping records that are already present (upsert by source_id).

Usage:
    cd ingestion
    python ingest.py
"""

import sys
import pandas as pd
from sqlalchemy import create_engine, text

# Allow running from the project root or from ingestion/
sys.path.insert(0, ".")
sys.path.insert(0, "..")

from ingestion.config import DB_URL, RAW_SCHEMA
from ingestion.sources import remoteok, weworkremotely

RAW_TABLE = "raw_jobs"


def create_schemas(engine) -> None:
    with engine.begin() as conn:
        conn.execute(text(f"CREATE SCHEMA IF NOT EXISTS {RAW_SCHEMA}"))
        conn.execute(text(f"CREATE SCHEMA IF NOT EXISTS marts"))


def create_raw_table(engine) -> None:
    ddl = f"""
    CREATE TABLE IF NOT EXISTS {RAW_SCHEMA}.{RAW_TABLE} (
        id               SERIAL PRIMARY KEY,
        source           VARCHAR(50)  NOT NULL,
        source_id        TEXT         NOT NULL,
        title            TEXT,
        company          TEXT,
        location         TEXT,
        tags             TEXT,
        salary_min       INTEGER,
        salary_max       INTEGER,
        salary_currency  VARCHAR(10),
        url              TEXT,
        posted_at        TIMESTAMPTZ,
        fetched_at       TIMESTAMPTZ  NOT NULL,
        UNIQUE (source, source_id)
    );
    """
    with engine.begin() as conn:
        conn.execute(text(ddl))


def upsert(engine, df: pd.DataFrame) -> int:
    """
    Insert rows that do not already exist (identified by source + source_id).
    Returns the number of new rows inserted.
    """
    if df.empty:
        return 0

    temp_table = "_staging_jobs"
    df.to_sql(temp_table, engine, schema=RAW_SCHEMA, if_exists="replace", index=False)

    insert_sql = f"""
    INSERT INTO {RAW_SCHEMA}.{RAW_TABLE}
        (source, source_id, title, company, location, tags,
         salary_min, salary_max, salary_currency, url, posted_at, fetched_at)
    SELECT
        source, source_id, title, company, location, tags,
        salary_min, salary_max, salary_currency, url, posted_at, fetched_at
    FROM {RAW_SCHEMA}.{temp_table}
    ON CONFLICT (source, source_id) DO NOTHING;
    """

    with engine.begin() as conn:
        result = conn.execute(text(insert_sql))
        conn.execute(text(f"DROP TABLE IF EXISTS {RAW_SCHEMA}.{temp_table}"))
        return result.rowcount


def main() -> None:
    print("=== Job Market Intelligence — Ingestion ===\n")

    engine = create_engine(DB_URL)
    create_schemas(engine)
    create_raw_table(engine)

    sources = [
        ("RemoteOK",         remoteok.fetch),
        ("We Work Remotely", weworkremotely.fetch),
    ]

    total_new = 0

    for name, fetch_fn in sources:
        print(f"Fetching from {name}...")
        try:
            df = fetch_fn()
            new_rows = upsert(engine, df)
            print(f"  -> {new_rows} new rows loaded into {RAW_SCHEMA}.{RAW_TABLE}\n")
            total_new += new_rows
        except Exception as exc:
            print(f"  [ERROR] {name} failed: {exc}\n")

    print(f"=== Done. {total_new} total new rows loaded. ===")


if __name__ == "__main__":
    main()
