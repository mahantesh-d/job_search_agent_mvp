## n8n orchestration (next step)
Recommended first workflow:
- Schedule Trigger: weekdays 08:00 IST
- Execute Command or HTTP Request: run the Python pipeline / call its API
- IF: pipeline result success?
- On failure: retry once, then notify
- Email/Telegram: send daily ranked digest
- Log run metadata to database

For the first MVP, run the Python CLI manually to validate scoring and data quality before scheduling it.
