# Causal inference under network interference

Use for spillovers, peer treatment, exposure mappings, randomization inference and dependence across network units. The pilot covers design-based inference on a fixed pre-treatment graph. For observational assignment, an estimated graph or a post-treatment network, identify what is observed and justify the assignment or graph model before applying these paths.

## Define the question

1. State the focal population and graph, including edge direction, isolates and whether treatment is assigned to individuals or groups. Write the assignment vector $Z$, its joint law and the potential outcomes $Y_i(z)$. Identify what is fixed and what varies across repetitions.
2. Name both interventions. For a direct effect, specify what happens to neighbors when own treatment changes. For a spillover, fix own treatment and specify which neighbors change or how their assignments are drawn. A policy contrast averages over the two policy laws. An exposure contrast averages over assignments conditional on each exposure under a stated design.
3. If using a summary $D_i=d_i(Z)$, check whether two assignments with the same summary must give the same outcome. If they can differ, derive the conditional mixture and compare it with the requested intervention. A local exposure definition alone places no bound on distant outcome effects.
4. Compute exposure probabilities under the actual design. Inspect joint probabilities for pairwise terms and the dependence of the weighted outcomes. State the sequence of networks and the independent sources of variation before selecting a rate or a variance estimator.

## Choose and challenge a path

| Question | First test | Worked path |
| --- | --- | --- |
| Can the observed exposures identify the requested contrast? | Change which of two neighbors receives treatment, keeping their count fixed. | [Exposure weighting and coarsening](../proof-paths/exposure-weighting.md) |
| Can weighting recover both arms? | Treat exactly one endpoint of an edge. Enumerate the support. | [An unsupported spillover](../proof-paths/exposure-weighting.md#support-on-an-edge) |
| Does averaging reduce error? | Replace disjoint neighborhoods with one shared hub. | [Shared shocks and concentration](../proof-paths/network-dependence.md) |
| Can nuisance estimates be trained on other nodes? | Trace assignments and outcome information shared across the split. | [Conditioning on training](../proof-paths/conditioning-on-training-sample.md) |

If exposure is local but outcomes depend on distant assignments, try truncating the outcome at graph distance $r$. Bound the truncation error at the target scale and account for growing, overlapping neighborhoods in the truncated statistic. A consistency bound alone leaves the central limit theorem and feasible uncertainty quantification open. For an explicit resampling condition, see [Leung, Assumption 4](https://arxiv.org/pdf/1911.07085#page=8).

## Generate a finite witness

For one focal unit, enumerate the full assignment support under a proposed design. Use one CSV row per assignment with an exact probability and a **hypothetical potential outcome**. This exercise needs a specified schedule of outcomes. The following table describes two fair, independently assigned neighbors. Only the first neighbor affects the outcome.

```csv
assignment,probability,exposure,outcome
00,1/4,none,0
10,1/4,any,1
01,1/4,any,0
11,1/4,any,1
```

Save as `design.csv` in the project. Run `python3 SKILL/scripts/check_exposures.py design.csv any none`, replacing `SKILL` with the installed skill directory. It finds inconsistent outcomes at `10` and `01` and returns the conditional contrast $2/3$. Change the exposure column to the full assignment and run with `10 00` to recover $1$. Giving `10` and `01` probability $1/2$ each and the others zero removes support for `00`. The tool omits a contrast if either arm is absent. A witness applies to the specified schedule. Check the desired claim and assumptions before recording a refutation.

## Track the pilot

For a persistent project, put the design and support assumptions under separate IDs. One possible chain has `O1` compute support, `O2` derive the weighted expectation using `O1`, and `O3` establish convergence to that expectation using a covariance calculation. A claim of consistency for the target needs both `O2` and `O3`. Replacing independent assignments with a fixed treatment budget requires revisiting both calculations. Record the first failed implication and the smallest justified repair in [proof path memory](../proof-path-memory.md).
