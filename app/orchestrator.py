
from datetime import datetime, timezone

from app.sources import csv_jobs
from app.scoring import load_profile, score_job
from app.storage import save_job
from app.job_sources.registry import fetch_configured_jobs


MIN_RECOMMENDATION_SCORE = 45

PRIORITY_SCORE = 75
STRONG_MATCH_SCORE = 60
MANUAL_REVIEW_SCORE = 45


def get_recommendation(score: float) -> str:
    """Classify a job based on its balanced match score."""
    if score >= PRIORITY_SCORE:
        return "Priority"
    if score >= STRONG_MATCH_SCORE:
        return "Strong Match"
    if score >= MANUAL_REVIEW_SCORE:
        return "Manual Review"
    return "Not Recommended"


def run_pipeline(csv_path: str):
    """Run the existing CSV-based pipeline."""
    profile = load_profile()
    run_timestamp = datetime.now(timezone.utc).isoformat()

    discovered = 0
    saved = 0

    for job in csv_jobs(csv_path):
        discovered += 1
        scored = score_job(job, profile)

        recommendation = get_recommendation(scored.score)

        save_job(
            scored,
            recommendation=recommendation,
            last_seen=run_timestamp
        )

        saved += 1

    return {
        "discovered": discovered,
        "processed": saved
    }


def run_discovery(config_path: str = "config/sources.json"):
    """Fetch, score and categorize all jobs from configured sources."""
    profile = load_profile()
    discovered_jobs = fetch_configured_jobs(config_path)

    run_timestamp = datetime.now(timezone.utc).isoformat()

    discovered = len(discovered_jobs)
    processed = 0
    rejected = 0
    priority = 0
    strong_match = 0
    manual_review = 0
    needs_verification = 0

    for job in discovered_jobs:
        scored = score_job(job, profile)
        recommendation = get_recommendation(scored.score)

        if recommendation == "Not Recommended":
            rejected += 1
        else:
            scored.reasons.append(
                f"Recommendation: {recommendation}"
            )
            processed += 1

        # Save every discovered job, including rejected jobs.
        # This updates stale scores from previous discovery runs.
        save_job(
            scored,
            recommendation=recommendation,
            last_seen=run_timestamp
        )

        if recommendation == "Priority":
            priority += 1
        elif recommendation == "Strong Match":
            strong_match += 1
        elif recommendation == "Manual Review":
            manual_review += 1

        if job.remote and job.remote_scope == "unspecified":
            needs_verification += 1

    return {
        "discovered": discovered,
        "processed": processed,
        "rejected": rejected,
        "saved": discovered,
        "priority": priority,
        "strong_match": strong_match,
        "manual_review": manual_review,
        "needs_verification": needs_verification,
        "minimum_score": MIN_RECOMMENDATION_SCORE,
        "run_timestamp": run_timestamp,
    }
