import datetime as dt
import json
import subprocess
import sys
import unittest
from pathlib import Path
from governance import report, risk_level, validate

ROOT = Path(__file__).resolve().parents[1]
DATE = dt.date(2026, 12, 29)

def read(name):
    return json.loads((ROOT / "examples" / name).read_text())

class GovernanceTests(unittest.TestCase):
    def test_open_high_blocks(self):
        r = report(read("risk-register.json"), DATE)
        self.assertEqual(r["release_gate"], "review-required")
        self.assertEqual(r["level_counts"]["high"], 1)

    def test_cleared_register(self):
        r = report(read("risk-register-cleared.json"), DATE)
        self.assertEqual(r["release_gate"], "register-checks-passed")

    def test_accepted_risk_requires_independent_approval(self):
        data = read("risk-register-cleared.json")
        data[0]["status"] = "accepted"
        data[0]["approver"] = data[0]["owner"]
        self.assertRaises(ValueError, validate, data)

    def test_malformed_score_and_duplicate(self):
        data = read("risk-register.json")
        data[0]["impact"] = True
        self.assertRaises(ValueError, validate, data)
        data = read("risk-register.json")
        data.append(data[0])
        self.assertRaises(ValueError, validate, data)

    def test_missing_evidence_and_overdue_review(self):
        data = read("risk-register-cleared.json")
        data[0]["evidence"] = []
        self.assertRaises(ValueError, validate, data)
        data = read("risk-register-cleared.json")
        data[0]["review_date"] = "2026-12-28"
        self.assertEqual(report(data, DATE)["release_gate"], "review-required")

    def test_levels(self):
        self.assertEqual([risk_level(x) for x in [1, 6, 12, 20]],
                         ["low", "medium", "high", "critical"])

    def test_cli(self):
        def invoke(file):
            return subprocess.run([sys.executable, str(ROOT / "governance.py"),
                                   str(ROOT / "examples" / file), "--as-of", DATE.isoformat()],
                                  capture_output=True, text=True)
        self.assertEqual(invoke("risk-register.json").returncode, 1)
        proc = invoke("risk-register-cleared.json")
        self.assertEqual(proc.returncode, 0)
        self.assertEqual(json.loads(proc.stdout)["risk_count"], 2)
