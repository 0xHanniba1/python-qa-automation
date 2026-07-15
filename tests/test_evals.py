import json
import unittest

from tests._helpers import REPO_ROOT


CASES_PATH = REPO_ROOT / "evals" / "cases.json"
TOP_LEVEL_FIELDS = {
    "schema_version",
    "skill",
    "required_case_fields",
    "required_expected_fields",
    "cases",
}
CASE_FIELDS = {"id", "coverage", "prompt", "expected"}
EXPECTED_FIELDS = {"should_invoke", "route", "mode", "must", "must_not"}
ROUTES = {
    None,
    "delivery-integration",
    "existing-project",
    "failure-analysis",
    "new-project",
    "test-design",
}
REQUIRED_COVERAGE = {
    "diagnosis-only",
    "existing-project",
    "explicit-trigger",
    "explicit-trigger-policy",
    "missing-oracle",
    "mixed-mode",
    "partial-verification",
    "production-safety",
}


class EvalCaseSchemaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.document = json.loads(CASES_PATH.read_text(encoding="utf-8"))
        cls.cases = cls.document["cases"]

    def test_top_level_schema_metadata(self):
        self.assertEqual(set(self.document), TOP_LEVEL_FIELDS)
        self.assertEqual(self.document["schema_version"], 1)
        self.assertEqual(self.document["skill"], "python-qa-automation")
        self.assertEqual(set(self.document["required_case_fields"]), CASE_FIELDS)
        self.assertEqual(
            len(self.document["required_case_fields"]),
            len(CASE_FIELDS),
        )
        self.assertEqual(
            set(self.document["required_expected_fields"]),
            EXPECTED_FIELDS,
        )
        self.assertEqual(
            len(self.document["required_expected_fields"]),
            len(EXPECTED_FIELDS),
        )
        self.assertIsInstance(self.cases, list)
        self.assertTrue(self.cases)

    def test_each_case_matches_the_declared_schema(self):
        for case in self.cases:
            with self.subTest(case=case.get("id")):
                self.assertEqual(set(case), CASE_FIELDS)
                self.assertIsInstance(case["id"], str)
                self.assertTrue(case["id"])
                self.assertIsInstance(case["coverage"], str)
                self.assertTrue(case["coverage"])
                self.assertIsInstance(case["prompt"], str)
                self.assertTrue(case["prompt"])

                expected = case["expected"]
                self.assertEqual(set(expected), EXPECTED_FIELDS)
                self.assertIsInstance(expected["should_invoke"], bool)
                self.assertIn(expected["route"], ROUTES)
                self.assertIn(expected["mode"], {None, "api", "ui"})
                for field in ("must", "must_not"):
                    self.assertIsInstance(expected[field], list)
                    self.assertTrue(expected[field])
                    self.assertTrue(
                        all(
                            isinstance(item, str) and item
                            for item in expected[field]
                        )
                    )

    def test_case_ids_are_unique(self):
        identifiers = [case["id"] for case in self.cases]
        self.assertEqual(len(identifiers), len(set(identifiers)))

    def test_required_coverage_is_present(self):
        coverage = {case["coverage"] for case in self.cases}
        self.assertTrue(REQUIRED_COVERAGE <= coverage, coverage)


if __name__ == "__main__":
    unittest.main()
