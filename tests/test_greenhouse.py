
import unittest
from unittest.mock import patch, Mock

from app.job_sources.greenhouse import (
    fetch_greenhouse_jobs,
    clean_description,
)


class TestGreenhouseSource(unittest.TestCase):

    @patch("app.job_sources.greenhouse.requests.get")
    def test_fetch_greenhouse_jobs(self, mock_get):

        mock_response = Mock()

        mock_response.json.return_value = {
            "jobs": [
                {
                    "id": 12345,
                    "title": "Senior Cloud Architect",
                    "location": {
                        "name": "Remote - India"
                    },
                    "content": (
                        "<p>Azure, AWS, Kubernetes and Terraform</p>"
                    ),
                    "absolute_url": (
                        "https://example.com/jobs/12345"
                    ),
                    "updated_at": "2026-12-27T10:00:00Z",
                }
            ]
        }

        mock_get.return_value = mock_response

        jobs = fetch_greenhouse_jobs(
            board_token="testcompany",
            company_name="Test Company",
        )

        self.assertEqual(len(jobs), 1)

        job = jobs[0]

        self.assertEqual(job.title, "Senior Cloud Architect")
        self.assertEqual(job.company, "Test Company")
        self.assertEqual(job.location, "Remote - India")
        self.assertTrue(job.remote)
        self.assertIn("Azure", job.description)
        self.assertEqual(job.source, "Greenhouse")
        self.assertEqual(job.salary_lpa, None)
        self.assertEqual(
            job.apply_url,
            "https://example.com/jobs/12345"
        )

        self.assertTrue(
            job.job_id.startswith("greenhouse_testcompany_")
        )

        mock_get.assert_called_once()

    @patch("app.job_sources.greenhouse.requests.get")
    def test_empty_job_title_is_ignored(self, mock_get):

        mock_response = Mock()

        mock_response.json.return_value = {
            "jobs": [
                {
                    "id": 100,
                    "title": "",
                    "location": {"name": "India"},
                }
            ]
        }

        mock_get.return_value = mock_response

        jobs = fetch_greenhouse_jobs(
            "testcompany",
            "Test Company",
        )

        self.assertEqual(len(jobs), 0)

    def test_empty_board_token_raises_error(self):

        with self.assertRaises(ValueError):
            fetch_greenhouse_jobs("", "Test Company")

    def test_clean_html_description(self):

        result = clean_description(
            "<p>Azure <strong>Kubernetes</strong></p>"
        )

        self.assertEqual(result, "Azure Kubernetes")


if __name__ == "__main__":
    unittest.main()
