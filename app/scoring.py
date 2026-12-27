
import json
import re
from pathlib import Path

from app.models import Job, ScoredJob


PROFILE_PATH = (
    Path(__file__).resolve().parents[1]
    / "config"
    / "profile.json"
)


def load_profile():
    with open(PROFILE_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


def normalize(text):
    return re.sub(
        r"[^a-z0-9+#]+",
        " ",
        str(text or "").lower()
    ).strip()


def contains_term(text, term):
    normalized_text = f" {normalize(text)} "
    normalized_term = f" {normalize(term)} "
    return normalized_term in normalized_text


def contains_any(text, terms):
    return any(contains_term(text, term) for term in terms)


EXCLUDED_TITLE_PATTERNS = [
    r"\bsales\b",
    r"\baccount executive\b",
    r"\bbusiness development\b",
    r"\brecruiter\b",
    r"\brecruitment\b",
    r"\bhuman resources\b",
    r"\bhr manager\b",
    r"\bfinance\b",
    r"\baccountant\b",
    r"\bmarketing\b",
    r"\bproduct manager\b",
    r"\bproduct owner\b",
    r"\bproduct marketing\b",
    r"\bcustomer support\b",
    r"\bcustomer success\b",
    r"\bdata analyst\b",
    r"\bdesigner\b",
    r"\bgraphic design\b",
]

ROLE_INDICATORS = [
    "architect",
    "platform engineering",
    "platform engineer",
    "cloud",
    "devops",
    "sre",
    "site reliability",
    "infrastructure",
    "reliability engineering",
    "kubernetes",
    "engineering manager",
    "technical lead",
]

SENIORITY_INDICATORS = [
    "senior",
    "lead",
    "principal",
    "staff",
    "chief",
    "director",
    "head",
    "architect",
]

# Each group represents one skill concept.
# Synonyms within a group do not generate duplicate points.
SKILL_SYNONYMS = {
    "Azure": [
        "azure",
        "microsoft azure",
    ],
    "AWS": [
        "aws",
        "amazon web services",
    ],
    "Kubernetes": [
        "kubernetes",
        "k8s",
        "aks",
        "azure kubernetes service",
        "eks",
        "amazon eks",
        "elastic kubernetes service",
    ],
    "Terraform": [
        "terraform",
        "terraform modules",
    ],
    "Ansible": [
        "ansible",
    ],
    "CI/CD": [
        "ci cd",
        "continuous integration",
        "continuous delivery",
        "continuous deployment",
    ],
    "GitHub Actions": [
        "github actions",
    ],
    "Azure DevOps": [
        "azure devops",
        "ado",
    ],
    "Jenkins": [
        "jenkins",
    ],
    "Docker": [
        "docker",
        "containerization",
        "containers",
    ],
    "Helm": [
        "helm",
        "helm charts",
    ],
    "Python": [
        "python",
        "python3",
    ],
    "Linux": [
        "linux",
    ],
    "Elasticsearch": [
        "elasticsearch",
        "elastic stack",
        "elastic search",
    ],
    "Kibana": [
        "kibana",
    ],
    "Databricks": [
        "databricks",
        "azure databricks",
    ],
    "Hadoop": [
        "hadoop",
    ],
    "Spark": [
        "spark",
        "apache spark",
        "pyspark",
    ],
    "Prometheus": [
        "prometheus",
    ],
    "Grafana": [
        "grafana",
    ],
    "Azure Functions": [
        "azure functions",
        "azure function app",
        "function apps",
    ],
    "Azure AD": [
        "azure ad",
        "entra id",
        "microsoft entra",
        "active directory",
    ],
    "OIDC": [
        "oidc",
        "openid connect",
    ],
    "RBAC": [
        "rbac",
        "role based access control",
    ],
    "Infrastructure as Code": [
        "infrastructure as code",
        "iac",
    ],
    "SRE": [
        "sre",
        "site reliability engineering",
    ],
    "Platform Engineering": [
        "platform engineering",
        "developer platform",
        "developer experience",
        "internal developer platform",
    ],
    "Cloud Migration": [
        "cloud migration",
        "cloud modernization",
        "cloud transformation",
    ],
    "Technical Leadership": [
        "technical leadership",
        "technical direction",
        "engineering leadership",
    ],
    "Agile": [
        "agile",
        "agile methodology",
    ],
    "Scrum": [
        "scrum",
    ],
}


LEADERSHIP_SIGNALS = [
    "architecture",
    "technical strategy",
    "technical roadmap",
    "platform design",
    "cloud migration",
    "team leadership",
    "stakeholder management",
    "engineering leadership",
    "technical direction",
    "ownership",
    "reliability",
    "enterprise architecture",
    "mentoring",
    "cross functional leadership",
    "system design",
]


def reject_job(job, reason):
    return ScoredJob(
        **job.model_dump(),
        score=0,
        reasons=[reason]
    )


def score_role(title, description, profile):
    """Maximum 25 points."""
    target_titles = [
        normalize(item)
        for item in profile.get("target_titles", [])
    ]

    matched_titles = [
        item for item in target_titles
        if item and item in title
    ]

    if matched_titles:
        points = 20
        reason = "Target role match: " + ", ".join(matched_titles)
    else:
        points = 15
        reason = "Relevant cloud/platform/architecture role"

    if contains_any(title, SENIORITY_INDICATORS):
        points += 5
        reason += "; seniority confirmed"

    elif contains_any(
        description,
        ["senior level", "principal level", "technical leadership"]
    ):
        points += 2.5
        reason += "; seniority indicated in description"

    return min(25, points), reason


def score_skills(combined, profile):
    """Maximum 25 points."""
    matched_groups = []

    for group, synonyms in SKILL_SYNONYMS.items():
        if contains_any(combined, synonyms):
            matched_groups.append(group)

    # Also support profile skills not covered by the synonym dictionary.
    known_terms = {
        normalize(term)
        for synonyms in SKILL_SYNONYMS.values()
        for term in synonyms
    }

    for skill in profile.get("skills", []):
        normalized_skill = normalize(skill)

        if normalized_skill in known_terms:
            continue

        if normalized_skill and contains_term(combined, normalized_skill):
            matched_groups.append(skill)

    matched_groups = list(dict.fromkeys(matched_groups))
    points = min(25, len(matched_groups) * 2.5)

    return points, matched_groups


def score_leadership(combined):
    """Maximum 20 points."""
    matched_signals = [
        signal
        for signal in LEADERSHIP_SIGNALS
        if contains_term(combined, signal)
    ]

    points = min(20, len(matched_signals) * 4)

    return points, matched_signals


def score_remote(job, profile):
    """Maximum 15 points."""
    if profile.get("remote_preference") != "remote":
        return 15, "Remote preference not mandatory", None

    if job.workplace_type in ["hybrid", "onsite"]:
        return 0, "", "Rejected: hybrid/onsite; remote preference required"

    if job.remote_scope == "outside_india":
        return 0, "", "Rejected: remote eligibility outside India"

    if job.remote_scope == "not_remote":
        return 0, "", "Rejected: not a remote opportunity"

    if job.remote and job.remote_scope == "india":
        return 15, "Remote eligibility: India confirmed", None

    if job.remote and job.remote_scope == "unspecified":
        return 5, "Remote role; country eligibility unverified", None

    return 0, "Remote eligibility not confirmed", None


def score_salary(job, profile):
    """Maximum 10 points."""
    minimum = profile.get("minimum_salary_lpa", 55)
    target = profile.get("target_salary_lpa", 60)
    stretch = profile.get("stretch_salary_lpa", 70)

    if job.salary_lpa is None:
        return 4, "Salary undisclosed; requires verification", None

    if job.salary_lpa < minimum:
        return (
            0,
            "",
            f"Rejected: salary below minimum of {minimum} LPA"
        )

    if job.salary_lpa >= stretch:
        return 10, "Salary meets stretch target", None

    if job.salary_lpa >= target:
        return 8, "Salary meets target", None

    return 5, "Salary meets minimum threshold", None


def score_experience(combined, profile):
    """Maximum 5 points."""
    experience_value = str(profile.get("experience_years", "14+"))
    match = re.search(r"\d+", experience_value)

    if not match:
        return 2.5, "Experience requirement not verified"

    candidate_years = int(match.group())

    # Look for experience requirements such as:
    # 10+ years, 12 years of experience, 10-15 years.
    patterns = [
        r"(\d+)\s*\+\s*years",
        r"(\d+)\s*-\s*(\d+)\s*years",
        r"(\d+)\s*years\s+of\s+experience",
        r"minimum\s+of\s+(\d+)\s+years",
    ]

    requirements = []

    for pattern in patterns:
        for result in re.finditer(pattern, combined):
            requirements.append(int(result.group(1)))

    if not requirements:
        return 2.5, "Experience requirement not explicitly stated"

    minimum_required = min(requirements)

    if minimum_required <= candidate_years:
        return 5, (
            f"Experience alignment: {candidate_years}+ years "
            f"against {minimum_required}+ years requested"
        )

    return 2, (
        f"Experience alignment requires verification: "
        f"{minimum_required}+ years requested"
    )


def score_job(job: Job, profile: dict) -> ScoredJob:
    title = normalize(job.title)
    description = normalize(job.description)
    combined = f"{title} {description}"

    # 1. Reject excluded seniority and unrelated job families.
    excluded_keywords = profile.get(
        "exclude_keywords",
        ["intern", "junior", "fresher", "trainee"]
    )

    if contains_any(title, excluded_keywords):
        return reject_job(
            job,
            "Rejected: excluded seniority level"
        )

    if any(
        re.search(pattern, title)
        for pattern in EXCLUDED_TITLE_PATTERNS
    ):
        return reject_job(
            job,
            "Rejected: unrelated job family"
        )

    # 2. Require relevant technical role evidence.
    role_match = contains_any(title, ROLE_INDICATORS)

    if not role_match:
        technical_context = contains_any(
            combined,
            [
                "cloud architecture",
                "platform engineering",
                "infrastructure engineering",
                "devops",
                "site reliability",
                "kubernetes",
                "cloud infrastructure",
                "cloud platform",
            ]
        )

        role_match = technical_context

    if not role_match:
        return reject_job(
            job,
            "Rejected: no relevant cloud/platform/DevOps role evidence"
        )

    score = 0.0
    reasons = []

    # 3. Role and seniority: maximum 25.
    points, reason = score_role(title, description, profile)
    score += points
    reasons.append(f"Role match: {points}/25 - {reason}")

    # 4. Technical skills: maximum 25.
    points, matched_skills = score_skills(combined, profile)
    score += points

    reasons.append(
        f"Technical skills: {points}/25 "
        f"({len(matched_skills)} matched)"
    )

    if matched_skills:
        reasons.append(
            "Matched skills: " + ", ".join(matched_skills[:12])
        )

    # 5. Architecture and leadership: maximum 20.
    points, matched_signals = score_leadership(combined)
    score += points

    reasons.append(
        f"Architecture/leadership: {points}/20"
    )

    if matched_signals:
        reasons.append(
            "Evidence: " + ", ".join(matched_signals[:6])
        )

    # 6. India remote eligibility: maximum 15.
    points, reason, rejection = score_remote(job, profile)

    if rejection:
        return reject_job(job, rejection)

    score += points
    reasons.append(reason)

    if points == 15:
        reasons.append("Remote eligibility score: 15/15")
    elif points == 5:
        reasons.append("Remote eligibility score: 5/15")
    elif points == 0:
        reasons.append("Remote eligibility score: 0/15")

    # 7. Salary: maximum 10.
    points, reason, rejection = score_salary(job, profile)

    if rejection:
        return reject_job(job, rejection)

    score += points
    reasons.append(f"Salary: {points}/10 - {reason}")

    # 8. Experience alignment: maximum 5.
    points, reason = score_experience(combined, profile)
    score += points
    reasons.append(f"Experience: {points}/5 - {reason}")

    score = round(max(0, min(100, score)), 2)

    return ScoredJob(
        **job.model_dump(),
        score=score,
        reasons=reasons
    )
