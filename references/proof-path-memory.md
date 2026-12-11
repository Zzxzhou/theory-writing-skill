# Proof Path Memory

Use this workflow for a substantive mathematical problem whose proof may reuse or teach a technique. Routine calculations, formatting edits, and prose edits can proceed without a lookup or write. The project state tracks a particular claim and its evidence. A proof path records a mathematical mechanism and the conditions under which it can be tried elsewhere.

## Find the collection

Read the shared collection at the path specified by the user or in the applicable workspace instructions. A personal installation can provide its default in `proof-path-store.local` beside `SKILL.md`, with one absolute directory path on a line. Keep that setting and the writable collection out of the distributed skill. Search `references/proof-paths/` alongside the shared collection. The [training-sample conditioning path](proof-paths/conditioning-on-training-sample.md) is a worked example. Each path is one Markdown file named for its mechanism.

If a shared collection is unavailable or not writable in the current session, use the built-in paths and any existing project notes. Record new evidence in the authorized project notes when useful, or include a concise candidate path in the handoff. Continue the mathematics using the information available.

Use the installed script from any project. Replace `SKILL` below with the absolute path of this skill. For a personal installation, create a private directory outside the skill and put its absolute path in `proof-path-store.local`. An explicit `--store /absolute/path` before the command overrides the setting. The search reads Markdown recursively and ranks by the number of matching phrases. Also check the project's own notes for the exact notation and prior obligations.

```bash
python3 SKILL/scripts/proof_paths.py search "network interference" "joint exposure" "shared neighbor"
```

## Retrieve and try

1. Identify the primitive object, the conclusion and scale, and the step that needs a technique. Search by mathematical mechanism or obstruction as well as topic. For example, search filenames and note text for "conditional variance", "held-out clusters", or "own observation" when the issue is the dependence of a fitted score on the evaluation data.
2. Read the closest matches, including failed variants. For each plausible path, map its objects to the current problem and check the assumptions that license its first substantive step. Check the sampling unit, conditioning information, quantifiers, and target scale where they matter. Recover the exact starting identity from the current problem and check the consequential steps under its own assumptions.
3. If the path stalls, identify the first unsupported implication. Try a boundary case, a counterexample, or an alternate route that addresses that step. Keep any assumptions required for a repair explicit. A reusable path supplies a candidate argument whose current hypotheses and conclusion still need verification.

## Generate a counterexample and test a repair

1. Write down the exact implication at risk. Pick a control where it holds. Change one feature such as dependence, support, fold count or a quantifier. Keep the target and scale fixed. To test a weakening, check the candidate against the **weakened** claim and label the original scope separately.
2. Start small. Enumerate assignments on an edge, use a shared shock to defeat averaging, or concentrate a fitted score on the observed sample. For asymptotic claims construct a sequence and compute a nonvanishing error or tail probability. A finite simulation alone is diagnostic.
3. Verify every remaining assumption, the first invalid transition, and whether the conclusion itself fails. If only the proof breaks, record a partial path. If the conclusion fails, give the witness and try a replacement inequality, extra condition or explicit change of target. Prove the repair at its stated scope or mark it open.
4. On replay, check the proposed repair on the original witness and a new near case. See the [growing-fold example](proof-paths/conditioning-on-training-sample.md) and [network examples](topics/network-interference.md).

## Record a reusable outcome

After checking a material attempt, add a replay under the closest mechanism or start a new one in the personal collection. Save the shortest account from which a future reader could reproduce the key transition or diagnose its failure. Reference earlier attempts when new evidence changes their scope. Keep a failed variant alongside a repaired variant when the failure explains why a condition matters. Keep built-in files read-only during ordinary research.

Use the following fields as needed:

- **Match** — the primitive object, target, and structural cue for retrieving the path.
- **Conditions** — the assumptions and scale used at the decisive step.
- **Argument** — the exact starting identity or operation and the transitions that move the proof forward.
- **Evidence and outcome** — the status and the supporting derivation, primary source and precise locator, or checked counterexample. A `verified` path has a justified argument at its stated scope. A `partial` path identifies the exact missing implication. A `failed` variant identifies the invalid step and the setting or counterexample that establishes the failure.
- **Replays** — a brief record when a later problem confirms a new use, changes an applicability condition, or exposes a new failure. Give the differing assumption and its mathematical consequence.

Keep the cross-project record at the level of general methods and releasable examples. Store manuscript-specific evidence in the project's own notes and, if already in use, its research-state workflow. Apply the usual source checks before attributing an argument. An example verifies only what it actually establishes, and any broader scope requires its own argument.

For a material new result, distill a portable Markdown note in the working project or a temporary file. Review it for private content before recording. Use a title (`# ...`), one line `Status: verified`, `Status: partial` or `Status: failed`, and nonempty `## Match`, `## Conditions`, `## Argument` and `## Evidence and outcome` sections. A failed variant also needs `## First failure` and `## Repair` (state the open gap if unresolved). A partial path needs `## Next test`. In a replay, identify the prior note, changed condition, and scope of the new finding. Use the same mechanism name for related attempts.

```bash
python3 SKILL/scripts/proof_paths.py record exposure-weighting /path/to/checked-note.md
python3 SKILL/scripts/proof_paths.py search "exposure weighting" "spillover"
```

The script saves each distinct note under the mechanism name and returns its path. Identical retries reuse the same file. Search retrieves earlier failures alongside repairs. Compare their scopes before applying them. The script checks structure only. Record the returned location in the project handoff, or report a pending write if saving failed.
