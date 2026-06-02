"""
remoteok.py
-----------
Fetches job postings from the RemoteOK public API.
No API key required.

API docs: https://remoteok.com/api
"""

import requests
import pandas as pd
from datetime import datetime, timezone


REMOTEOK_URL = "https://remoteok.com/api"

HEADERS = {
    "User-Agent": "job-market-intelligence/1.0 (portfolio project)"
}


def fetch() -> pd.DataFrame:
    """
    Pull all current postings from RemoteOK.
    Returns a normalised DataFrame with a standard schema.
    """
    response = requests.get(REMOTEOK_URL, headers=HEADERS, timeout=30)
    response.raise_for_status()

    data = response.json()

    # First element is a legal notice dict, not a job — skip it
    jobs = [item for item in data if item.get("id")]

    if not jobs:
        print("  [remoteok] No jobs returned.")
        return pd.DataFrame()

    rows = []
    for job in jobs:
        salary_min = _safe_int(job.get("salary_min"))
        salary_max = _safe_int(job.get("salary_max"))

        rows.append({
            "source":          "remoteok",
            "source_id":       str(job.get("id", "")),
            "title":           _clean(job.get("position") or job.get("title", "")),
            "company":         _clean(job.get("company", "")),
            "location":        _clean(job.get("location", "Worldwide")),
            "tags":            ", ".join(job.get("tags") or []),
            "salary_min":      salary_min,
            "salary_max":      salary_max,
            "salary_currency": "USD" if (salary_min or salary_max) else None,
            "url":             job.get("url", ""),
            "posted_at":       _parse_epoch(job.get("epoch")),
            "fetched_at":      datetime.now(timezone.utc),
        })

    df = pd.DataFrame(rows)
    print(f"  [remoteok] Fetched {len(df)} jobs.")
    return df


def _clean(value: str) -> str:
    return str(value).strip() if value else ""


def _safe_int(value) -> int | None:
    try:
        v = int(value)
        return v if v > 0 else None
    except (TypeError, ValueError):
        return None


def _parse_epoch(epoch) -> datetime | None:
    try:
        return datetime.fromtimestamp(int(epoch), tz=timezone.utc)
    except (TypeError, ValueError):
        return None
