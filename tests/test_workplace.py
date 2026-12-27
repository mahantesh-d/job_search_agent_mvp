
import unittest

from app.job_sources.workplace import classify_workplace


class TestWorkplaceClassifier(unittest.TestCase):

    def test_india_remote(self):
        result = classify_workplace(
            "Principal Cloud Architect",
            "Bangalore, India - Remote",
            "Work remotely with a distributed team.",
        )

        self.assertTrue(result["remote"])
        self.assertEqual(result["remote_scope"], "india")

    def test_us_remote(self):
        result = classify_workplace(
            "Cloud Architect",
            "Atlanta, USA - Remote",
            "Remote opportunity.",
        )

        self.assertEqual(
            result["remote_scope"],
            "outside_india",
        )

    def test_hybrid_is_not_remote(self):
        result = classify_workplace(
            "Cloud Architect",
            "Bangalore, India - Hybrid",
            "Remote flexibility available.",
        )

        self.assertFalse(result["remote"])
        self.assertEqual(result["workplace_type"], "hybrid")

    def test_onsite_is_not_remote(self):
        result = classify_workplace(
            "DevOps Architect",
            "Bangalore, India - On-site",
            "Office-based role.",
        )

        self.assertFalse(result["remote"])

    def test_unspecified_remote_location(self):
        result = classify_workplace(
            "Platform Architect",
            "Remote",
            "Work from anywhere.",
        )

        self.assertTrue(result["remote"])
        self.assertEqual(
            result["remote_scope"],
            "unspecified",
        )


if __name__ == "__main__":
    unittest.main()
    