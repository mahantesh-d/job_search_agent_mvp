from pydantic import BaseModel, Field
from typing import Optional

class Job(BaseModel):
    title: str
    company: str
    location: str = ""
    remote: bool = False
    description: str = ""
    salary_lpa: Optional[float] = None
    apply_url: str = ""
    source: str = ""
    posted_date: str = ""
    job_id: str = ""

class ScoredJob(Job):
    score: float = 0
    reasons: list[str] = Field(default_factory=list)
