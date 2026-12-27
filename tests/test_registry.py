
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from app.job_sources.registry import (
    load_sources,
    fetch_configured_jobs,
)


class TestSourceRegistry(unittest.TestCase):

    def create_config(self, data):
        temp_file = tempfile.NamedTemporaryFile(
            mode="w",
            suffix=".json",
            delete=False,
            encoding="utf-8",
        )
        json.dump(data, temp_file)
        temp_file.close()
        self.addCleanup(Path(temp_file.name).unlink, missing_ok=True)
        return temp_file.name

    def test_load_empty_sources(self):
        path = self.create_config({
            "greenhouse_boards": [],
            "lever_sites": [],
        })

        config = load_sources(path)

        self.assertEqual(config["greenhouse_boards"], [])
        self.assertEqual(config["lever_sites"], [])

    def test_missing_configuration_key_raises_error(self):
        path = self.create_config({
            "greenhouse_boards": [],
        })

        with self.assertRaises(ValueError):
            load_sources(path)

    def test_invalid_source_list_raises_error(self):
        path = self.create_config({
            "greenhouse_boards": "invalid",
            "lever_sites": [],
        })

        with self.assertRaises(ValueError):
            load_sources(path)

    def test_fetch_configured_jobs_calls_adapters(self):
        path = self.create_config({
            "greenhouse_boards": [
                {
                    "board_token": "test-board",
                    "company_name": "Greenhouse Company",
                }
            ],
            "lever_sites": [
                {
                    "site": "test-site",
                    "company_name": "Lever Company",
                }
            ],
        })

        with patch(
            "app.job_sources.registry.fetch_greenhouse_jobs",
            return_value=[],
        ) as greenhouse_mock, patch(
            "app.job_sources.registry.fetch_lever_jobs",
            return_value=[],
        ) as lever_mock:

            jobs = fetch_configured_jobs(path)

        self.assertEqual(jobs, [])
        greenhouse_mock.assert_called_once_with(
            board_token="test-board",
            company_name="Greenhouse Company",
        )
        lever_mock.assert_called_once_with(
            site="test-site",
            company_name="Lever Company",
        )


if __name__ == "__main__":
    unittest.main()
