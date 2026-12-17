import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "markdown_table_audit",
    ROOT / "scripts" / "markdown_table_audit.py",
)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


class MarkdownTableAuditTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_valid_table(self):
        (self.root / "README.md").write_text(
            "| Name | Value |\n| --- | --- |\n| a | 1 |\n",
            encoding="utf-8",
        )
        report = MODULE.audit(self.root)
        self.assertEqual(report.tables_found, 1)
        self.assertEqual(report.issues, [])

    def test_row_column_mismatch(self):
        (self.root / "README.md").write_text(
            "| Name | Value |\n| --- | --- |\n| a | 1 | extra |\n",
            encoding="utf-8",
        )
        report = MODULE.audit(self.root)
        self.assertEqual(len(report.issues), 1)
        self.assertEqual(report.issues[0].code, "row-columns")

    def test_separator_mismatch_and_duplicate_header(self):
        (self.root / "README.md").write_text(
            "| Name | Name |\n| --- |\n| a | 1 |\n",
            encoding="utf-8",
        )
        report = MODULE.audit(self.root)
        codes = {issue.code for issue in report.issues}
        self.assertIn("separator-columns", codes)
        self.assertIn("duplicate-header", codes)

    def test_code_block_ignored(self):
        (self.root / "README.md").write_text(
            "```md\n| A | B |\n| --- |\n| 1 |\n```\n",
            encoding="utf-8",
        )
        report = MODULE.audit(self.root)
        self.assertEqual(report.tables_found, 0)
        self.assertEqual(report.issues, [])


if __name__ == "__main__":
    unittest.main()
