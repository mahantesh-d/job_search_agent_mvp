
import re
import requests

from app.models import Job
from app.job_sources.workplace import classify_workplace


LEVER_API = "https://api.lever.co/v0/postings/{site}"


def clean_text(value: str) -> str:
    if not value:
        return ""

    return re.sub(r"\s+", " ", value).strip()


def fetch_lever_jobs(
    site: str,
    company_name: str,
) -> list[Job]:

    if not site:
        raise ValueError("Lever site identifier cannot be empty.")

    url = LEVER_API.format(site=site)

    response = requests.get(
        url,
        params={"mode": "json"},
        timeout=30,
        headers={"User-Agent": "JobSearchAgent/1.0"},
    )

    response.raise_for_status()

    payload = response.json()
    discovered_jobs = []

    for item in payload:

        title = clean_text(item.get("text", ""))

        if not title:
            continue

        categories = item.get("categories") or {}

        location = clean_text(
            categories.get("location", "")
        )

        description_parts = []

        for field in ["descriptionPlain", "additional"]:
            value = item.get(field, "")
            if value:
                description_parts.append(value)

        description = clean_text(" ".join(description_parts))

        workplace = classify_workplace(
            title,
            location,
            description,
        )

        job_id = item.get("id", "")

        job = Job(
            title=title,
            company=company_name,
            location=location,
            remote=workplace["remote"],
            workplace_type=workplace["workplace_type"],
            remote_scope=workplace["remote_scope"],
            description=description,
            salary_lpa=None,
            apply_url=item.get("hostedUrl", ""),
            source="Lever",
            posted_date="",
            job_id=f"lever_{site}_{job_id}",
        )

        discovered_jobs.append(job)

    return discovered_jobs
