# AI Job Search Agent MVP

A local-first job-search orchestration starter. It ingests job listings from a CSV, normalizes and deduplicates them, scores them against your profile, stores results in SQLite, and produces a ranked report.

## MVP scope
- Reliable workflow orchestration (discover -> normalize -> deduplicate -> score -> save -> report)
- Transparent rule-based scoring first; AI enrichment can be added behind a provider interface
- No auto-submit in this starter: applications are prepared for your review
- CSV source is intentional for the first run; next iteration can add approved job APIs, RSS feeds, and company career pages

## Requirements
- Python 3.11+
- Windows / macOS / Linux

## Run
```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
python -m app.cli ingest data/sample_jobs.csv
python -m app.cli run
python -m app.cli report
```

## Profile
Edit `config/profile.json`:
- target titles, skills, remote preference, salary floor, location, seniority
- Keep salary values in INR LPA if you are targeting India roles

## Workflow
`app/orchestrator.py` calls:
1. CSV discovery
2. Normalization and dedupe
3. Job-fit scoring
4. SQLite persistence
5. Report generation

## Next milestones
1. Add sources (Greenhouse/Lever career pages, company career feeds, approved APIs)
2. Add LLM-based job description extraction and tailored resume/cover-letter generation
3. Add a review dashboard and daily email/Telegram digest
4. Add browser-assisted application form filling with a human approval checkpoint
5. Add n8n schedule/retry/notification orchestration

Do not automate bulk submissions or bypass job-site access controls. Keep applications accurate and reviewable.
