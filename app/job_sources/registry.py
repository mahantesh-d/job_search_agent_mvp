
import json
from pathlib import Path

from app.models import Job
from app.job_sources.greenhouse import fetch_greenhouse_jobs
from app.job_sources.lever import fetch_lever_jobs


def load_sources(config_path: str = "config/sources.json") -> dict:
    path = Path(config_path)

    if not path.exists():
        raise FileNotFoundError(
            f"Source configuration not found: {config_path}"
        )

    with path.open("r", encoding="utf-8") as file:
        config = json.load(file)

    if not isinstance(config, dict):
        raise ValueError("Source configuration must be a JSON object.")

    for key in ["greenhouse_boards", "lever_sites"]:
        if key not in config:
            raise ValueError(f"Missing configuration key: {key}")

        if not isinstance(config[key], list):
            raise ValueError(f"{key} must be a list.")

    return config


def fetch_configured_jobs(
    config_path: str = "config/sources.json",
) -> list[Job]:

    config = load_sources(config_path)
    discovered_jobs = []

    for board in config["greenhouse_boards"]:
        jobs = fetch_greenhouse_jobs(
            board_token=board["board_token"],
            company_name=board["company_name"],
        )
        discovered_jobs.extend(jobs)

    for site in config["lever_sites"]:
        jobs = fetch_lever_jobs(
            site=site["site"],
            company_name=site["company_name"],
        )
        discovered_jobs.extend(jobs)

    return discovered_jobs
