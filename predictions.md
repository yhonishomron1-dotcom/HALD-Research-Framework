# Resource-review experiment: predictions recorded before any Model B run
Not blind: written after seeing Model A results from earlier experiments.
Model A: failure-streak reviews. Model B: A plus reviews at 75%, 50%, 25% of starting resources.
All comparisons are paired by seed and averaged over the 16 conditions.

| H | Test | Counts against it |
|---|---|---|
| H1 | B-A in share of runs with at least one review > 0 (largely mechanical) | no increase |
| H2 | B-A in overextension < 0 | no fall, or a fall without more abandonment |
| H3 | Under B, abandonment at commitment 0.2 minus 0.8 > 0 | difference <= 0 |
| H4 | Under B, overextension at commitment 0.8 minus 0.2 > 0 | difference <= 0 |
| H5 | Persistence effect (0.8-0.2) on abandonment and overextension is smaller in size under B | same or larger |
| H6 | Report I under A, under B, and B-A; no direction predicted | (estimation only) |

# Judgement experiment: registered before running
Arm: Model B review triggers, with appraisal replaced by oracle values plus unbiased noise,
sd = 60 * (1 - J). Comparator: the existing Model B formula. J = 0, 0.33, 0.67, 1.
Oracle: true parameters and current best method; rollout policy never quits voluntarily;
U = target (if met) + resources. Commitment (0.2, 0.8) is not part of the oracle.
|V_C - V_A| <= 2 Monte Carlo standard errors counts as indifferent.
Primary contrasts: J=1 minus J=0 on a fixed set of review states.

| H | Prediction |
|---|---|
| J1 | Higher J reduces premature abandonment |
| J2 | Higher J reduces counterproductive continuation |
| J3 | Higher J reduces mean regret |
| J4 | Better decisions do not necessarily raise goal attainment |
| J5 | Commitment moderates the J-abandonment relationship |

Noted in advance from the algebra: when the oracle favours quitting by less than the
commitment bond, an accurate agent always continues while a noisy one sometimes quits.
So J2 and J3 may fail at high commitment. J1 is largely built into the noisy-oracle design.
