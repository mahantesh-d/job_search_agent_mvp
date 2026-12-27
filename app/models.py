
from typing import Optional

from pydantic import BaseModel, Field


class Job(BaseModel):
    title: str
    company: str
    location: str = ""

    # Work arrangement
    remote: bool = False
    workplace_type: str = "unknown"
    remote_scope: str = "unspecified"

    description: str = ""
    salary_lpa: Optional[float] = None
    apply_url: str = ""
    source: str = ""
    posted_date: str = ""
    job_id: str = ""


class ScoredJob(Job):
    score: float = 0
    reasons: list[str] = Field(default_factory=list)
