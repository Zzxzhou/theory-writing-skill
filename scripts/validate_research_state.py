#!/usr/bin/env python3
"""Structural checks for theory-writing-skill research snapshots; not a proof checker."""
import argparse
from collections import defaultdict, deque
from graphlib import CycleError, TopologicalSorter
import json
from pathlib import Path

WORKFLOW = {"framing", "falsification", "derivation", "audit", "literature", "writing", "blocked", "complete"}
EPISTEMIC = {"conjectured", "stress_tested", "proof_in_progress", "conditional", "proof_drafted", "audited", "refuted", "superseded"}
CLOSED = {"proved_here": "derivation", "verified_source": "source_proof"}
TYPES = {"stress_test", "derivation", "source_proof", "counterexample", "review", "literature_comparison"}
SCOPE = {"fixed_dim", "deterministic", "diagnostic", "high_level", "primitive_model"}
MODEL_VERIFY = {"not_applicable", "open", "verified"}
DISCHARGED = set(CLOSED) | {"assumed_explicitly"}


def check_dependencies(claims, obligations):
    errors = []
    graph = TopologicalSorter()
    for oid, obligation in obligations.items():
        owner = claims.get(obligation.get("claim_id"))
        if owner is None:
            errors.append(oid + ": unknown claim")
        elif oid not in owner.get("obligation_ids", []):
            errors.append(oid + ": missing from owning claim")
        dependencies = obligation.get("dependency_ids", [])
        graph.add(oid, *dependencies)
        for dep in dependencies:
            if dep not in obligations:
                errors.append(oid + ": unknown dependency " + dep)
            elif obligation.get("status") in DISCHARGED and obligations[dep].get("status") not in DISCHARGED:
                errors.append(oid + ": unresolved dependency " + dep)
    try:
        graph.prepare()
    except CycleError as exc:
        errors.append("dependency cycle: " + " -> ".join(exc.args[1]))
    return errors


def revision_reasons(previous, state, claims, assumptions, obligations):
    """Find affected claim revisions, including indirect consumers of a changed lemma."""
    old_claims = {c["id"]: c for c in previous.get("claims", [])}
    old_assumptions = {a["id"]: a for a in previous.get("assumptions", [])}
    old_obligations = {o["id"]: o for o in previous.get("obligations", [])}
    reasons = {}
    consumers = defaultdict(set)
    for oid, obligation in obligations.items():
        owner = obligation.get("claim_id")
        for dep in obligation.get("dependency_ids", []):
            if dep in obligations and owner in claims:
                consumers[obligations[dep].get("claim_id")].add(owner)
        prior = old_obligations.get(oid)
        if prior is None or owner not in claims:
            continue
        fields = ("statement", "claim_id", "assumption_id", "dependency_ids")
        if any(obligation.get(k) != prior.get(k) for k in fields):
            reasons[owner] = "changed obligation " + oid
        elif prior.get("status") in DISCHARGED and obligation.get("status") not in DISCHARGED:
            reasons[owner] = "reopened obligation " + oid
        elif prior.get("status") in CLOSED and obligation.get("status") == "assumed_explicitly":
            reasons[owner] = "newly assumed obligation " + oid

    model_fields = ("primitive_model", "target", "asymptotic_regime")
    model_changed = any(state["project"].get(k) != previous.get("project", {}).get(k) for k in model_fields)
    for cid, claim in claims.items():
        if cid not in old_claims:
            continue
        prior = old_claims[cid]
        if model_changed:
            reasons[cid] = "changed project model, target or regime"
        fields = ("statement", "scope_level", "assumption_ids", "obligation_ids")
        if any(claim.get(k) != prior.get(k) for k in fields):
            reasons[cid] = "changed scope"
        for aid in claim.get("assumption_ids", []):
            old = old_assumptions.get(aid, {})
            new = assumptions.get(aid, {})
            if any(new.get(k) != old.get(k) for k in ("statement", "role")):
                reasons[cid] = "changed assumption " + aid

    # A manual revision also invalidates consumers. A claim is the unit of audit.
    revised = {
        cid for cid, claim in claims.items()
        if cid in old_claims and claim.get("revision") != old_claims[cid].get("revision")
    }
    queue = deque(sorted(revised | set(reasons)))
    visited = set(queue)
    while queue:
        source = queue.popleft()
        for target in sorted(consumers[source]):
            if target not in visited:
                reasons[target] = "depends on revised claim " + source
                visited.add(target)
                queue.append(target)
    return reasons


