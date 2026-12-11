import csv
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from check_exposures import inspect_design
from proof_paths import collection, record


FAILED = """# Neighbor identity
Status: failed

## Match
Anonymous neighbor exposure
## Conditions
Two independently assigned fair coins.
## Argument
Try to replace treating the first neighbor by treating any neighbor.
## Evidence and outcome
Outcome equals the first coin. The conditional contrast is 2/3 instead of 1.
## First failure
The two one-treated assignments have distinct outcomes.
## Repair
Compare assignments 10 and 00 directly. Each occurs with probability 1/4.
"""


class ProofPathTests(unittest.TestCase):
    def test_record_and_retrieve_across_projects(self):
        with tempfile.TemporaryDirectory() as temp:
            store = Path(temp) / "shared"
            store.mkdir()
            source = Path(temp) / "source"
            source.mkdir()
            target = Path(temp) / "target"
            target.mkdir()
            (source / "note.md").write_text(FAILED)
            script = [sys.executable, ROOT / "scripts/proof_paths.py", "--store", store]
            save = script + ["record", "exposure-weighting", "note.md"]
            path = subprocess.check_output(save, cwd=source, text=True).strip()
            self.assertEqual(subprocess.check_output(save, cwd=source, text=True).strip(), path)
            self.assertEqual(len(list(store.rglob("*.md"))), 1)
            hits = subprocess.check_output(
                script + ["search", "ANONYMOUS neighbor", "spillover"], cwd=target, text=True
            )
            self.assertIn(path, hits)
            self.assertIn("exposure-weighting.md", hits)
            self.assertEqual(Path(path).read_text(), FAILED)

    def test_distinct_attempts_coexist(self):
        with tempfile.TemporaryDirectory() as temp:
            first = record(Path(temp), "exposure", FAILED)
            second = record(Path(temp), "exposure", FAILED.replace("identity", "identity replay"))
            self.assertNotEqual(first, second)
            self.assertEqual(first.read_text(), FAILED)

    def test_missing_evidence_and_unfinished_repairs(self):
        with tempfile.TemporaryDirectory() as temp:
            for heading in ("## Evidence and outcome", "## First failure", "## Repair"):
                with self.assertRaises(ValueError):
                    record(Path(temp), "exposure", FAILED.replace(heading, ""))
            with self.assertRaisesRegex(ValueError, "Next test"):
                record(Path(temp), "exposure", FAILED.replace("Status: failed", "Status: partial"))
            self.assertFalse(list(Path(temp).rglob("*.md")))

    def test_writes_stay_in_personal_store(self):
        with self.assertRaises(ValueError):
            collection(ROOT / "references")
        with self.assertRaises(ValueError):
            record(None, "exposure", FAILED)
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaises(ValueError):
                record(Path(temp), "../outside", FAILED)


class NetworkTests(unittest.TestCase):
    def setUp(self):
        topic = (ROOT / "references/topics/network-interference.md").read_text()
        table = topic.split("```csv\n")[1].split("```")[0]
        self.rows = list(csv.DictReader(table.splitlines()))

    def test_generate_counterexample_and_repair(self):
        report = inspect_design(self.rows, ["any", "none"])
        self.assertIn("10 -> 1, 01 -> 0", "\n".join(report))
        self.assertEqual(report[-1], "Conditional contrast: 2/3")
        for row in self.rows:
            row["exposure"] = row["assignment"]
        report = inspect_design(self.rows, ["10", "00"])
        self.assertEqual(report[-1], "Conditional contrast: 1")
        self.assertNotIn("different outcomes", "\n".join(report))

    def test_fixed_budget_removes_support(self):
        for row in self.rows:
            row["probability"] = "1/2" if row["assignment"] in ("10", "01") else "0"
        report = inspect_design(self.rows, ["any", "none"])
        self.assertIn("none: zero support", report)
        self.assertNotIn("Conditional contrast", "\n".join(report))

    def test_incomplete_or_duplicate_assignment_table(self):
        with self.assertRaisesRegex(ValueError, "sum to one"):
            inspect_design(self.rows[:-1], ["any", "none"])
        with self.assertRaisesRegex(ValueError, "unique"):
            inspect_design(self.rows + self.rows, ["any", "none"])


if __name__ == "__main__":
    unittest.main()
