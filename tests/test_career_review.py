import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCOPE = ROOT / "skills/career-agent-scope/scripts/audit_scope.py"
PREVIEW = ROOT / "skills/career-agent-action-preview/scripts/preview_actions.py"
FIXTURE = ROOT / "examples/career-review.json"


class CareerReviewTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(FIXTURE.read_text(encoding="utf-8"))

    def run_cli(self, script, raw=None):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "input.json"
            path.write_bytes(raw if raw is not None else json.dumps(self.data).encode())
            return subprocess.run([sys.executable, "-B", str(script), str(path)], capture_output=True)

    def output(self, script=PREVIEW):
        result = self.run_cli(script)
        self.assertEqual(result.returncode, 0, result.stderr.decode())
        self.assertEqual(result.stderr, b"")
        return result.stdout.decode()

    def row(self, proposal="P-01"):
        return next(line for line in self.output().splitlines() if line.startswith(f"| `{proposal}` |"))

    def assert_rejected(self, raw=None):
        for script in (SCOPE, PREVIEW):
            with self.subTest(script=script.name):
                result = self.run_cli(script, raw)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, b"")
                self.assertIn(b"Error:", result.stderr)
                self.assertNotIn(b"Traceback", result.stderr)

    def test_exact_worked_examples(self):
        for script, expected in ((SCOPE, "scope-audit.md"), (PREVIEW, "action-preview.md")):
            self.assertEqual(self.output(script).encode(), (ROOT / "examples" / expected).read_bytes())

    def test_job_stop_overrides_valid_approval(self):
        self.assertIn("Stopped | This job has a recorded stop.", self.row("P-03"))
        self.data["policy"]["stopped_jobs"] = []
        self.assertIn("Eligible for manual review", self.row("P-03"))

    def test_global_stop_overrides_unknowns_and_expiry(self):
        self.data["as_of"] = "2026-12-11T00:00:00Z"
        self.data["policy"].update(stop_all=True, stopped_jobs=None, owner_id=None)
        self.assertIn("4 stopped · 0 held · 0 eligible", self.output())

    def test_known_job_stop_overrides_unknown_global_stop(self):
        self.data["policy"]["stop_all"] = None
        self.assertIn("Stopped | This job has a recorded stop.", self.row("P-03"))
        self.assertIn("Held | Stop status is incomplete.", self.row())

    def test_policy_start_is_inclusive_and_expiry_is_exclusive(self):
        policy = self.data["policy"]
        policy["valid_from"] = self.data["as_of"]
        self.assertIn("Eligible for manual review", self.row())
        policy["valid_from"] = "2026-12-09T15:00:01Z"
        self.assertIn("not started", self.row())
        policy["valid_from"] = "2026-12-08T09:00:00Z"
        policy["expires_at"] = self.data["as_of"]
        self.assertIn("expired", self.row())

    def test_approval_start_is_inclusive_and_expiry_is_exclusive(self):
        approval = self.data["approvals"][0]
        approval["approved_at"] = self.data["as_of"]
        self.assertIn("Eligible for manual review", self.row())
        approval["approved_at"] = "2026-12-09T15:00:01Z"
        self.assertIn("dated after", self.row())
        approval["approved_at"] = "2026-12-09T12:00:00Z"
        approval["expires_at"] = self.data["as_of"]
        self.assertIn("Approval has expired", self.row())

    def test_approval_binds_to_exact_owner_case(self):
        self.data["approvals"][0]["owner_id"] = "owner-demo"
        self.assertIn("Approval owner does not match", self.row())
        self.assertIn("2 by policy owner · 1 by another owner", self.output(SCOPE))

    def test_approval_binds_to_kind_job_and_revision(self):
        approval = self.data["approvals"][0]
        for field, foreign in (("kind", "review_draft"), ("job_id", "CEDAR-SUPPORT"), ("revision", "V2")):
            with self.subTest(field=field):
                previous = approval[field]
                approval[field] = foreign
                self.assertIn("Approval kind, job or revision does not match", self.row())
                approval[field] = previous

    def test_grant_binds_to_exact_pair(self):
        self.data["policy"]["grants"] = [{"kind": "review_draft", "job_id": "BIRCH-OPS"},
                                          {"kind": "compare_posting", "job_id": "MAPLE-DESK"}]
        self.assertIn("No exact grant", self.row())

    def test_unknowns_distinct_from_known_empty_scope(self):
        policy = self.data["policy"]
        policy["grants"] = None
        self.assertIn("Policy grants are unrecorded", self.row())
        self.assertIn("Exact grants: Unrecorded", self.output(SCOPE))
        policy["grants"] = []
        self.assertIn("No exact grant", self.row())
        policy["owner_id"] = None
        self.assertIn("Policy owner is unrecorded", self.row())
        self.assertIn("Owner breakdown: Unrecorded owner", self.output(SCOPE))
        self.data["proposals"][0]["revision"] = None
        self.assertIn("Proposal job or revision is unrecorded", self.row())

    def test_orphan_approval_cannot_apply_to_other_proposal(self):
        self.data["approvals"][0]["proposal_id"] = "OTHER"
        self.assertIn("No approval for this proposal", self.row())
        self.assertIn("Approvals without a supplied proposal: `OTHER`", self.output(SCOPE))

    def test_duplicates_are_rejected(self):
        for records in (self.data["policy"]["grants"], self.data["policy"]["stopped_jobs"],
                        self.data["approvals"], self.data["proposals"]):
            records.append(records[0])
            self.assert_rejected()
            records.pop()

    def test_strict_kinds_are_case_sensitive(self):
        for kind in ("Compare_posting", "submit_application", ["compare_posting"]):
            self.data["proposals"][0]["kind"] = kind
            self.assert_rejected()

    def test_genuine_utc_dates_and_nondegenerate_windows(self):
        for time in ("2026-12-09T15:00:00+00:00", "2026-02-29T15:00:00Z", "2026-12-09T15:00:60Z"):
            self.data["as_of"] = time
            self.assert_rejected()
        self.data["as_of"] = "2026-12-09T15:00:00Z"
        self.data["approvals"][0]["expires_at"] = self.data["approvals"][0]["approved_at"]
        self.assert_rejected()

    def test_clean_json_and_schema_errors(self):
        for raw in (b"\xff", b"{", b'{"key": 1, "key": 2}', b'{"key": NaN}'):
            self.assert_rejected(raw)
        self.data["policy"]["stop_all"] = 1
        self.assert_rejected()

    def test_portable_helpers_are_identical(self):
        self.assertEqual((SCOPE.parent / "career_policy.py").read_bytes(), (PREVIEW.parent / "career_policy.py").read_bytes())


if __name__ == "__main__":
    unittest.main()
