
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


ROLE_SECTION_HEADINGS = [
    r"what you(?:'|â€™)ll do",
    r"what you will do",
    r"responsibilities",
    r"key responsibilities",
    r"the role",
    r"about the role",
    r"role overview",
    r"what we are looking for",
    r"what you(?:'|â€™)ll bring",
    r"what you will bring",
    r"required qualifications",
    r"minimum qualifications",
    r"basic qualifications",
    r"requirements",
    r"your impact",
    r"day to day",
]


def extract_role_specific_text(description):
    raw = str(description or "")

    if not raw.strip():
        return ""

    heading_pattern = re.compile(
        r"(?im)^\s*(?:"
        + "|".join(ROLE_SECTION_HEADINGS)
        + r")\s*:?\s*$"
    )

    matches = list(heading_pattern.finditer(raw))

    if not matches:
        inline_pattern = re.compile(
            r"(?i)\b(?:"
            + "|".join(ROLE_SECTION_HEADINGS)
            + r")\s*:?\s*"
        )
        inline_match = inline_pattern.search(raw)

        if inline_match:
            return raw[inline_match.start():]

        return raw

    return raw[matches[0].start():]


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
    r"\bdata engineer\b",
    r"\bstaff data\b",
    r"\bdata scientist\b",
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


SKILL_SYNONYMS = {
    "Azure": ["azure", "microsoft azure"],
    "AWS": ["aws", "amazon web services"],
    "Kubernetes": [
        "kubernetes",
        "k8s",
        "aks",
        "azure kubernetes service",
        "eks",
        "amazon eks",
        "elastic kubernetes service",
    ],
    "Terraform": ["terraform", "terraform modules"],
    "Ansible": ["ansible"],
    "CI/CD": [
        "ci cd",
        "continuous integration",
        "continuous delivery",
        "continuous deployment",
    ],
    "GitHub Actions": ["github actions"],
    "Azure DevOps": ["azure devops", "ado"],
    "Jenkins": ["jenkins"],
    "Docker": ["docker", "containerization", "containers"],
    "Helm": ["helm", "helm charts"],
    "Python": ["python", "python3"],
    "Linux": ["linux"],
    "Elasticsearch": [
        "elasticsearch",
        "elastic stack",
        "elastic search",
    ],
    "Kibana": ["kibana"],
    "Databricks": ["databricks", "azure databricks"],
    "Hadoop": ["hadoop"],
    "Spark": ["spark", "apache spark", "pyspark"],
    "Prometheus": ["prometheus"],
    "Grafana": ["grafana"],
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
    "OIDC": ["oidc", "openid connect"],
    "RBAC": ["rbac", "role based access control"],
    "Infrastructure as Code": [
        "infrastructure as code",
        "iac",
    ],
    "SRE": ["sre", "site reliability engineering"],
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
    "Agile": ["agile", "agile methodology"],
    "Scrum": ["scrum"],
    "Cloud Architecture": [
        "cloud architecture",
        "cloud architect",
        "cloud solution architecture",
        "cloud solutions architecture",
        "multi cloud architecture",
        "hybrid cloud architecture",
    ],
    "Cloud Infrastructure": [
        "cloud infrastructure",
        "infrastructure architecture",
        "cloud environments",
        "cloud operations",
        "compute infrastructure",
    ],
    "CloudFormation": [
        "cloudformation",
        "aws cloudformation",
    ],
    "GitLab CI": [
        "gitlab ci",
        "gitlab ci cd",
        "gitlab pipelines",
    ],
    "Monitoring & Observability": [
        "observability",
        "monitoring",
        "metrics and logging",
        "distributed tracing",
        "application performance monitoring",
        "infrastructure monitoring",
    ],
    "FinOps": [
        "finops",
        "cloud cost optimization",
        "cloud cost management",
        "cost optimization",
        "cloud economics",
    ],
    "Incident Management": [
        "incident management",
        "incident response",
        "production incidents",
        "major incident management",
        "on call",
    ],
    "Disaster Recovery": [
        "disaster recovery",
        "business continuity",
        "high availability",
        "fault tolerance",
        "resilience engineering",
    ],
    "Automation": [
        "infrastructure automation",
        "deployment automation",
        "configuration management",
        "operational automation",
        "automated provisioning",
    ],
    "Security & IAM": [
        "identity and access management",
        "identity management",
        "access management",
        "cloud security",
        "security architecture",
        "authentication and authorization",
    ],
    "Networking": [
        "cloud networking",
        "virtual networks",
        "vpc",
        "network architecture",
        "load balancing",
        "private endpoints",
    ],
    "Bash": ["bash", "shell scripting"],
    "PowerShell": ["powershell"],
    "Alertmanager": ["alertmanager"],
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
    "technical ownership",
    "ownership",
    "reliability",
    "enterprise architecture",
    "mentoring",
    "cross functional leadership",
    "system design",
    "scalable systems",
    "architecture decisions",
    "design decisions",
    "engineering standards",
    "operational excellence",
    "cross team collaboration",
    "production support",
    "service reliability",
]


