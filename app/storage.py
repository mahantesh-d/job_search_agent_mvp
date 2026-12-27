
import sqlite3
from pathlib import Path
from datetime import datetime, timezone

from app.models import ScoredJob


DB_PATH = Path(__file__).resolve().parents[1] / "data" / "jobs.db"


def connect():
    DB_PATH.parent.mkdir(exist_ok=True)
    con = sqlite3.connect(DB_PATH)

    con.execute("""
        CREATE TABLE IF NOT EXISTS jobs (
            job_id TEXT PRIMARY KEY,
            title TEXT,
            company TEXT,
            location TEXT,
            remote INTEGER,
            description TEXT,
            salary_lpa REAL,
            apply_url TEXT,
            source TEXT,
            posted_date TEXT,
            score REAL,
            reasons TEXT,
            status TEXT DEFAULT 'new'
        )
    """)

    columns = {
        row[1]
        for row in con.execute("PRAGMA table_info(jobs)").fetchall()
    }

    if "last_seen" not in columns:
        con.execute("ALTER TABLE jobs ADD COLUMN last_seen TEXT")

    if "recommendation" not in columns:
        con.execute(
            "ALTER TABLE jobs ADD COLUMN recommendation TEXT"
        )

    con.commit()
    return con


def save_job(job: ScoredJob, recommendation=None, last_seen=None):
    con = connect()

    last_seen = last_seen or datetime.now(
        timezone.utc
    ).isoformat()

    con.execute("""
        INSERT INTO jobs (
            job_id, title, company, location, remote,
            description, salary_lpa, apply_url, source,
            posted_date, score, reasons, status,
            last_seen, recommendation
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)

        ON CONFLICT(job_id) DO UPDATE SET
            title=excluded.title,
            company=excluded.company,
            location=excluded.location,
            remote=excluded.remote,
            description=excluded.description,
            salary_lpa=excluded.salary_lpa,
            apply_url=excluded.apply_url,
            source=excluded.source,
            posted_date=excluded.posted_date,
            score=excluded.score,
            reasons=excluded.reasons,
            last_seen=excluded.last_seen,
            recommendation=excluded.recommendation
    """, (
        job.job_id,
        job.title,
        job.company,
        job.location,
        int(job.remote),
        job.description,
        job.salary_lpa,
        job.apply_url,
        job.source,
        job.posted_date,
        job.score,
        " | ".join(job.reasons),
        "new",
        last_seen,
        recommendation
    ))

    con.commit()
    con.close()


def list_jobs(min_score=0, latest_only=False):
    con = connect()

    query = """
        SELECT title, company, location, remote,
               salary_lpa, score, reasons, apply_url
        FROM jobs
        WHERE score >= ?
    """

    params = [min_score]

    if latest_only:
        query += """
            AND last_seen = (
                SELECT MAX(last_seen) FROM jobs
            )
        """

    query += " ORDER BY score DESC"

    rows = con.execute(query, params).fetchall()
    con.close()

    return rows
