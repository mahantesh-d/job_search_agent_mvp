
import re
import html
from html.parser import HTMLParser
from typing import Any

import requests

from app.models import Job
from app.job_sources.workplace import classify_workplace


GREENHOUSE_API = (
    "https://boards-api.greenhouse.io/v1/boards/{board_token}/jobs"
)


class HTMLTextExtractor(HTMLParser):
    """Extract readable text from HTML descriptions."""

    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_data(self, data):
        cleaned = data.strip()
        if cleaned:
            self.parts.append(cleaned)


def clean_description(content: str) -> str:
    if not content:
        return ""

    parser = HTMLTextExtractor()
    parser.feed(content)

    text = " ".join(parser.parts)

    return re.sub(
        r"\s+",
        " ",
        html.unescape(text)
    ).strip()


def fetch_greenhouse_jobs(
    board_token: str,
    company_name: str,
) -> list[Job]:

    if not board_token:
        raise ValueError("Greenhouse board token cannot be empty.")

    url = GREENHOUSE_API.format(board_token=board_token)

    response = requests.get(
        url,
        params={"content": "true"},
        timeout=30,
        headers={"User-Agent": "JobSearchAgent/1.0"},
    )

    response.raise_for_status()

    payload: dict[str, Any] = response.json()
    discovered_jobs = []

    for item in payload.get("jobs", []):

        title = (item.get("title") or "").strip()

        if not title:
            continue

        location_data = item.get("location") or {}
        location = location_data.get("name", "")

        description = clean_description(
            item.get("content", "")
        )

        workplace = classify_workplace(
            title,
            location,
            description,
        )

        job = Job(
            title=title,
            company=company_name,
            location=location,
            remote=workplace["remote"],
            workplace_type=workplace["workplace_type"],
            remote_scope=workplace["remote_scope"],
            description=description,
            salary_lpa=None,
            apply_url=item.get("absolute_url", ""),
            source="Greenhouse",
            posted_date=item.get("updated_at", ""),
            job_id=f"greenhouse_{board_token}_{item.get('id', '')}",
        )

        discovered_jobs.append(job)

    return discovered_jobs
