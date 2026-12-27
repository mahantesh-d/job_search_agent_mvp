import json
from pathlib import Path
from app.models import Job, ScoredJob

PROFILE_PATH = Path(__file__).resolve().parents[1] / "config" / "profile.json"

def load_profile():
    return json.loads(PROFILE_PATH.read_text(encoding="utf-8"))

def score_job(job: Job, profile: dict) -> ScoredJob:
    score = 0.0
    reasons = []
    title = job.title.lower()
    desc = (job.description + " " + job.title).lower()

    matched_titles = [t for t in profile["target_titles"] if t.lower() in title]
    if matched_titles:
        score += 25
        reasons.append("Target title match")

    skills = profile["skills"]
    matched_skills = [s for s in skills if s.lower() in desc]
    skill_score = min(40, len(matched_skills) * 3)
    score += skill_score
    if matched_skills:
        reasons.append(f"Skills match: {', '.join(matched_skills[:8])}")

    if profile.get("remote_preference") == "remote":
        if job.remote:
            score += 15
            reasons.append("Remote role")
        else:
            score -= 10
            reasons.append("Not marked remote")

    salary_floor = profile.get("minimum_salary_lpa", 0)
    if job.salary_lpa is not None:
        if job.salary_lpa >= profile.get("target_salary_lpa", salary_floor):
            score += 20
            reasons.append("Target salary reached")
        elif job.salary_lpa >= salary_floor:
            score += 12
            reasons.append("Salary meets minimum")
        else:
            score -= 20
            reasons.append("Salary below minimum")
    else:
        reasons.append("Salary not disclosed")

    exclude = [k.strip().lower() for k in profile.get("exclude_keywords", [])]
    if any(k and k in desc for k in exclude):
        score -= 50
        reasons.append("Excluded keyword found")

    score = max(0, min(100, score))
    return ScoredJob(**job.model_dump(), score=score, reasons=reasons)
