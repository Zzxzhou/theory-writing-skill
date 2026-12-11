# Count independent shocks before averaging spillovers

## Match

Network interference, shared neighbor, hub, overlapping neighborhoods, joint exposure, covariance, concentration, effective sample size. Use when exposure probabilities are bounded but many scores depend on the same assignment.

## Conditions

Take $n$ untreated focal leaves partitioned among $g$ hubs with fixed positive group sizes $m_1,\ldots,m_g$ summing to $n$. Hub treatments $Z_j$ are independent fair coins. Each leaf in group $j$ has a single neighbor, hub $j$, and its outcome equals $Z_j$. The spillover from treating its hub is one. Both exposure probabilities are $1/2$.

## Argument

The exposure-weighted contrast for a leaf is $2Z_j$ since its untreated-hub outcome is zero. Its expectation is one. Grouping identical terms by hub and using independence across hubs yields

$$
\operatorname{Var}\left(\frac{1}{n}\sum_{j=1}^g 2m_j Z_j\right)
=\frac{4}{n^2}\sum_{j=1}^g m_j^2\operatorname{Var}(Z_j)
=\sum_{j=1}^g\left(\frac{m_j}{n}\right)^2.
$$

## Evidence and outcome

With one hub per leaf the variance is $1/n$. With a single shared hub, the estimator is either zero or two, so its absolute error is one for every $n$. Both designs satisfy the same marginal positivity, bounded outcomes and exact exposure mapping. Unbiasedness survives the change.

## First failure

Two leaves under one hub have covariance one between their weighted scores. Counting them as independent discards every such covariance. Even independent treatment assignment to hubs permits this dependence.

## Repair

For this design, the sum of squared shares is bounded by the largest share times the sum of shares, which equals the largest share. If $\max_j m_j/n\to0$, Chebyshev gives consistency. Conversely the variance is at least the largest squared share. Since the absolute error is bounded by one, convergence in probability to zero would force its second moment to vanish. Thus this condition is necessary here as well. Equal groups give variance $1/g$.

## Replays

For another graph, write out the weighted score of each unit. For consistency of an unbiased average it suffices that the sum of all score covariances, including diagonal terms, is $o(n^2)$. Under independent assignment, disjoint assignment sets imply independent scores only when the full scores are functions of those separate sets. With a fixed treatment budget revisit even disjoint sets. Establish normality and variance estimation separately.
