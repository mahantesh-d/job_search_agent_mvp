from app.sources import csv_jobs
from app.scoring import load_profile, score_job
from app.storage import save_job

def run_pipeline(csv_path: str):
    profile = load_profile()
    discovered = 0
    saved = 0
    for job in csv_jobs(csv_path):
        discovered += 1
        scored = score_job(job, profile)
        save_job(scored)
        saved += 1
    return {"discovered": discovered, "processed": saved}
