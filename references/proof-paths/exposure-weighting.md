# Exposure weighting under network interference

## Match

Causal inference, spillover, direct effect, exposure mapping, positivity, joint exposure, Horvitz–Thompson weighting, design-dependent estimands. Use when an exposure summary groups several assignments.

## Conditions

Fix a graph, $n$ focal units, finite potential outcomes and a randomized assignment vector $Z$ of known law. Observe $Y_i=Y_i(Z)$ and $D_i=d_i(Z)$. For every focal unit and each exposure $d$ in the contrast, require $\pi_i(d)=\Pr(D_i=d)>0$.

## Argument

Under the assignment law, summing over assignments that realize the exposure gives

$$
\mathbb E\left[\frac{\mathbf 1\{D_i=d\}Y_i}{\pi_i(d)}\right]
=\sum_{z:\,d_i(z)=d}Y_i(z)\frac{\Pr(Z=z)}{\pi_i(d)}
=\mathbb E[Y_i(Z)\mid D_i=d].
$$

Averaging these terms over focal units and subtracting the second exposure mean yields an unbiased estimator of the average conditional contrast by linearity. This step allows dependence between units. If $Y_i(z)$ is constant on each relevant exposure class, that constant equals the corresponding conditional mean. For a different intervention, compare its weights on assignments with those in the sum.

## Evidence and outcome

The identity establishes the finite-design mean. For the total and its proof see [Aronow and Samii, Proposition 8.1 and Appendix A.8](https://arxiv.org/pdf/1305.6156#page=36). For specification error relative to a conditional mean see [Sävje, Definition 2](https://arxiv.org/pdf/2103.06471#page=9).

## First failure

Fix an untreated focal node with neighbors $a,b$ assigned independently with probability $1/2$. Let $D_i=\mathbf 1\{Z_a+Z_b>0\}$ and $Y_i(z)=z_a$. The assignments $(1,0)$ and $(0,1)$ give equal exposure and different outcomes. Given exposure one, the three configurations $(1,0),(0,1),(1,1)$ are equally likely, with outcomes $1,0,1$. Exposure zero has outcome zero. The expected exposure contrast is $2/3$, whereas treating $a$ alone versus neither gives $1$. The first failure is replacing the conditional mixture by a specific intervention outcome.

## Repair

Keep the intervention fixed. Refine the exposure to $(Z_a,Z_b)$ and compare $(1,0)$ with $(0,0)$. Both have probability $1/4$. The same identity now yields $1-0=1$. If using the coarse mapping instead, report the design-dependent contrast explicitly as a changed target.

## Support on an edge

Randomly treat exactly one endpoint of a single edge with equal probabilities. For an untreated focal endpoint, compare a treated neighbor with an untreated neighbor. The joint exposure (own untreated, neighbor untreated) has probability zero. Two outcome schedules that agree on both supported assignments and differ only at $(0,0)$ give identical observables and distinct spillovers. No change of weights recovers the missing outcome over this unrestricted class. Independent fair assignment would give both target cells probability $1/4$ in a redesigned experiment. For the original data the target remains unidentified absent further restrictions.