def validate(state, previous=None):
    errors = []
    def error(s): errors.append(s)
    if state.get("schema_version") != 1: error("schema_version must equal 1")
    for key in ("project", "claims", "assumptions", "obligations", "evidence", "events"):
        if key not in state: error("missing " + key)
    if errors: return errors
    def index(key):
        vals = state[key]
        ids = [x.get("id") for x in vals]
        if len(ids) != len(set(ids)): error("duplicate ids in " + key)
        return {x["id"]: x for x in vals}
    claims, assumptions, obligations, evidence = map(index, ("claims", "assumptions", "obligations", "evidence"))
    if state.get("active_claim_id") not in claims: error("active claim absent")
    errors.extend(check_dependencies(claims, obligations))
    def evidenced(cid, rev, eid, kind):
        e = evidence.get(eid)
        return e is not None and e.get("type") == kind and e.get("claim_id") == cid and e.get("claim_revision") == rev and bool(e.get("locator")) and bool(e.get("finding"))
    for c in claims.values():
        cid, rev = c["id"], c.get("revision")
        ep, wf = c.get("epistemic_state"), c.get("workflow_state")
        if not isinstance(rev, int) or rev < 1: error(cid + ": invalid revision")
        if ep not in EPISTEMIC or wf not in WORKFLOW: error(cid + ": unknown state")
        scope = c.get("scope_level")
        verification = c.get("primitive_model_verification") or {}
        verification_status = verification.get("status")
        if scope not in SCOPE: error(cid + ": unknown scope_level")
        if verification_status not in MODEL_VERIFY: error(cid + ": unknown model verification status")
        if scope in {"primitive_model", "high_level"} and verification_status == "not_applicable":
            error(cid + ": primitive-model applicability cannot be not_applicable")
        if scope in {"fixed_dim", "deterministic", "diagnostic"} and verification_status != "not_applicable":
            error(cid + ": limited-scope result must use not_applicable model verification")
        if verification_status == "verified" and not any(
            evidenced(cid, rev, eid, kind)
            for eid in verification.get("evidence_ids", [])
            for kind in ("derivation", "source_proof")
        ):
            error(cid + ": model verification requires located derivation or source evidence")
        if wf == "complete" and scope == "primitive_model" and verification_status != "verified":
            error(cid + ": completed primitive-model claim requires verified model instantiation")
        for a in c.get("assumption_ids", []):
            if a not in assumptions: error(cid + ": unknown assumption " + a)
        obs = [obligations[x] for x in c.get("obligation_ids", []) if x in obligations]
        if len(obs) != len(c.get("obligation_ids", [])): error(cid + ": missing obligation")
        for o in obs:
            if o.get("claim_id") != cid: error(cid + ": foreign obligation " + o["id"])
            st = o.get("status")
            if st in CLOSED:
                if not any(evidenced(cid, rev, x, CLOSED[st]) for x in o.get("evidence_ids", [])):
                    error(o["id"] + ": missing current evidence")
            elif st == "assumed_explicitly":
                if o.get("assumption_id") not in c.get("assumption_ids", []):
                    error(o["id"] + ": assumption not stated in claim")
            elif st not in {"open", "refuted"}: error(o["id"] + ": unknown status")
        closed = all(o.get("status") in DISCHARGED for o in obs)
        if ep == "stress_tested" and not any(evidenced(cid, rev, x, "stress_test") for x in c.get("stress_test_evidence_ids", [])):
            error(cid + ": stress test not documented")
        if ep == "proof_in_progress" and not any(evidenced(cid, rev, eid, "derivation") for eid in evidence):
            error(cid + ": no derivation evidence")
        if ep == "conditional" and not any(o.get("status") == "open" for o in obs):
            error(cid + ": conditional needs open obligation")
        if ep in {"proof_drafted", "audited"} and not closed:
            error(cid + ": proof obligations not closed")
        if ep == "refuted" and not any(evidenced(cid, rev, x, "counterexample") and evidence[x].get("assumptions_checked") is True for x in c.get("refutation_evidence_ids", [])):
            error(cid + ": refutation needs checked counterexample")
        if ep == "superseded" and c.get("supersedes") not in claims:
            error(cid + ": missing replacement link")
        audit = c.get("audit") or {}
        if audit and audit.get("claim_revision") != rev:
            error(cid + ": stale audit")
        if ep == "audited" or wf == "complete":
            if not (audit.get("claim_revision") == rev and audit.get("verdict") == "pass" and audit.get("independent") is True and audit.get("reviewer_provenance") in {"human", "separate_context_agent"} and evidenced(cid, rev, audit.get("evidence_id"), "review")):
                error(cid + ": current independent passing review required")
            if not closed: error(cid + ": cannot complete open proof")
        if wf == "complete" and ep != "audited": error(cid + ": complete requires audited")
        n = c.get("novelty", {})
        if n.get("status") == "verified" or (wf == "complete" and c.get("role") == "main_result"):
            if n.get("status") != "verified" or not any(evidenced(cid, rev, x, "literature_comparison") for x in n.get("evidence_ids", [])):
                error(cid + ": verified anchor comparison required")
        if not c.get("next_action") or not c["next_action"].get("success_criterion") or not c["next_action"].get("target_id"):
            error(cid + ": actionable next step required")
    if previous:
        old = {x["id"]: x for x in previous.get("claims", [])}
        reasons = revision_reasons(previous, state, claims, assumptions, obligations)
        new_events = state["events"][len(previous.get("events", [])):]
        transitions = {(e.get("claim_id"), e.get("to_revision"), e.get("to_state")) for e in new_events}
        for item in previous.get("evidence", []):
            if item != evidence.get(item["id"]):
                error(item["id"] + ": preserve previous evidence and append a new record")
        if len(state["events"]) < len(previous.get("events", [])) or state["events"][:len(previous.get("events", []))] != previous.get("events", []):
            error("events history must be append-only")
        for cid, c in claims.items():
            if cid not in old: continue
            prior = old[cid]
            if not isinstance(c.get("revision"), int):
                continue
            if cid in reasons and c["revision"] <= prior["revision"]:
                error(cid + ": " + reasons[cid] + " without revision increment. Recheck proof and audit")
            if c["revision"] < prior["revision"]: error(cid + ": revision regressed")
            if (c["revision"] != prior["revision"] or c["epistemic_state"] != prior["epistemic_state"]) and (cid, c["revision"], c["epistemic_state"]) not in transitions:
                error(cid + ": missing transition event")
    return errors

def main():
    p = argparse.ArgumentParser()
    p.add_argument("state", type=Path)
    p.add_argument("--previous", type=Path)
    args = p.parse_args()
    state = json.loads(args.state.read_text())
    previous = json.loads(args.previous.read_text()) if args.previous else None
    errors = validate(state, previous)
    for item in errors: print("ERROR:", item)
    if errors: raise SystemExit(1)
    print("State structure valid (not a mathematical proof).")

if __name__ == "__main__":
    main()
