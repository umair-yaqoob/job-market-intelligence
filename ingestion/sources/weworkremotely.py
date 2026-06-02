"""
weworkremotely.py
-----------------
Fetches job postings from We Work Remotely RSS feeds.
No API key required.
"""

import re
import feedparser
import pandas as pd
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime


WWR_FEEDS = {
    "programming":  "https://weworkremotely.com/categories/remote-programming-jobs.rss",
    "data_science": "https://weworkremotely.com/categories/remote-data-science-jobs.rss",
    "devops":       "https://weworkremotely.com/categories/remote-devops-sysadmin-jobs.rss",
}


def fetch() -> pd.DataFrame:
    """
    Pull all current postings from We Work Remotely RSS feeds.
    Returns a normalised DataFrame with a standard schema.
    """
    all_rows = []

    for category, url in WWR_FEEDS.items():
        feed = feedparser.parse(url)
        for entry in feed.entries:
            title, company = _parse_title(entry.get("title", ""))
            all_rows.append({
                "source":          "weworkremotely",
                "source_id":       entry.get("id", entry.get("link", "")),
                "title":           title,
                "company":         company,
                "location":        "Worldwide",
                "tags":            category.replace("_", " "),
                "salary_min":      None,
                "salary_max":      None,
                "salary_currency": None,
                "url":             entry.get("link", ""),
                "posted_at":       _parse_date(entry.get("published", "")),
                "fetched_at":      datetime.now(timezone.utc),
            })

    df = pd.DataFrame(all_rows).drop_duplicates(subset=["source_id"])
    print(f"  [weworkremotely] Fetched {len(df)} jobs.")
    return df


def _parse_title(raw: str):
    """
    WWR titles come as 'CATEGORY: Job Title at Company Name'.
    Returns (job_title, company_name).
    """
    # Strip the category prefix (everything before the first colon)
    if ":" in raw:
        raw = raw.split(":", 1)[1].strip()

    # Split on ' at ' to separate title and company
    match = re.split(r"\s+at\s+", raw, maxsplit=1, flags=re.IGNORECASE)
    if len(match) == 2:
        return match[0].strip(), match[1].strip()
    return raw.strip(), ""


def _parse_date(date_str: str) -> datetime | None:
    try:
        return parsedate_to_datetime(date_str).astimezone(timezone.utc)
    except Exception:
        return None
