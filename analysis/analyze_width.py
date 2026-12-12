#!/usr/bin/env python
"""Width check for the crossing-test paper.

Fits a sigmoid in log-step to each run's per-epoch accuracy curve, extracts
(centre, width) per curve, and reports how much of the onset is the threshold.

Model per curve:  acc(t) = 1 / (1 + exp(-(log t - log t0)/w))
so logit(acc) is linear in log t with slope 1/w and intercept -log(t0)/w.
The fit therefore needs no optimiser, only a least-squares line on the
points where the curve is strictly between the clipping bounds.
"""
import argparse, collections, glob, json, math, os, re, sys

import numpy as np

CLIP_LO, CLIP_HI = 0.01, 0.99
LEVELS = (0.70, 0.95, 0.99)


def fit_curve(steps, acc, lo=CLIP_LO, hi=CLIP_HI):
    """Return (t0, w, r2, npts) or None if the curve cannot be fitted."""
    steps = np.asarray(steps, dtype=float)
    acc = np.asarray(acc, dtype=float)
    if steps.size != acc.size or steps.size < 8:
        return None
    a = acc / 100.0 if acc.max() > 1.5 else acc.copy()
    keep = (a > lo) & (a < hi) & (steps > 0)
    if keep.sum() < 6:
        return None
    x = np.log(steps[keep])
    y = np.log(a[keep] / (1.0 - a[keep]))
    if np.ptp(x) <= 0 or np.ptp(y) <= 0:
        return None
    slope, intercept = np.polyfit(x, y, 1)
    if not np.isfinite(slope) or abs(slope) < 1e-9:
        return None
    pred = slope * x + intercept
    ss_res = float(((y - pred) ** 2).sum())
    ss_tot = float(((y - y.mean()) ** 2).sum())
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else 0.0
    w = 1.0 / slope
    t0 = math.exp(-intercept / slope)
    if not (np.isfinite(t0) and np.isfinite(w)) or t0 <= 0 or w <= 0:
        return None
    return dict(t0=t0, w=w, r2=r2, npts=int(keep.sum()))


def onset(fit, level):
    """Step at which the curve reaches `level`."""
    return fit["t0"] * math.exp(fit["w"] * math.log(level / (1.0 - level)))


def load_trace(path):
    d = np.load(path)
    files = set(d.files)
    if "train_acc" in files and "val_acc" in files:
        val = np.asarray(d["val_acc"], dtype=float)
        spe = d["steps_per_epoch"] if "steps_per_epoch" in files else None
        n = val.size
        steps = np.arange(1, n + 1, dtype=float)
        if spe is not None:
            try:
                spe = float(np.asarray(spe).ravel()[0])
                if spe > 0:
                    steps = steps * spe
            except Exception:
                pass
        return dict(kind="task", steps=steps, val=val)
    if "train_acc_trace" in files:
        tr = np.asarray(d["train_acc_trace"], dtype=float)
        st = np.asarray(d["steps_trace"], dtype=float) if "steps_trace" in files \
            else np.arange(1, tr.size + 1, dtype=float)
        if tr.size != st.size:
            st = np.arange(1, tr.size + 1, dtype=float)
        return dict(kind="legacy", steps=st, val=tr)
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("roots", nargs="+")
    ap.add_argument("--kind", default="task", choices=("task", "legacy", "any"))
    ap.add_argument("--min-r2", type=float, default=0.90)
    ap.add_argument("--json-out", default=None)
    args = ap.parse_args()

    pat = re.compile(r"(?:task|rand)_opmul_n(\d+)_d(\d+)_s(\d+)")
    rows = []
    seen_paths = set()
    for root in args.roots:
        for path in glob.glob(os.path.join(root, "**", "trace.npz"), recursive=True):
            if path in seen_paths:
                continue
            seen_paths.add(path)
            m = pat.search(path)
            if not m:
                continue
            n, d, seed = int(m.group(1)), int(m.group(2)), int(m.group(3))
            is_rand = "rand_opmul" in os.path.basename(os.path.dirname(os.path.dirname(os.path.dirname(path)))) \
                or "/rand_opmul_" in path.replace("\\", "/") or "\\rand_opmul_" in path
            kind = "rand" if is_rand else "task"
            if args.kind != "any" and kind != args.kind:
                continue
            try:
                tr = load_trace(path)
            except Exception:
                continue
            if tr is None:
                continue
            if args.kind == "task" and tr["kind"] != "task":
                continue
            fit = fit_curve(tr["steps"], tr["val"])
            if fit is None or fit["r2"] < args.min_r2:
                continue
            rows.append(dict(n=n, d=d, seed=seed, kind=kind, t0=fit["t0"], w=fit["w"],
                             r2=fit["r2"], **{("t%.2f" % lv): onset(fit, lv) for lv in LEVELS}))

    if not rows:
        print("no fittable runs found under:", args.roots)
        return 2

    by_n = collections.defaultdict(list)
    for r in rows:
        by_n[r["n"]].append(r)

    print("%d runs fitted (r2 >= %.2f)" % (len(rows), args.min_r2))
    print()
    print("%-6s %5s %8s %8s %10s %10s %10s" % ("n", "runs", "med_w", "iqr_w", "t@0.70", "t@0.95", "t@0.99"))
    for n in sorted(by_n):
        rs = by_n[n]
        w = np.array([r["w"] for r in rs])
        q1, q3 = np.percentile(w, [25, 75])
        med = {lv: float(np.median([r["t%.2f" % lv] for r in rs])) for lv in LEVELS}
        print("%-6d %5d %8.3f %8.3f %10.1f %10.1f %10.1f" % (n, len(rs), float(np.median(w)), q3 - q1,
                                                              med[0.70], med[0.95], med[0.99]))

    primes = [97, 101, 103, 107, 109, 113, 127, 131, 137, 139, 149, 151, 157, 163, 167, 173, 179, 181, 191, 193, 197, 199]
    def is_prime(x):
        if x < 2: return False
        for q in range(2, int(x ** 0.5) + 1):
            if x % q == 0: return False
        return True
    pw = np.array([r["w"] for r in rows if is_prime(r["n"])])
    cw = np.array([r["w"] for r in rows if not is_prime(r["n"])])
    print()
    if pw.size and cw.size:
        ratio = float(np.median(cw) / np.median(pw))
        print("prime widths:     n=%d  median %.3f" % (pw.size, float(np.median(pw))))
        print("composite widths: n=%d  median %.3f" % (cw.size, float(np.median(cw))))
        print("WIDTH RATIO composite/prime = %.3f   (kill if < 1.20)" % ratio)
        for lv in LEVELS:
            p = float(np.median([r["t%.2f" % lv] for r in rows if is_prime(r["n"])]))
            c = float(np.median([r["t%.2f" % lv] for r in rows if not is_prime(r["n"])]))
            print("  onset@%.2f  prime %8.1f  composite %8.1f  (ratio %.3f)" % (lv, p, c, c / p))
        lv = 0.70
        shift = float(np.median([r["t0.99"] - r["t0.70"] for r in rows if not is_prime(r["n"])]))
        print("median composite 0.70->0.99 onset shift = %.1f steps (kill if under 2x the ten-seed error)" % shift)
    else:
        print("cannot compute the ratio: only one modulus class present")

    if args.json_out:
        with open(args.json_out, "w") as fh:
            json.dump(rows, fh)
        print("\nper-run rows written to", args.json_out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
