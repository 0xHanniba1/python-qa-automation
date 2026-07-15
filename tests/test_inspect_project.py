import os
import shlex
import subprocess
import tempfile
import unittest
from pathlib import Path

from tests._helpers import json_output, run_script, write_files


class InspectProjectTests(unittest.TestCase):
    def test_detects_api_project_entry_points(self):
        with tempfile.TemporaryDirectory() as temporary:
            project = Path(temporary)
            write_files(
                project,
                {
                    "README.md": "# API tests\n",
                    ".env.example": "API_BASE_URL=http://127.0.0.1:8000\n",
                    "pyproject.toml": """
                        [project]
                        name = "api-tests"
                        version = "0.1.0"
                        dependencies = ["pytest>=8", "requests>=2.32"]
                    """,
                    "tests/conftest.py": "import pytest\n",
                    "tests/api/test_health.py": "def test_health():\n    assert True\n",
                },
            )

            result = run_script("inspect_project", project)
            payload = json_output(result)

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(payload["ok"])
            self.assertEqual(payload["frameworks"], ["pytest", "requests"])
            self.assertEqual(payload["instructions"], ["README.md"])
            self.assertEqual(payload["manifests"], ["pyproject.toml"])
            self.assertEqual(payload["test_dirs"], ["tests"])
            self.assertEqual(payload["conftest_files"], ["tests/conftest.py"])
            self.assertEqual(payload["env_examples"], [".env.example"])
            self.assertTrue(
                any(
                    command.endswith(" -m pytest")
                    for command in payload["likely_commands"]
                ),
                payload["likely_commands"],
            )

    def test_detects_ui_project_and_page_objects(self):
        with tempfile.TemporaryDirectory() as temporary:
            project = Path(temporary)
            write_files(
                project,
                {
                    "pyproject.toml": """
                        [project]
                        name = "ui-tests"
                        version = "0.1.0"
                        dependencies = ["pytest>=8", "pytest-playwright>=0.7"]
                    """,
                    "pages/home_page.py": "from playwright.sync_api import expect\n",
                    "tests/e2e/test_smoke.py": "def test_smoke():\n    assert True\n",
                },
            )

            result = run_script("inspect_project", project)
            payload = json_output(result)

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(payload["frameworks"], ["pytest", "playwright"])
            self.assertEqual(payload["page_dirs"], ["pages"])
            self.assertTrue(
                any(
                    command.endswith(" -m playwright install chromium")
                    for command in payload["likely_commands"]
                ),
                payload["likely_commands"],
            )

    def test_plain_pyproject_does_not_imply_pytest_commands(self):
        with tempfile.TemporaryDirectory() as temporary:
            project = Path(temporary)
            write_files(
                project,
                {
                    "pyproject.toml": """
                        [project]
                        name = "plain-project"
                        version = "0.1.0"
                    """,
                    "main.py": "def main():\n    return 0\n",
                },
            )

            result = run_script("inspect_project", project)
            payload = json_output(result)

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(payload["frameworks"], [])
            self.assertEqual(payload["likely_commands"], [])

    def test_pyproject_description_does_not_imply_frameworks(self):
        with tempfile.TemporaryDirectory() as temporary:
            project = Path(temporary)
            write_files(
                project,
                {
                    "pyproject.toml": """
                        [project]
                        name = "plain-project"
                        version = "0.1.0"
                        description = "does not use requests or pytest"
                    """,
                },
            )

            result = run_script("inspect_project", project)
            payload = json_output(result)

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(payload["frameworks"], [])
            self.assertEqual(payload["likely_commands"], [])

    def test_detects_structured_pyproject_and_requirements_sources(self):
        with tempfile.TemporaryDirectory() as temporary:
            project = Path(temporary)
            write_files(
                project,
                {
                    "pyproject.toml": """
                        [project]
                        name = "structured-project"
                        version = "0.1.0"
                        dependencies = ["requests>=2.32"]

                        [project.optional-dependencies]
                        api = ["httpx>=0.28"]

                        [tool.pytest.ini_options]
                        addopts = "-q"
                    """,
                    "requirements-ui.txt": "playwright>=1.50\n",
                },
            )

            result = run_script("inspect_project", project)
            payload = json_output(result)

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(
                payload["frameworks"],
                ["pytest", "playwright", "requests", "httpx"],
            )

    def test_detects_structured_setup_cfg_and_tox_ini_sources(self):
        with tempfile.TemporaryDirectory() as temporary:
            project = Path(temporary)
            write_files(
                project,
                {
                    "setup.cfg": """
                        [tool:pytest]
                        addopts = -q

                        [options]
                        install_requires =
                            requests>=2.32
                    """,
                    "tox.ini": """
                        [testenv]
                        deps =
                            httpx>=0.28
                    """,
                },
            )

            result = run_script("inspect_project", project)
            payload = json_output(result)

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(payload["frameworks"], ["pytest", "requests", "httpx"])

    def test_framework_detection_is_not_limited_to_sample_files(self):
        with tempfile.TemporaryDirectory() as temporary:
            project = Path(temporary)
            files = {
                "pyproject.toml": """
                    [project]
                    name = "large-project"
                    version = "0.1.0"
                """,
                "z_requests_client.py": "import requests\n",
            }
            files.update({f"a{index:02}.py": "" for index in range(40)})
            write_files(project, files)

            result = run_script("inspect_project", project)
            payload = json_output(result)

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("requests", payload["frameworks"])

    def test_likely_commands_quote_malicious_interpreter_path(self):
        with tempfile.TemporaryDirectory() as temporary:
            project = Path(temporary) / "project $(printf injected) `printf injected`"
            interpreter = project / ".venv" / "bin" / "python"
            write_files(
                project,
                {
                    "pyproject.toml": """
                        [project]
                        name = "quoted-command-project"
                        version = "0.1.0"
                        dependencies = ["pytest>=8"]
                    """,
                    ".venv/bin/python": "",
                },
            )

            result = run_script("inspect_project", project)
            payload = json_output(result)

            self.assertEqual(result.returncode, 0, result.stderr)
            quoted_interpreter = (
                subprocess.list2cmdline([str(interpreter.resolve())])
                if os.name == "nt"
                else shlex.quote(str(interpreter.resolve()))
            )
            self.assertEqual(
                payload["likely_commands"],
                [
                    f"{quoted_interpreter} -m pytest --collect-only",
                    f"{quoted_interpreter} -m pytest",
                ],
            )


if __name__ == "__main__":
    unittest.main()