BACKEND_ENGINEERING_SIGNALS = [
    "backend services",
    "backend engineering",
    "backend development",
    "go services",
    "event driven services",
    "kafka",
    "postgres",
    "nosql",
    "redis",
    "rest apis",
    "api development",
    "ui development",
    "production code",
]


CLOUD_PLATFORM_SIGNALS = [
    "cloud infrastructure",
    "cloud architecture",
    "platform engineering",
    "developer platform",
    "developer experience",
    "infrastructure as code",
    "terraform",
    "ansible",
    "cloud migration",
    "kubernetes platform",
    "site reliability",
    "observability",
    "cloud operations",
    "infrastructure automation",
]


def score_domain_alignment(combined):
    """
    Maximum penalty: 15 points.
    Distinguishes backend product engineering from
    cloud/platform engineering.
    """
    backend_matches = [
        signal for signal in BACKEND_ENGINEERING_SIGNALS
        if contains_term(combined, signal)
    ]

    platform_matches = [
        signal for signal in CLOUD_PLATFORM_SIGNALS
        if contains_term(combined, signal)
    ]

    backend_count = len(backend_matches)
    platform_count = len(platform_matches)

    if backend_count >= 5 and platform_count <= 2:
        return -15, (
            "Backend product engineering is dominant; "
            "limited cloud/platform responsibility"
        )

    if backend_count >= 3 and platform_count <= 3:
        return -7.5, (
            "Mixed backend and cloud/platform responsibilities; "
            "review primary focus"
        )

    return 0, "Cloud/platform domain alignment acceptable"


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

    architecture_title = contains_any(
        title,
        ["architect", "chief architect"]
    )

    platform_focus = contains_any(
        title,
        [
            "cloud platform",
            "platform engineering",
            "platform engineer",
            "infrastructure platform",
            "developer platform",
            "platform infrastructure",
        ]
    )

    cloud_engineering_title = (
        contains_any(title, ["cloud"])
        and contains_any(
            title,
            ["engineer", "engineering", "architect"]
        )
    )

    cloud_platform_title = (
        platform_focus or cloud_engineering_title
    )

    seniority_confirmed = contains_any(
        title,
        SENIORITY_INDICATORS
    )

    if matched_titles:
        points = 20
        reason = "Target role match: " + ", ".join(matched_titles)

    elif architecture_title:
        points = 20
        reason = "Architecture role match"

    elif cloud_platform_title and seniority_confirmed:
        points = 20
        reason = "Senior cloud/platform engineering role match"

    elif cloud_platform_title:
        points = 17.5
        reason = "Cloud/platform engineering role match"

    else:
        points = 15
        reason = "Relevant cloud/platform/architecture role"

    if seniority_confirmed:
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
    role_description = extract_role_specific_text(job.description)
    role_text = normalize(role_description)

    combined = f"{title} {role_text}"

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

    role_match = contains_any(title, ROLE_INDICATORS)

    if not role_match:
        role_match = contains_any(
            role_text,
            [
                "cloud architecture",
                "platform engineering",
                "infrastructure engineering",
                "devops",
                "site reliability",
                "kubernetes",
                "cloud infrastructure",
                "cloud platform",
                "developer platform",
                "developer experience",
                "infrastructure as code",
            ]
        )

    if not role_match:
        return reject_job(
            job,
            "Rejected: no relevant cloud/platform/DevOps role evidence"
        )

    score = 0.0
    reasons = []

    points, reason = score_role(title, role_text, profile)
    score += points
    reasons.append(f"Role match: {points}/25 - {reason}")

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

    points, matched_signals = score_leadership(combined)
    score += points

    reasons.append(
        f"Architecture/leadership: {points}/20"
    )

    if matched_signals:
        reasons.append(
            "Evidence: " + ", ".join(matched_signals[:6])
        )

    domain_points, domain_reason = score_domain_alignment(combined)
    score += domain_points

    reasons.append(
        f"Domain alignment: {domain_points} - {domain_reason}"
    )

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

    points, reason, rejection = score_salary(job, profile)

    if rejection:
        return reject_job(job, rejection)

    score += points
    reasons.append(f"Salary: {points}/10 - {reason}")

    points, reason = score_experience(combined, profile)
    score += points
    reasons.append(f"Experience: {points}/5 - {reason}")

    score = round(max(0, min(100, score)), 2)

    return ScoredJob(
        **job.model_dump(),
        score=score,
        reasons=reasons
    )
