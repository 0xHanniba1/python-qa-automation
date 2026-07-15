import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tests._helpers import (
    json_output,
    load_script_module,
    run_script,
    write_files,
)


scaffold = load_script_module("scaffold")
validator = load_script_module("validate_generated")


class ValidatorStatusTests(unittest.TestCase):
    def test_complete_api_and_ui_scaffolds_pass_structure_validation(self):
        cases = [
            ("api", scaffold.api_files("resume_api")),
            ("ui", scaffold.ui_files("resume_ui")),
        ]

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for mode, files in cases:
                with self.subTest(mode=mode):
                    project = root / mode
                    write_files(project, files)

                    result = run_script(
                        "validate_generated",
                        project,
                        "--mode",
                        mode,
                    )
                    payload = json_output(result)

                    self.assertEqual(result.returncode, 0, result.stdout)
                    self.assertEqual(payload["status"], "pass")
                    self.assertEqual(payload["errors"], {})

    def test_empty_project_fails_structure_validation(self):
        with tempfile.TemporaryDirectory() as temporary:
            project = Path(temporary)
            (project / "pyproject.toml").write_text(
                '[project]\nname = "empty-project"\nversion = "0.1.0"\n',
                encoding="utf-8",
            )

            result = run_script("validate_generated", project)
            payload = json_output(result)

            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(payload["status"], "fail")
            self.assertIn("tests", payload["errors"])

    def test_empty_test_file_fails_structure_validation(self):
        with tempfile.TemporaryDirectory() as temporary:
            project = Path(temporary)
            write_files(
                project,
                {
                    "pyproject.toml": """
                        [project]
                        name = "empty-test-project"
                        version = "0.1.0"
                    """,
                    "tests/test_empty.py": "",
                },
            )

            result = run_script("validate_generated", project)
            payload = json_output(result)

            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(payload["status"], "fail")
            self.assertEqual(
                payload["errors"]["tests"],
                "pytest test files contain no collectable tests",
            )

    def test_test_shell_without_test_candidates_fails_structure_validation(self):
        cases = {
            "imports_and_pass": "import os\n\npass\n",
            "non_collectable_class": (
                "class Helper:\n"
                "    def test_not_collected(self):\n"
                "        assert True\n"
            ),
        }
        for name, content in cases.items():
            with self.subTest(name=name), tempfile.TemporaryDirectory() as temporary:
                project = Path(temporary)
                write_files(
                    project,
                    {
                        "pyproject.toml": """
                            [project]
                            name = "test-shell-project"
                            version = "0.1.0"
                        """,
                        "tests/test_shell.py": content,
                    },
                )

                result = run_script("validate_generated", project)
                payload = json_output(result)

                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(payload["status"], "fail")
                self.assertIn("no collectable tests", payload["errors"]["tests"])

    def test_api_mode_reports_missing_required_file(self):
        with tempfile.TemporaryDirectory() as temporary:
            project = Path(temporary)
            files = scaffold.api_files("resume_api")
            files.pop("tests/api/test_health.py")
            write_files(project, files)

            result = run_script(
                "validate_generated",
                project,
                "--mode",
                "api",
            )
            payload = json_output(result)

            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(payload["status"], "fail")
            self.assertIn("tests/api/test_*.py", payload["errors"])

    def test_python_syntax_error_returns_structured_failure(self):
        with tempfile.TemporaryDirectory() as temporary:
            project = Path(temporary)
            write_files(project, scaffold.api_files("resume_api"))
            broken = project / "tests" / "api" / "test_broken.py"
            broken.write_text("def broken(:\n", encoding="utf-8")

            result = run_script("validate_generated", project, "--mode", "api")
            payload = json_output(result)

            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(payload["status"], "fail")
            self.assertIn(str(broken.resolve()), payload["errors"])

    def test_pytest_ini_project_can_be_validated_without_pyproject(self):
        with tempfile.TemporaryDirectory() as temporary:
            project = Path(temporary)
            write_files(
                project,
                {
                    "pytest.ini": "[pytest]\ntestpaths = tests\n",
                    "tests/test_ok.py": "def test_ok():\n    assert True\n",
                },
            )

            result = run_script("validate_generated", project)
            payload = json_output(result)

            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertEqual(payload["status"], "pass")

    def test_missing_collection_dependency_returns_partial(self):
        missing = "qa-automation-dependency-that-does-not-exist"
        with tempfile.TemporaryDirectory() as temporary:
            project = Path(temporary)
            write_files(
                project,
                {
                    "pyproject.toml": f"""
                        [project]
                        name = "partial-project"
                        version = "0.1.0"
                        dependencies = ["{missing}>=1"]
                    """,
                    "tests/test_ok.py": "def test_ok():\n    assert True\n",
                },
            )

            result = run_script("validate_generated", project, "--collect")
            payload = json_output(result)

            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(payload["status"], "partial")
            self.assertIn(missing, payload["skipped"]["pytest --collect-only"])

    def test_missing_active_marker_dependency_returns_partial(self):
        missing = "qa-active-marker-dependency-that-does-not-exist"
        with tempfile.TemporaryDirectory() as temporary:
            project = Path(temporary)
            write_files(
                project,
                {
                    "pyproject.toml": f"""
                        [project]
                        name = "marker-project"
                        version = "0.1.0"
                        dependencies = [
                            "{missing}>=1; python_version >= '3.0'",
                        ]
                    """,
                    "tests/test_ok.py": "def test_ok():\n    assert True\n",
                },
            )

            result = run_script("validate_generated", project, "--collect")
            payload = json_output(result)

            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(payload["status"], "partial")
            self.assertIn(missing, payload["skipped"]["pytest --collect-only"])

    def test_incompatible_dependency_version_returns_partial(self):
        with tempfile.TemporaryDirectory() as temporary:
            project = Path(temporary)
            write_files(
                project,
                {
                    "pyproject.toml": """
                        [project]
                        name = "version-project"
                        version = "0.1.0"
                        dependencies = ["pytest>9999"]
                    """,
                    "tests/test_ok.py": "def test_ok():\n    assert True\n",
                },
            )

            result = run_script("validate_generated", project, "--collect")
            payload = json_output(result)

            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(payload["status"], "partial")
            self.assertIn("pytest", payload["skipped"]["pytest --collect-only"])

    def test_rejects_non_finite_collection_timeouts(self):
        with tempfile.TemporaryDirectory() as temporary:
            project = Path(temporary)
            write_files(
                project,
                {
                    "pytest.ini": "[pytest]\ntestpaths = tests\n",
                    "tests/test_ok.py": "def test_ok():\n    assert True\n",
                },
            )

            for value in ("nan", "inf", "-inf"):
                with self.subTest(value=value):
                    result = run_script(
                        "validate_generated",
                        project,
                        f"--collect-timeout={value}",
                    )

                    self.assertEqual(result.returncode, 2)
                    self.assertIn("must be finite", result.stderr)


class ValidatorCollectionTests(unittest.TestCase):
    def test_collection_timeout_is_bounded_and_reported_as_failure(self):
        with tempfile.TemporaryDirectory() as temporary:
            project = Path(temporary)
            timeout = subprocess.TimeoutExpired(
                cmd=["python", "-m", "pytest"],
                timeout=2.5,
                output="collection started",
            )

            with mock.patch.object(validator, "missing_dependencies", return_value=[]):
                with mock.patch.object(
                    validator.subprocess,
                    "run",
                    side_effect=timeout,
                ) as run:
                    errors, skipped = validator.run_collect(project, timeout=2.5)

            self.assertEqual(skipped, {})
            self.assertIn("pytest --collect-only", errors)
            self.assertIn("timed out after 2.5s", errors["pytest --collect-only"])
            self.assertEqual(run.call_args.kwargs["timeout"], 2.5)


if __name__ == "__main__":
    unittest.main()
