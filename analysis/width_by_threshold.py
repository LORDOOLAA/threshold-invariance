#!/usr/bin/env python3
"""Reproduce Section 6 and check its sensitivity to the upper crossing.

Requires Python 3 and NumPy. From a scratch directory containing traces/ and
ledger_stageA.jsonl plus ledger_stageB.jsonl, run:
    python PATH/analysis/analyze_width2.py . --min-r2 0.85 --json-out width2_rows.json
    python width_by_threshold.py --refit PATH/analysis/gc_threshold_refit.py

Checked with LORDOOLAA/threshold-invariance at 470729ac20aff9d00fe67544193137caabc5fa9a
and LORDOOLAA/grokking-composite at 87e2649f71fbb77b0bd66ba776fa65727fe0f486.

The sigmoid fit uses one w per curve: ln(t_p) = ln(t0) + w*logit(p).
The ratio of fitted widths is the same for every threshold, or every nonzero
span expressed in log time. Section 6 instead compares this median ratio with
an observed class-mean ratio of shifts, F = 1 - W/S. S needs two endpoints.
The cumulative spans from 70 are our descriptive choice, not a new fitted
width or causal decomposition. Printed contrasts are in percentage points.
"""
import argparse
import contextlib
import io
import json
from collections import defaultdict
from pathlib import Path

import numpy as np


LEVELS = (70, 85, 90, 95, 98, 99)
DRAWS = 1000
SEED = 0


def crossings(refit):
    """Expose gridded observations from the unchanged public refit estimator."""
    src = refit.read_text(encoding="utf-8").rstrip()
    hook = "k0,k1=K[0],K[-1];dY=Y[k1]-Y[k0];m0=C['c']==0;m1=C['c']==1"
    trailer = "sys.exit(main())"
    if src.count(hook) != 1 or not src.endswith(trailer):
        raise ValueError("Expected the cited upstream gc_threshold_refit.py")
    src = src[:-len(trailer)].replace(hook, hook + ";globals()['_DUMP']=(U,Y)")
    scope = {"__name__": "width_check_refit"}
    exec(compile(src, str(refit), "exec"), scope)
    log = io.StringIO()
    with contextlib.redirect_stdout(log):
        status = scope["main"]()
    if status != 0 or "_DUMP" not in scope:
        raise RuntimeError(log.getvalue())
    runs, y = scope["_DUMP"]
    if tuple(sorted(y)) != LEVELS:
        raise ValueError(f"Unexpected threshold set: {sorted(y)}")
    for line in log.getvalue().splitlines():
        if line.startswith(("trace vs ledger agreement", "sample ")):
            print(line)
    return runs, np.column_stack([y[t] for t in LEVELS]), scope["ip"]


def interval(point, draws, scale=1):
    lo, hi = np.percentile(draws, [2.5, 97.5])
    return f"{scale*point:.3f} [{scale*lo:.3f}, {scale*hi:.3f}]"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refit", type=Path, default=Path("gc_threshold_refit.py"))
    parser.add_argument("--width-rows", type=Path, default=Path("width2_rows.json"))
    args = parser.parse_args()
    runs, y, is_prime = crossings(args.refit)
    widths = json.loads(args.width_rows.read_text(encoding="utf-8"))
    width_by_cell = defaultdict(list)
    shift_by_cell = defaultdict(list)
    for row in widths:
        width_by_cell[(row["n"], row["d"])].append(row["w"])
    # Exclude 70->70 from the stats. It has 0/0 observed ratio on every draw.
    adjacent = list(zip(LEVELS[:-1], LEVELS[1:]))
    cumulative = [(LEVELS[0], t) for t in LEVELS[1:]]
    spans = cumulative + adjacent[1:]
    endpoint = cumulative.index((70, 99))
    deltas = np.column_stack([y[:, LEVELS.index(b)] - y[:, LEVELS.index(a)]
                              for a, b in spans])
    for r, delta in zip(runs, deltas):
        shift_by_cell[r["n"], r["dim"]].append(delta)
    cells = sorted(set(width_by_cell) | set(shift_by_cell))
    # Like width_ratio_boot.py, pool all eligible rows in each sampled cell,
    # keeping repeated cell draws as repeats. Do not pretend to match run IDs.
    w = [np.asarray(width_by_cell.get(c, [])) for c in cells]
    s = [np.asarray(shift_by_cell.get(c, [])).reshape(-1, len(spans)) for c in cells]
    prime = np.array([is_prime(c[0]) for c in cells])

    def stat(idx):
        p, c = idx[prime[idx]], idx[~prime[idx]]
        wp = np.concatenate([w[i] for i in p])
        wc = np.concatenate([w[i] for i in c])
        sp = np.concatenate([s[i] for i in p]).mean(axis=0)
        sc = np.concatenate([s[i] for i in c]).mean(axis=0)
        W = np.median(wc) / np.median(wp)
        if not np.isfinite(W) or not np.all(np.isfinite([sp, sc])):
            raise ValueError("Empty class or invalid statistic in bootstrap draw")
        if np.any(sp <= 0) or np.any(sc <= 0):
            raise ValueError("Nonpositive observed class-mean shift in a nonzero span")
        S = sc / sp
        return W, S, 1 - W / S

    rng = np.random.default_rng(SEED)
    nc = len(cells)
    W, S, F = stat(np.arange(nc))
    wb, sb, fb = map(np.asarray, zip(*(stat(rng.integers(0, nc, nc))
                                      for _ in range(DRAWS))))
    print(f"{len(runs)} crossing runs; {len(widths)} width fit rows")
    print(f"{nc} cells; seed {SEED}; {DRAWS} whole-cell draws, paired across all spans")
    print(f"Shared transition width ratio W: {interval(W, wb)}")
    print(f"Corr(W, S) at 70->99: {np.corrcoef(wb, sb[:, endpoint])[0, 1]:.3f}")
    print("Span       S [95% CI]           F=1-W/S [95% CI]      F - F(70->99), pp [95% CI]")
    print("70->70     undefined (0/0)     undefined              undefined")
    for i, (a, b) in enumerate(spans):
        if i == len(cumulative):
            print("Adjacent spans for reference (70->85 already shown):")
        print(f"{a:2d}->{b:2d}     {interval(S[i], sb[:, i]):22} "
              f"{interval(F[i], fb[:, i]):22} "
              f"{interval(F[i]-F[endpoint], fb[:, i]-fb[:, endpoint], 100)}")


if __name__ == "__main__":
    main()
