import sqlite3
from pathlib import Path
from app.models import ScoredJob

DB_PATH = Path(__file__).resolve().parents[1] / "data" / "jobs.db"

def connect():
    DB_PATH.parent.mkdir(exist_ok=True)
    con = sqlite3.connect(DB_PATH)
    con.execute('''CREATE TABLE IF NOT EXISTS jobs (
        job_id TEXT PRIMARY KEY, title TEXT, company TEXT, location TEXT, remote INTEGER,
        description TEXT, salary_lpa REAL, apply_url TEXT, source TEXT, posted_date TEXT,
        score REAL, reasons TEXT, status TEXT DEFAULT 'new'
    )''')
    return con

def save_job(job: ScoredJob):
    con = connect()
    
    con.execute('''INSERT INTO jobs VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)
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
        reasons=excluded.reasons
    ''', (
        job.job_id, job.title, job.company, job.location,
        int(job.remote), job.description, job.salary_lpa,
        job.apply_url, job.source, job.posted_date,
        job.score, " | ".join(job.reasons), "new"
    ))

    con.commit()
    con.close()

def list_jobs(min_score=0):
    con = connect()
    rows = con.execute('''SELECT title, company, location, remote, salary_lpa, score, reasons, apply_url
                         FROM jobs WHERE score >= ? ORDER BY score DESC''', (min_score,)).fetchall()
    con.close()
    return rows
