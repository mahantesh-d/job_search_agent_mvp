
import re


INDIA_TERMS = [
    "india",
    "indian",
    "bangalore",
    "bengaluru",
    "belagavi",
    "belgaum",
    "mumbai",
    "pune",
    "hyderabad",
    "chennai",
    "delhi",
    "gurgaon",
    "gurugram",
    "noida",
]

OTHER_COUNTRY_TERMS = [
    "united states",
    "usa",
    "us only",
    "u.s. only",
    "canada",
    "mexico",
    "united kingdom",
    "uk only",
    "london",
    "singapore",
    "australia",
    "germany",
    "france",
    "philippines",
]

HYBRID_TERMS = [
    "hybrid",
    "partially remote",
    "partly remote",
]

ONSITE_TERMS = [
    "on-site",
    "onsite",
    "in-office",
    "office-based",
]


def contains_term(text: str, terms: list[str]) -> bool:
    return any(
        re.search(
            rf"(?<![a-z]){re.escape(term)}(?![a-z])",
            text
        )
        for term in terms
    )


def classify_workplace(
    title: str,
    location: str,
    description: str,
) -> dict:

    location_text = (location or "").lower()
    description_text = (description or "").lower()
    title_text = (title or "").lower()

    combined = (
        f"{location_text} {description_text} {title_text}"
    )

    # Explicit hybrid or office arrangements take priority.
    if contains_term(location_text, HYBRID_TERMS):
        return {
            "remote": False,
            "workplace_type": "hybrid",
            "remote_scope": "not_remote",
        }

    if contains_term(location_text, ONSITE_TERMS):
        return {
            "remote": False,
            "workplace_type": "onsite",
            "remote_scope": "not_remote",
        }

    # Determine whether remote work is explicitly indicated.
    remote_terms = [
        "remote",
        "work from home",
        "work-from-home",
        "distributed team",
        "fully distributed",
    ]

    is_remote = contains_term(combined, remote_terms)

    if not is_remote:
        return {
            "remote": False,
            "workplace_type": "unknown",
            "remote_scope": "not_remote",
        }

    # Hybrid descriptions should not automatically qualify.
    if contains_term(description_text, HYBRID_TERMS):
        return {
            "remote": False,
            "workplace_type": "hybrid",
            "remote_scope": "not_remote",
        }

    # India-based remote opportunity.
    if contains_term(location_text, INDIA_TERMS):
        return {
            "remote": True,
            "workplace_type": "remote",
            "remote_scope": "india",
        }

    # Explicitly India-wide remote eligibility.
    india_remote_phrases = [
        "remote within india",
        "remote in india",
        "india remote",
        "remote - india",
        "india - remote",
        "work remotely from india",
    ]

    if any(phrase in description_text for phrase in india_remote_phrases):
        return {
            "remote": True,
            "workplace_type": "remote",
            "remote_scope": "india",
        }

    # Known country-specific remote locations.
    if contains_term(location_text, OTHER_COUNTRY_TERMS):
        return {
            "remote": True,
            "workplace_type": "remote",
            "remote_scope": "outside_india",
        }

    return {
        "remote": True,
        "workplace_type": "remote",
        "remote_scope": "unspecified",
    }
