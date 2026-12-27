import csv, hashlib
from pathlib import Path
from app.models import Job

def csv_jobs(path: str):
    rows = csv.DictReader(Path(path).open(newline='', encoding='utf-8-sig'))
    for row in rows:
        raw = (row.get('apply_url') or '') + '|' + (row.get('company') or '') + '|' + (row.get('title') or '')
        job_id = hashlib.sha256(raw.lower().encode()).hexdigest()[:24]
        yield Job(
            title=row.get('title', ''),
            company=row.get('company', ''),
            location=row.get('location', ''),
            remote=(row.get('remote', '').strip().lower() in ('yes','true','1','remote')),
            description=row.get('description', ''),
            salary_lpa=float(row['salary_lpa']) if row.get('salary_lpa') else None,
            apply_url=row.get('apply_url', ''),
            source=row.get('source', 'CSV'),
            posted_date=row.get('posted_date', ''),
            job_id=job_id
        )
