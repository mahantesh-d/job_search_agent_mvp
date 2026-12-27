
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
    discovered = 0
    saved = 0

    for job in csv_jobs(csv_path):
        discovered += 1
        scored = score_job(job, profile)
        save_job(scored)
        saved += 1

    return {
        "discovered": discovered,
        "processed": saved,
    }


def run_discovery(config_path: str = "config/sources.json"):
    """Fetch, score and categorize jobs from configured sources."""

    profile = load_profile()
    discovered_jobs = fetch_configured_jobs(config_path)

    discovered = len(discovered_jobs)
    saved = 0
    rejected = 0
    needs_verification = 0

    priority = 0
    strong_match = 0
    manual_review = 0

    for job in discovered_jobs:

        scored = score_job(job, profile)

        # Reject jobs below the minimum recommendation score.
        if scored.score < MIN_RECOMMENDATION_SCORE:
            rejected += 1
            continue

        recommendation = get_recommendation(scored.score)

        # Store the recommendation label with the scoring reasons.
        scored.reasons.append(
            f"Recommendation: {recommendation}"
        )

        save_job(scored)
        saved += 1

        if recommendation == "Priority":
            priority += 1

        elif recommendation == "Strong Match":
            strong_match += 1

        elif recommendation == "Manual Review":
            manual_review += 1

        # Country eligibility still needs verification.
        if (
            job.remote
            and job.remote_scope == "unspecified"
        ):
            needs_verification += 1

    return {
        "discovered": discovered,
        "processed": saved,
        "rejected": rejected,
        "priority": priority,
        "strong_match": strong_match,
        "manual_review": manual_review,
        "needs_verification": needs_verification,
        "minimum_score": MIN_RECOMMENDATION_SCORE,
    }
