---
name: theory-writing-skill
description: Develop, stress-test, prove, audit, draft, revise, and organize mathematical research claims, theoretical prose, and LaTeX source in economics, econometrics, statistics, machine learning, and operations research. Use for standalone proofs, counterexamples, causal inference under network interference, reusable proof methods, theory papers, research notes, technical appendices, proof revisions, notation decisions, document architecture, or mathematical typesetting. Do not use for ordinary nontechnical prose or purely empirical reporting without mathematical exposition.
---

# Theory Writing

Write so that a technically prepared reader can locate the claim, understand its mechanism, and verify every substantive transition. Preserve mathematical correctness and local manuscript conventions over generic stylistic preferences.

## Route the task

For substantive proof search, counterexamples, method transfer, or assumption weakening, use [proof path memory](references/proof-path-memory.md). Search personal and built-in paths, replay the closest success and failure under the current assumptions, and record new checked outcomes. This applies to standalone problems as well as project research.

For causal inference under network interference, spillovers, or exposure mappings, use the [network interference topic](references/topics/network-interference.md) for mathematical work. Check the assignment design, estimand, support and dependence separately.

Load only the references needed for the request:

- For abstracts, introductions, theorem interpretation, section organization, or prose revision, read `references/prose-and-architecture.md`.
- For any theorem, lemma, derivation, optimization argument, or proof audit, including standalone requests in chat and proofs supplied by Pro, Codex, or another model, read `references/reader-verifiable-proofs.md` completely.
- For TeX creation or editing, read `references/latex-source-style.md` completely in addition to the substantive reference.
- When the user requests Dennis Shen's style, a style comparison, or an exemplar-based rewrite, read `references/style-exemplars.md`.
- When a manuscript provides local instructions or a private project profile, read those materials before applying the general defaults in this skill.

If the task spans multiple modes, load every applicable reference before editing.


## Research modes and persistent state

This skill also supports exploratory **theoretical research**, but do not activate its research workflow for language-only or formatting-only revisions.

- For a conjecture, new theorem, proof search, assumption weakening, proof refereeing, or theoretical novelty comparison, read `references/research-modes.md` and activate only the relevant modes: Conjecture Stress Testing, Proof Architecture & Search, Assumption Minimization, Independent Referee, and Literature & Novelty Audit.
- For long-running projects, multi-session derivations, or requests to track research progress, also read `references/research-workflow-state.md`. Keep each project's state file in that **project** (copy `assets/research-state.template.json`). Save the prior snapshot before editing and run `scripts/validate_research_state.py` with `--previous` on updates. Recheck all affected claims before relying on old evidence.
- A research mode does not override the derivation-first or source-provenance rules: for any proof, still read `references/reader-verifiable-proofs.md` completely; for any TeX edit, read `references/latex-source-style.md`.
- Workflow activity is distinct from mathematical status. Never label a claim audited solely because LaTeX compiles, an agent has produced a complete-looking proof, or a model reviewed its own work.
- When a result is blocked, preserve the strongest verified partial statement, exact missing obligation, and a testable next action. A failed proof search or counterexample can be a valuable research outcome.

## Establish context before writing

1. Read local instructions, manuscript guides, canonical examples, and the relevant Git diff when available.
2. Read the definitions, assumptions, theorem statement, preceding setup, following interpretation, and any proof that depends on the passage being edited.
3. Identify the document mode: submission manuscript, research note, technical note, early draft, lecture note, or appendix.
4. Determine whether the requested change is prose-only, formatting-only, exact author-supplied mathematics, or a substantive mathematical change.
5. Preserve established notation and placement unless the user or document structure authorizes a change.

For proof work, reread the surrounding context both before drafting and after completing the proof. Check that every object, condition, and claimed implication still matches the manuscript.

## Proof sources and explanation

For proof requests, first look for a relevant proof in classic anchor papers and prefer a verified, applicable source argument. Read the actual result and proof, identify the precise theorem or lemma and location, and check its assumptions against the current claim. A related citation or a model's attribution does not establish that a proof comes from that paper. Follow the source workflow in `references/reader-verifiable-proofs.md`.

Distinguish direct application of a source result, adaptation of its argument, and a derivation supplied here. If no applicable anchor proof has been verified, say so rather than attaching a familiar paper to an independent argument. For a derivation supplied here, default to a complete, step-by-step explanation: give the mechanism, show intermediate algebra, justify substantive transitions, and expose unresolved gaps. Apply the same standard when checking a proof supplied by Pro or Codex. A verified source argument may also need expansion for the reader.

## Non-negotiable rules

- Preserve assumptions, events, constants, signs, inequality directions, conditioning information, probability allocations, and theorem scope.
- Make proofs reader-verifiable. Display intermediate steps whenever a transition changes algebraic structure, invokes an assumption or definition, drops, bounds, or cancels a term, or changes an equality into an inequality, even if the individual operation is elementary. Do not hide such work behind “standard,” “straightforward,” “by calculation,” or “the result follows.”
- **Work derivation-first, even when the finished manuscript is theorem-first.** When constructing a result or transporting a method, do not begin from a desired theorem and backfill a high-level proof. Start from the primitive model equation, criterion, moment, or optimality condition; derive an exact decomposition; carry every term to the requested scale; and identify each unproved technical input. Only then package the verified chain as lemmas, a theorem, and corollaries. A roadmap or structural analogy may guide this work, but it cannot replace the derivation.
- Do not introduce notation casually. Add a symbol only when it reduces total reader burden or reveals a recurring structure.
- Treat proof placement as conditional. Move material to an appendix only after the document has entered an appendix-oriented mode or the user explicitly requests that split.
- In a note or an undecided draft, keep an existing inline proof inline unless there is a concrete reason to move it.
- Use direct, positive prose, but retain qualifications that define the mathematical claim or its boundary.
- Use external authors as structural exemplars only. Do not imitate distinctive wording or reproduce passages.
- Number a displayed equation or individual display row only when it is explicitly cross-referenced later in the manuscript. Use an unnumbered display otherwise. In a mixed multirow display, suppress numbering row by row for every unreferenced row.

## Revise and verify

- Make the smallest coherent edit that satisfies the request; preserve unrelated user changes.
- After mathematical edits, independently check each sign, factor, dimension, equality, inequality, and cancellation.
- After TeX edits, compile the requested target and inspect warnings, references, overfull boxes, and affected pages when the environment permits.
- After TeX edits, audit every actual numbered display row against later equation cross-references. Remove labels from rows whose numbers are suppressed, and verify that no unlabeled row receives an automatic number.
- Review the diff for accidental changes to notation, assumptions, theorem scope, labels, and proof placement.
- If a substantive issue cannot be resolved within scope, identify it explicitly instead of smoothing it over with prose.
