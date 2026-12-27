
import unittest

from app.models import Job
from app.scoring import (
    load_profile,
    score_job,
    score_experience,
    score_skills,
    score_leadership,
    score_domain_alignment,
)


class TestJobScoring(unittest.TestCase):

    def setUp(self):
        self.profile = load_profile()

    def make_job(
        self,
        salary=65,
        title="Senior Cloud Architect",
        location="India",
        remote=True,
        workplace_type="remote",
        remote_scope="india",
        description=(
            "Azure AWS Kubernetes Terraform "
            "Cloud Architecture Platform Engineering "
            "technical leadership migration"
        ),
    ):
        return Job(
            title=title,
            company="Test Company",
            location=location,
            remote=remote,
            workplace_type=workplace_type,
            remote_scope=remote_scope,
            description=description,
            salary_lpa=salary,
            apply_url="https://example.com/job/test",
            source="Test",
            posted_date="2026-12-27",
            job_id=f"test-{title}-{salary}"
        )

    # Salary and role tests

    def test_salary_below_minimum_rejected(self):
        job = self.make_job(salary=50)
        result = score_job(job, self.profile)
        self.assertEqual(result.score, 0)

    def test_salary_meeting_target(self):
        job = self.make_job(salary=60)
        result = score_job(job, self.profile)
        self.assertGreater(result.score, 0)

    def test_salary_undisclosed_not_rejected(self):
        job = self.make_job(salary=None)
        result = score_job(job, self.profile)
        self.assertGreater(result.score, 0)

    def test_architect_role_gets_positive_score(self):
        job = self.make_job(salary=65)
        result = score_job(job, self.profile)
        self.assertGreaterEqual(result.score, 50)

    def test_sales_role_rejected(self):
        job = self.make_job(title="Senior Cloud Sales Manager")
        result = score_job(job, self.profile)
        self.assertEqual(result.score, 0)

    def test_product_manager_role_rejected(self):
        job = self.make_job(title="Senior Product Manager")
        result = score_job(job, self.profile)
        self.assertEqual(result.score, 0)

    # Workplace eligibility tests

    def test_hybrid_role_rejected(self):
        job = self.make_job(
            workplace_type="hybrid",
            remote=False,
            remote_scope="not_remote",
        )
        result = score_job(job, self.profile)
        self.assertEqual(result.score, 0)

    def test_onsite_role_rejected(self):
        job = self.make_job(
            workplace_type="onsite",
            remote=False,
            remote_scope="not_remote",
        )
        result = score_job(job, self.profile)
        self.assertEqual(result.score, 0)

    def test_us_only_remote_role_rejected(self):
        job = self.make_job(
            location="United States",
            remote=True,
            remote_scope="outside_india",
        )
        result = score_job(job, self.profile)
        self.assertEqual(result.score, 0)

    def test_india_remote_role_gets_positive_score(self):
        job = self.make_job(
            location="India",
            remote=True,
            remote_scope="india",
        )
        result = score_job(job, self.profile)
        self.assertGreater(result.score, 0)
        self.assertIn(
            "Remote eligibility: India confirmed",
            result.reasons,
        )

    def test_unspecified_remote_scope_requires_verification(self):
        job = self.make_job(
            location="Remote",
            remote=True,
            remote_scope="unspecified",
        )
        result = score_job(job, self.profile)
        self.assertGreater(result.score, 0)
        self.assertIn(
            "Remote role; country eligibility unverified",
            result.reasons,
        )

    # Skill recognition tests

    def test_aks_and_eks_recognised_as_kubernetes(self):
        points, matched = score_skills(
            "Experienced with AKS and EKS",
            self.profile
        )

        self.assertIn("Kubernetes", matched)
        self.assertEqual(matched.count("Kubernetes"), 1)
        self.assertGreater(points, 0)

    def test_openid_connect_recognised_as_oidc(self):
        points, matched = score_skills(
            "Experience implementing OpenID Connect",
            self.profile
        )

        self.assertIn("OIDC", matched)
        self.assertGreater(points, 0)

    # Experience and leadership tests

    def test_experience_alignment_for_14_year_candidate(self):
        points, reason = score_experience(
            "Requires 10+ years of experience",
            self.profile
        )

        self.assertEqual(points, 5)
        self.assertIn("Experience alignment", reason)

    def test_undisclosed_experience_gets_partial_points(self):
        points, reason = score_experience(
            "Cloud architect responsible for platform design",
            self.profile
        )

        self.assertEqual(points, 2.5)
        self.assertIn("not explicitly stated", reason)

    def test_leadership_evidence_increases_score(self):
        points, matched = score_leadership(
            "Own technical strategy, architecture, "
            "team leadership and mentoring"
        )

        self.assertGreater(points, 0)
        self.assertIn("architecture", matched)
        self.assertIn("team leadership", matched)

    # Domain alignment tests

    def test_backend_dominant_role_receives_full_penalty(self):
        points, reason = score_domain_alignment(
            "backend services backend engineering "
            "backend development go services kafka "
            "postgres nosql redis rest apis "
            "cloud infrastructure"
        )

        self.assertEqual(points, -15)
        self.assertIn("Backend product engineering", reason)

    def test_mixed_backend_platform_role_receives_partial_penalty(self):
        points, reason = score_domain_alignment(
            "backend services kafka postgres "
            "cloud infrastructure terraform "
            "platform engineering"
        )

        self.assertEqual(points, -7.5)
        self.assertIn("Mixed backend", reason)

    def test_cloud_platform_role_receives_no_penalty(self):
        points, reason = score_domain_alignment(
            "cloud architecture terraform ansible "
            "kubernetes platform observability "
            "infrastructure automation"
        )

        self.assertEqual(points, 0)
        self.assertIn("acceptable", reason)

    # End-to-end scoring tests

    def test_final_score_never_exceeds_100(self):
        job = self.make_job(
            description=(
                "Azure AWS Kubernetes AKS EKS Terraform Ansible "
                "Docker Helm Python Linux Elasticsearch Kibana "
                "Databricks Hadoop Spark Prometheus Grafana "
                "architecture technical strategy technical roadmap "
                "platform design cloud migration team leadership "
                "stakeholder management engineering leadership "
                "technical direction ownership reliability "
                "enterprise architecture mentoring "
                "cross functional leadership system design "
                "10+ years of experience"
            )
        )

        result = score_job(job, self.profile)

        self.assertLessEqual(result.score, 100)
        self.assertGreaterEqual(result.score, 0)

    def test_backend_identity_role_does_not_score_as_strong_match(self):
        job = self.make_job(
            salary=None,
            title="Staff Software Engineer, Identity & AI Platform",
            description=(
                "Lead backend services for identity management. "
                "Build event-driven services using Go, Kafka, "
                "Postgres, NoSQL and Redis. Develop APIs and UI. "
                "Write production code and lead software engineers "
                "across multiple teams."
            ),
        )

        result = score_job(job, self.profile)

        self.assertLess(
            result.score,
            55,
            "Backend-focused identity engineering should not "
            "receive a strong cloud-platform match score."
        )

    def test_cloud_platform_observability_role_scores_well(self):
        job = self.make_job(
            salary=None,
            title="Staff Engineer, Cloud Platform",
            description=(
                "Own observability, FinOps, incident management, "
                "disaster recovery and cloud cost optimization. "
                "Set technical direction for cloud infrastructure. "
                "Build automation to improve availability and "
                "platform reliability."
            ),
        )

        result = score_job(job, self.profile)

        self.assertGreaterEqual(result.score, 55)

    def test_principal_cloud_platform_engineer_scores_well(self):
        job = self.make_job(
            salary=None,
            title="Principal Cloud Platform Engineer",
            description=(
                "Own cloud infrastructure, developer experience "
                "and platform engineering. Design and operate "
                "highly available cloud platforms. Lead technical "
                "architecture and engineering standards."
            ),
        )

        result = score_job(job, self.profile)

        self.assertGreaterEqual(result.score, 55)


if __name__ == "__main__":
    unittest.main()
