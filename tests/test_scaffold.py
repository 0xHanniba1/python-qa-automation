import os
import tempfile
import unittest
from pathlib import Path

from tests._helpers import (
    load_script_module,
    relative_files,
    run_script,
)


scaffold = load_script_module("scaffold")


class NormalizePackageTests(unittest.TestCase):
    def test_normalizes_empty_numeric_and_keyword_names(self):
        cases = {
            "": "qa_automation",
            "123 demo": "qa_123_demo",
            "class": "qa_class",
            "Resume API": "resume_api",
        }

        for name, expected in cases.items():
            with self.subTest(name=name):
                self.assertEqual(scaffold.normalize_package(name), expected)

    def test_prefixes_dependency_and_standard_library_names(self):
        reserved = ["json", "playwright", "pytest", "requests"]

        for name in reserved:
            with self.subTest(name=name):
                self.assertEqual(scaffold.normalize_package(name), f"qa_{name}")


class ScaffoldOutputTests(unittest.TestCase):
    API_FILES = {
        ".env.example",
        ".gitignore",
        "pyproject.toml",
        "src/resume_api/__init__.py",
        "src/resume_api/api_client.py",
        "tests/api/test_health.py",
        "tests/conftest.py",
    }
    UI_FILES = {
        ".env.example",
        ".gitignore",
        "pages/__init__.py",
        "pages/home_page.py",
        "pyproject.toml",
        "tests/conftest.py",
        "tests/e2e/test_smoke.py",
    }

    def test_scaffolds_expected_api_and_ui_file_sets(self):
        cases = [
            ("api", "Resume API", self.API_FILES),
            ("ui", "Resume UI", self.UI_FILES),
        ]

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for mode, project_name, expected in cases:
                with self.subTest(mode=mode):
                    output = root / mode
                    result = run_script(
                        "scaffold",
                        "--mode",
                        mode,
                        "--out",
                        output,
                        "--project-name",
                        project_name,
                    )

                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(relative_files(output), expected)

    def test_accepts_an_existing_empty_output_directory(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "empty"
            output.mkdir()

            result = run_script(
                "scaffold",
                "--mode",
                "api",
                "--out",
                output,
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue((output / "pyproject.toml").is_file())

    def test_refuses_a_non_empty_output_directory_without_force(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "existing"
            output.mkdir()
            sentinel = output / "keep.txt"
            sentinel.write_text("keep me", encoding="utf-8")

            result = run_script(
                "scaffold",
                "--mode",
                "api",
                "--out",
                output,
            )

            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(sentinel.read_text(encoding="utf-8"), "keep me")
            self.assertFalse((output / "pyproject.toml").exists())

    @unittest.skipUnless(hasattr(os, "symlink"), "symlinks are unavailable")
    def test_refuses_an_output_directory_symlink(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            real_output = root / "real-output"
            real_output.mkdir()
            linked_output = root / "linked-output"
            try:
                linked_output.symlink_to(real_output, target_is_directory=True)
            except OSError as exc:
                self.skipTest(f"could not create symlink: {exc}")

            result = run_script(
                "scaffold",
                "--mode",
                "api",
                "--out",
                linked_output,
            )

            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(list(real_output.iterdir()), [])

    @unittest.skipUnless(hasattr(os, "symlink"), "symlinks are unavailable")
    def test_refuses_an_output_path_with_a_symlink_ancestor(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            outside = root / "outside"
            outside.mkdir()
            linked_parent = root / "linked-parent"
            try:
                linked_parent.symlink_to(outside, target_is_directory=True)
            except OSError as exc:
                self.skipTest(f"could not create symlink: {exc}")

            result = run_script(
                "scaffold",
                "--mode",
                "api",
                "--out",
                linked_parent / "child",
            )

            self.assertNotEqual(result.returncode, 0)
            self.assertFalse((outside / "child").exists())

    @unittest.skipUnless(hasattr(os, "symlink"), "symlinks are unavailable")
    def test_refuses_a_dangling_symlink_that_escapes_output(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            output = root / "output"
            output.mkdir()
            outside = root / "outside.toml"
            try:
                (output / "pyproject.toml").symlink_to(outside)
            except OSError as exc:
                self.skipTest(f"could not create symlink: {exc}")

            result = run_script(
                "scaffold",
                "--mode",
                "api",
                "--out",
                output,
            )

            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(outside.exists())

    @unittest.skipUnless(hasattr(os, "symlink"), "symlinks are unavailable")
    def test_force_does_not_overwrite_through_an_escaping_symlink(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            output = root / "output"
            output.mkdir()
            outside = root / "outside.toml"
            outside.write_text("DO_NOT_OVERWRITE = true\n", encoding="utf-8")
            try:
                (output / "pyproject.toml").symlink_to(outside)
            except OSError as exc:
                self.skipTest(f"could not create symlink: {exc}")

            result = run_script(
                "scaffold",
                "--mode",
                "api",
                "--out",
                output,
                "--force",
            )

            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(
                outside.read_text(encoding="utf-8"),
                "DO_NOT_OVERWRITE = true\n",
            )

    @unittest.skipUnless(hasattr(os, "symlink"), "symlinks are unavailable")
    def test_force_rejects_an_escaping_parent_directory_symlink(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            output = root / "output"
            outside = root / "outside"
            output.mkdir()
            outside.mkdir()
            try:
                (output / "src").symlink_to(outside, target_is_directory=True)
            except OSError as exc:
                self.skipTest(f"could not create symlink: {exc}")

            result = run_script(
                "scaffold",
                "--mode",
                "api",
                "--out",
                output,
                "--force",
            )

            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(list(outside.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
