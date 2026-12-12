# Pre-registration: the 88 percent threshold

Written 12 December 2026, 19:35 EET. Committed the same evening, to be measured no earlier than 13 December 2026, so that a full night separates the commit from the measurement.

## Why a third held-out level

Two levels have already been held out. The 92 percent test was predicted at 13:29 on 12 December and measured at 18:46 the same day, and hit; it is reported as a first pass because its prediction was never committed. The 94 percent test was predicted in commit ccb964e7 at 16:50:57Z and measured two minutes later, and hit.

Both of those levels sit between 90 and 95 percent, the stretch in which four of the five coefficients are least mobile per unit of logit. A critic is entitled to say that the form was tested where it is easiest. This document fixes that by holding out a level where it is not: 88 percent sits between 85 and 90, a region where alpha falls and where nu, a and b all move.

The second reason is the gap. Two minutes between a commit and a measurement is technically a pre-registration and reads as a formality. This one is committed at least a night in advance.

## Data and reader

2,148 task runs over 215 cells, the same sample used at every other level. For each run the crossing at a level is the first epoch at which validation accuracy reaches that level, read from `trace.npz` as the first index where `val_acc >= level`, plus one.

Guard: in the same pass that extracts the 88 percent crossings, the reader re-extracts 98 and 99 and must reproduce the ledger to at least 99 percent agreement. It has reached 4,294 of 4,296, or 99.95 percent, in both earlier passes. If the guard falls below 99 percent, the test is not scored and the failure is reported as the outcome.

## The prediction

Each exponent is regressed on the logit of the threshold level, unweighted least squares, fitted on five of the six used levels: 70, 85, 95, 98 and 99 percent. The 90 percent level is dropped because it is the nearest neighbour of the held-out level in logit terms, a fixed rule applied before the result is seen. logit(88) = 1.9924.

The interval is a prediction interval for a new measurement: the trend's prediction variance for a new point, s^2 (1 + 1/n + (x0 - xbar)^2 / Sxx) with s^2 from the three-degree-of-freedom fit, plus an independent measurement variance taken from the per-threshold reported half-widths divided by 1.96, interpolated in logit between the 85 and 90 percent levels (weight 0.5573 on 90), scaled by t(0.975, 3) = 3.182.

The half-widths are then multiplied by 1.32, the same conservative factor used in the 94 percent pre-registration, because this reconstruction of the original interval method reproduces every point estimate exactly but gives intervals narrower than the frozen ones by a factor that varies between 1.08 and 1.32 across exponents. The intervals below are therefore at least as wide as either implementation would give.

| exponent | predicted at 88 | 95% prediction interval |
|---|---|---|
| alpha (width) | -1.2259 | [-1.4627, -0.9891] |
| nu (modulus) | -1.1196 | [-1.6042, -0.6350] |
| g (composite) | +0.0525 | [+0.0137, +0.0914] |
| a (Song-Ye modulus) | -1.1897 | [-1.6935, -0.6859] |
| b (Song-Ye params) | -0.5201 | [-0.6490, -0.3911] |

The prediction is conditional on the 2,148-run sample and on the level entering linearly in logit. It is conditional on nothing measured at 88 percent, because nothing has been measured there.

## Hit rule, fixed now

- Primary: the measured g at 88 lies inside [+0.0137, +0.0914], and the lower bound of the measured g's own 95 percent cell-bootstrap interval is above zero.
- Secondary: at least four of the five exponents lie inside their intervals above.
- A measured g inside the interval but with a bootstrap lower bound at or below zero scores as inconclusive, not as a hit.

This primary interval has the lowest upper edge of the three tests. That is a consequence of the level, not a softening of the rule: at 88 percent the composite penalty is genuinely smaller and less well determined, and the interval says so.

## Falsifier

A measured g outside [+0.0137, +0.0914] falsifies the claim that the composite coefficient is logit-linear across 70 to 99 percent. Because this level sits where the other coefficients are most mobile, a miss here is more informative than a miss at 92 or 94 would have been, and it is published as a miss.

## What this does not establish

Coverage is 16 of the 20 moduli, 4 primes and 12 composites; 121, 135, 138 and 143 carry no usable traces and are absent. The result says nothing about those four.

The prediction is for g only in the sense that g is the coefficient this paper makes a claim about. The other four are scored as a secondary check and no functional form is claimed for them.
