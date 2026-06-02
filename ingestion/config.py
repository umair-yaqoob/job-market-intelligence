"""
config.py
---------
Database connection settings and source configuration.
"""

DB_CONFIG = {
    "host":     "localhost",
    "port":     5433,
    "database": "jobmarket_db",
    "user":     "analyst",
    "password": "analyst123",
}

DB_URL = (
    "postgresql+psycopg2://"
    f"{DB_CONFIG['user']}:{DB_CONFIG['password']}"
    f"@{DB_CONFIG['host']}:{DB_CONFIG['port']}"
    f"/{DB_CONFIG['database']}"
)

# RemoteOK public API — no key required
REMOTEOK_API_URL = "https://remoteok.com/api"

# We Work Remotely RSS feeds
WWR_FEEDS = {
    "programming":    "https://weworkremotely.com/categories/remote-programming-jobs.rss",
    "data_science":   "https://weworkremotely.com/categories/remote-data-science-jobs.rss",
    "devops":         "https://weworkremotely.com/categories/remote-devops-sysadmin-jobs.rss",
}

RAW_SCHEMA   = "raw"
MART_SCHEMA  = "marts"
