# Pre-registration: the 94 percent threshold

Written 12 December 2026, 18:50 EET. Committed before any 94 percent crossing has been extracted.

## What this document is

A held-out confirmation of the threshold dependence in the crossing analysis of
"One threshold cannot tell grokking from slow learning". The level chosen is 94 percent. No fit,
table, figure or number anywhere in this project has ever read a 94 percent crossing. It sits
between 90 and 95 percent, both of which have been used, so this is interpolation on a grid that
already brackets it.

## Prior test, disclosed

The 92 percent level was predicted at 13:29 EET today and measured at 18:46 EET today, and it hit:
g measured +0.067 with interval [+0.051, +0.086] against a predicted +0.0648 with interval
[+0.0332, +0.0963], and all five exponents landed inside their predicted intervals. That is
reported as a first pass, not as the confirmation, because its prediction was never committed
before the measurement was taken. This document exists to fix exactly that, and it is written
after the 92 measurement rather than pretending otherwise.

## Data and reader

2,148 task runs over 215 cells, the same sample used at every other threshold. For each run, the
crossing at a level is the first epoch at which validation accuracy reaches that level, read from
`trace.npz` as the first index where `val_acc >= level`, plus one. The ledger carries only the 98
and 99 percent crossings, so those two are the only levels with an independent check.

Guard: in the same pass that extracts the 94 percent crossings, the reader re-extracts 98 and 99
and must reproduce the ledger to at least 99 percent agreement. It reached 4,294 of 4,296, or 99.95
percent, in the 92 percent pass. If the guard falls below 99 percent in this pass, the test is not
scored and the failure is reported as the outcome.

## The prediction

Each exponent is regressed on the logit of the threshold level, unweighted least squares, fitted on
five of the six used levels: 70, 85, 90, 98 and 99 percent. The 95 percent level is dropped because
it is the nearest neighbour of the held-out level, a fixed rule applied before the result is seen.
logit(94) = 2.7505.

The interval is a prediction interval for a new measurement, not a confidence band for the trend.
It is the trend's prediction variance for a new point, s^2 (1 + 1/n + (x0 - xbar)^2 / Sxx) with
s^2 from the three-degree-of-freedom fit, plus an independent measurement variance taken from the
per-threshold reported half-widths divided by 1.96 and interpolated in logit between the 90 and 95
percent levels (weight 0.7405 on 95), scaled by t(0.975, 3) = 3.182.

One disclosure about the interval. Reconstructing the frozen 92 percent prediction with this
formula reproduces every point estimate exactly (-1.2198, -1.2201, +0.0648, -1.3161, -0.5048) but
gives intervals 1.08 to 1.32 times narrower than the frozen ones, depending on the exponent, so the
original implementation added slightly more variance than this formula does. To make sure this
document's interval is not tighter than either implementation would produce, the computed
half-widths below are multiplied by 1.32, the largest of those ratios. The intervals here are
therefore at least as wide as the frozen method would give.

| exponent | predicted at 94 | 95% prediction interval |
|---|---|---|
| alpha (width) | -1.2142 | [-1.4549, -0.9735] |
| nu (modulus) | -1.2619 | [-1.8500, -0.6737] |
| g (composite) | +0.0739 | [+0.0349, +0.1128] |
| a (Song-Ye modulus) | -1.3772 | [-2.0076, -0.7469] |
| b (Song-Ye params) | -0.4960 | [-0.6290, -0.3630] |

The prediction is conditional on the 2,148-run sample and on the level entering linearly in logit.
It is conditional on nothing measured at 94 percent, because nothing has been measured there.

## Hit rule, fixed now

- Primary: the measured g at 94 lies inside [+0.0349, +0.1128], and the lower bound of the measured
  g's own 95 percent cell-bootstrap interval is above zero.
- Secondary: at least four of the five exponents lie inside their intervals above.
- A measured g inside the interval but with a bootstrap lower bound at or below zero scores as
  inconclusive, not as a hit: it would mean the composite effect is not resolvable at this level.

## Falsifier

A measured g outside [+0.0349, +0.1128] falsifies the claim that the threshold dependence of the
crossing exponents is smooth and logit-linear across 70 to 99 percent, and the paper must report
the boundary rather than the law. A miss is a result and is published as one.

## What this does not establish

Coverage is 15 of the 20 moduli, 4 primes and 11 composites. Five moduli carry no usable traces:
121 with 6 trace files, 125 with 8, 135 with 1, 138 with 0 and 143 with 5, twenty files in all. The
result therefore says nothing about those five moduli, and the paper states the scope rather than
generalising past it. Three of them, 121, 138 and 143, are moduli the first paper's main result
turns on.
