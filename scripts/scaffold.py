#!/usr/bin/env python3
"""Scaffold small Python API or UI automation projects."""

import argparse
import keyword
import re
import textwrap
from pathlib import Path


def normalize_package(name):
    value = re.sub(r"[^a-zA-Z0-9_]+", "_", name.strip().lower()).strip("_")
    if not value:
        value = "qa_automation"
    if value[0].isdigit() or keyword.iskeyword(value):
        value = "qa_" + value
    return value


def check_conflicts(out, files, force):
    if force:
        return
    conflicts = [str(out / relative) for relative in files if (out / relative).exists()]
    if conflicts:
        joined = "\n".join(conflicts)
        raise SystemExit(f"refusing to overwrite existing files:\n{joined}")


def write_file(path, content, force):
    if path.exists() and not force:
        raise SystemExit(f"refusing to overwrite existing file: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(textwrap.dedent(content).lstrip("\n"), encoding="utf-8")


def api_files(package):
    return {
        "pyproject.toml": f"""
            [build-system]
            requires = ["setuptools>=68"]
            build-backend = "setuptools.build_meta"

            [project]
            name = "{package.replace('_', '-')}"
            version = "0.1.0"
            requires-python = ">=3.11"
            dependencies = [
                "pytest>=8",
                "requests>=2.32",
            ]

            [tool.setuptools.packages.find]
            where = ["src"]

            [tool.pytest.ini_options]
            testpaths = ["tests"]
            addopts = "-ra"
        """,
        ".env.example": """
            API_BASE_URL=http://127.0.0.1:8000
            API_TOKEN=
        """,
        ".gitignore": """
            .env
            .env.*
            !.env.example
            .venv/
            venv/
            __pycache__/
            *.pyc
            .pytest_cache/
            .ruff_cache/
            .mypy_cache/
        """,
        f"src/{package}/__init__.py": """
            __all__ = ["ApiClient"]

            from .api_client import ApiClient
        """,
        f"src/{package}/api_client.py": """
            import requests


            class ApiClient:
                def __init__(self, base_url, token=None):
                    self.base_url = base_url.rstrip("/")
                    self.session = requests.Session()
                    if token:
                        self.session.headers.update({"Authorization": f"Bearer {token}"})

                def request(self, method, path, **kwargs):
                    url = f"{self.base_url}/{path.lstrip('/')}"
                    kwargs.setdefault("timeout", 15)
                    return self.session.request(method, url, **kwargs)

                def get(self, path, **kwargs):
                    return self.request("GET", path, **kwargs)

                def post(self, path, **kwargs):
                    return self.request("POST", path, **kwargs)

                def put(self, path, **kwargs):
                    return self.request("PUT", path, **kwargs)

                def delete(self, path, **kwargs):
                    return self.request("DELETE", path, **kwargs)
        """,
        "tests/conftest.py": f"""
            import os

            import pytest

            from {package} import ApiClient


            @pytest.fixture(scope="session")
            def api_base_url():
                value = os.getenv("API_BASE_URL")
                if not value:
                    pytest.skip("API_BASE_URL is not set")
                return value


            @pytest.fixture(scope="session")
            def api_token():
                return os.getenv("API_TOKEN")


            @pytest.fixture(scope="session")
            def api_client(api_base_url, api_token):
                return ApiClient(api_base_url, token=api_token)
        """,
        "tests/api/test_health.py": """
            def test_health_endpoint(api_client):
                response = api_client.get("/health")

                assert response.status_code == 200
        """,
    }


def ui_files(package):
    return {
        "pyproject.toml": f"""
            [build-system]
            requires = ["setuptools>=68"]
            build-backend = "setuptools.build_meta"

            [project]
            name = "{package.replace('_', '-')}"
            version = "0.1.0"
            requires-python = ">=3.11"
            dependencies = [
                "pytest>=8",
                "pytest-playwright>=0.7",
            ]

            [tool.pytest.ini_options]
            testpaths = ["tests"]
            addopts = [
                "-ra",
                "--tracing", "retain-on-failure",
                "--video", "retain-on-failure",
                "--screenshot", "only-on-failure",
            ]
        """,
        ".env.example": """
            WEB_BASE_URL=http://127.0.0.1:8000
            WEB_SMOKE_TEXT=
            WEB_USERNAME=
            WEB_PASSWORD=
        """,
        ".gitignore": """
            .env
            .env.*
            !.env.example
            .venv/
            venv/
            __pycache__/
            *.pyc
            .pytest_cache/
            .ruff_cache/
            .mypy_cache/
            test-results/
            playwright-report/
        """,
        "pages/__init__.py": """
        """,
        "pages/home_page.py": """
            from playwright.sync_api import expect


            class HomePage:
                def __init__(self, page):
                    self.page = page

                def goto(self, base_url):
                    self.page.goto(base_url)

                def assert_has_business_signal(self, text):
                    expect(self.page.get_by_text(text)).to_be_visible()
        """,
        "tests/conftest.py": """
            import os

            import pytest


            @pytest.fixture(scope="session")
            def web_base_url():
                value = os.getenv("WEB_BASE_URL")
                if not value:
                    pytest.skip("WEB_BASE_URL is not set")
                return value


            @pytest.fixture(scope="session")
            def web_smoke_text():
                value = os.getenv("WEB_SMOKE_TEXT")
                if not value:
                    pytest.skip("WEB_SMOKE_TEXT is not set")
                return value
        """,
        "tests/e2e/test_smoke.py": """
            from pages.home_page import HomePage


            def test_home_page_loads(page, web_base_url, web_smoke_text):
                home = HomePage(page)

                home.goto(web_base_url)
                home.assert_has_business_signal(web_smoke_text)
        """,
    }


def main():
    parser = argparse.ArgumentParser(description="Scaffold a Python QA automation project.")
    parser.add_argument("--mode", choices=["api", "ui"], required=True)
    parser.add_argument("--out", required=True, help="Output directory")
    parser.add_argument("--project-name", default="qa-automation")
    parser.add_argument("--force", action="store_true", help="Overwrite existing generated files")
    args = parser.parse_args()

    out = Path(args.out).expanduser().resolve()
    package = normalize_package(args.project_name)
    files = api_files(package) if args.mode == "api" else ui_files(package)

    out.mkdir(parents=True, exist_ok=True)
    check_conflicts(out, files, args.force)
    for relative, content in files.items():
        write_file(out / relative, content, args.force)

    print(f"created {args.mode} automation project at {out}")
    print(f"package name: {package}")
    print("next: python -m pip install -e . && python -m pytest --collect-only")


if __name__ == "__main__":
    main()
