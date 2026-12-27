
import unittest
from unittest.mock import patch, Mock

from app.job_sources.lever import fetch_lever_jobs


class TestLeverSource(unittest.TestCase):

    @patch("app.job_sources.lever.requests.get")
    def test_fetch_lever_jobs(self, mock_get):

        mock_response = Mock()

        mock_response.json.return_value = [
            {
                "id": "abc123",
                "text": "Senior Cloud Architect",
                "categories": {
                    "location": "Remote - India"
                },
                "descriptionPlain": (
                    "Design Azure and AWS cloud platforms."
                ),
                "additional": (
                    "Experience with Kubernetes and Terraform."
                ),
                "hostedUrl": (
                    "https://jobs.example.com/abc123"
                ),
            }
        ]

        mock_get.return_value = mock_response

        jobs = fetch_lever_jobs(
            site="testcompany",
            company_name="Test Company",
        )

        self.assertEqual(len(jobs), 1)

        job = jobs[0]

        self.assertEqual(job.title, "Senior Cloud Architect")
        self.assertEqual(job.company, "Test Company")
        self.assertEqual(job.location, "Remote - India")
        self.assertTrue(job.remote)
        self.assertIn("Azure", job.description)
        self.assertIn("Kubernetes", job.description)
        self.assertEqual(job.source, "Lever")
        self.assertEqual(
            job.apply_url,
            "https://jobs.example.com/abc123"
        )
        self.assertEqual(
            job.job_id,
            "lever_testcompany_abc123"
        )

        mock_get.assert_called_once()

    @patch("app.job_sources.lever.requests.get")
    def test_empty_title_is_ignored(self, mock_get):

        mock_response = Mock()
        mock_response.json.return_value = [
            {
                "id": "abc123",
                "text": "",
                "categories": {},
            }
        ]

        mock_get.return_value = mock_response

        jobs = fetch_lever_jobs(
            "testcompany",
            "Test Company",
        )

        self.assertEqual(len(jobs), 0)

    def test_empty_site_raises_error(self):

        with self.assertRaises(ValueError):
            fetch_lever_jobs("", "Test Company")


if __name__ == "__main__":
    unittest.main()
