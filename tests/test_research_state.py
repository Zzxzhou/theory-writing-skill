import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from validate_research_state import validate


class ResearchStateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = json.loads((ROOT / "assets/research-state.template.json").read_text())

    def test_template_is_valid(self):
        self.assertEqual(validate(self.base), [])

    def test_unearned_audit_is_rejected(self):
        state = copy.deepcopy(self.base)
        state["claims"][0]["epistemic_state"] = "audited"
        self.assertTrue(validate(state))

    def test_proof_without_evidence_is_rejected(self):
        state = copy.deepcopy(self.base)
        state["obligations"][0]["status"] = "proved_here"
        state["claims"][0]["epistemic_state"] = "proof_drafted"
        self.assertTrue(validate(state))

    def test_scope_changes_require_revision(self):
        new = copy.deepcopy(self.base)
        new["claims"][0]["statement"] = "A different assertion."
        self.assertTrue(any("revision" in x for x in validate(new, self.base)))

    def test_stress_test_requires_evidence(self):
        new = copy.deepcopy(self.base)
        new["claims"][0]["epistemic_state"] = "stress_tested"
        self.assertTrue(validate(new))

    def test_checked_counterexample(self):
        state = copy.deepcopy(self.base)
        state["evidence"].append({"id": "E1", "type": "counterexample", "claim_id": "T1", "claim_revision": 1,
                                  "locator": "notes/counterexample.md", "finding": "Same observables, distinct targets.",
                                  "assumptions_checked": True})
        state["claims"][0]["refutation_evidence_ids"] = ["E1"]
        state["claims"][0]["epistemic_state"] = "refuted"
        self.assertEqual(validate(state), [])


    def test_missing_scope_rejected(self):
        state = copy.deepcopy(self.base)
        del state["claims"][0]["scope_level"]
        self.assertTrue(any("scope_level" in x for x in validate(state)))

    def test_model_completion_requires_instantiation(self):
        state = copy.deepcopy(self.base)
        state["claims"][0]["workflow_state"] = "complete"
        self.assertTrue(any("model instantiation" in x for x in validate(state)))

    def test_model_verification_requires_evidence(self):
        state = copy.deepcopy(self.base)
        state["claims"][0]["primitive_model_verification"]["status"] = "verified"
        self.assertTrue(any("model verification requires" in x for x in validate(state)))

    def test_changed_scope_requires_revision(self):
        state = copy.deepcopy(self.base)
        state["claims"][0]["scope_level"] = "high_level"
        self.assertTrue(any("revision" in x for x in validate(state, self.base)))

    def test_event_history_is_append_only(self):
        previous = copy.deepcopy(self.base)
        previous["events"] = [{"claim_id": "T1", "to_revision": 1, "to_state": "conjectured"}]
        self.assertTrue(any("append-only" in x for x in validate(self.base, previous)))


class DependencyTests(unittest.TestCase):
    def setUp(self):
        state = json.loads((ROOT / "assets/research-state.template.json").read_text())
        claim = state["claims"].pop()
        obligation = state["obligations"].pop()
        state["assumptions"][0]["statement"] = "X and Y are independent fair signs."
        state["assumptions"].append(dict(state["assumptions"][0], id="A2", statement="Z is bounded."))
        for cid, oid, deps, assumptions in [
            ("L1", "O1", [], ["A1"]), ("T1", "O2", ["O1"], []),
            ("C1", "O3", ["O2"], []), ("L2", "O4", [], ["A2"]),
        ]:
            eid = "proof-" + oid
            state["claims"].append(dict(claim, id=cid, assumption_ids=assumptions,
                                        obligation_ids=[oid], epistemic_state="proof_drafted"))
            state["obligations"].append(dict(obligation, id=oid, claim_id=cid, dependency_ids=deps,
                                             status="proved_here", evidence_ids=[eid]))
            state["evidence"].append(dict(id=eid, claim_id=cid, claim_revision=1,
                                          type="derivation", locator=oid, finding="Derivation for " + oid))
        self.assertEqual(validate(state), [])
        self.previous = state
        self.current = copy.deepcopy(state)

    def check_affected(self, expected):
        errors = validate(self.current, self.previous)
        actual = {msg.split(":")[0] for msg in errors if "without revision increment" in msg}
        self.assertEqual(actual, set(expected), errors)

    def test_same_id_assumption_change_propagates_only_to_consumers(self):
        self.current["assumptions"][0]["statement"] = "X and Y are exchangeable fair signs."
        self.check_affected(["L1", "T1", "C1"])
        for claim, obligation in zip(self.current["claims"][:3], self.current["obligations"]):
            claim.update(revision=2, epistemic_state="conditional")
            obligation.update(status="open", evidence_ids=[])
            self.current["events"].append(dict(claim_id=claim["id"], to_revision=2, to_state="conditional"))
        self.assertEqual(validate(self.current, self.previous), [])

    def test_obligation_edit_and_rewiring(self):
        self.current["obligations"][1]["statement"] = "A sharper bound"
        self.check_affected(["T1", "C1"])
        self.current = copy.deepcopy(self.previous)
        self.current["obligations"][1]["dependency_ids"] = ["O4"]
        self.check_affected(["T1", "C1"])

    def test_revision_requires_fresh_evidence_and_downstream_recheck(self):
        self.current["claims"][0].update(revision=2, audit={"claim_revision": 1})
        self.check_affected(["T1", "C1"])
        errors = validate(self.current, self.previous)
        self.assertIn("O1: missing current evidence", errors)
        self.assertIn("L1: stale audit", errors)
        self.current["evidence"][0]["claim_revision"] = 2
        self.assertTrue(any("preserve previous evidence" in e for e in validate(self.current, self.previous)))

    def test_reopened_step_blocks_discharge(self):
        self.current["obligations"][0]["status"] = "open"
        self.assertIn("O2: unresolved dependency O1", validate(self.current))
        self.check_affected(["L1", "T1", "C1"])

    def test_cycles_and_dangling_edges(self):
        self.current["obligations"][0]["dependency_ids"] = ["O3"]
        self.assertTrue(any("dependency cycle" in e for e in validate(self.current)))
        self.current["obligations"][0]["dependency_ids"] = ["O9"]
        self.assertIn("O1: unknown dependency O9", validate(self.current))

    def test_project_change_and_bookkeeping(self):
        self.current["assumptions"][0]["necessity"] = "under review"
        self.assertEqual(validate(self.current, self.previous), [])
        self.current["project"]["asymptotic_regime"] = "Number of hubs fixed"
        self.check_affected(["L1", "T1", "C1", "L2"])


if __name__ == "__main__":
    unittest.main()
