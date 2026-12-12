#!/usr/bin/env python
"""Width check: grid-search fit of a log-step sigmoid to the whole curve."""
import argparse, collections, glob, json, math, os, re, sys
import numpy as np

LEVELS = (0.70, 0.95, 0.99)
PAT = re.compile(r"(?:task|rand)_opmul_n(\d+)_d(\d+)_s(\d+)")

def fit_curve(steps, acc):
    steps = np.asarray(steps, float); acc = np.asarray(acc, float)
    if steps.size != acc.size or steps.size < 8:
        return None, "short"
    a = acc/100.0 if acc.max() > 1.5 else acc.copy()
    a = np.clip(a, 0.0, 1.0)
    if a.max() - a.min() < 0.10:
        return None, "flat"
    lt = np.log(np.maximum(steps, 1e-9))
    lo, hi = float(lt.min()), float(lt.max())
    if hi - lo <= 0:
        return None, "no-span"
    grid0 = np.linspace(lo, hi, 120)
    best = None
    for w in np.exp(np.linspace(math.log(0.03), math.log(4.0), 70)):
        z = -(lt[:, None] - grid0[None, :]) / w
        p = 1.0/(1.0+np.exp(np.clip(z, -60, 60)))
        sse = ((p - a[:, None])**2).sum(axis=0)
        j = int(np.argmin(sse))
        if best is None or sse[j] < best[0]:
            best = (float(sse[j]), float(w), float(grid0[j]))
    if best is None:
        return None, "nofit"
    sse, w, l0 = best
    ss_tot = float(((a - a.mean())**2).sum())
    r2 = 1.0 - sse/ss_tot if ss_tot > 0 else 0.0
    return dict(t0=math.exp(l0), w=w, r2=r2), "ok"

def onset(f, lv):
    return f["t0"]*math.exp(f["w"]*math.log(lv/(1.0-lv)))

def load(path):
    d = np.load(path); fl = set(d.files)
    if "train_acc" in fl and "val_acc" in fl:
        v = np.asarray(d["val_acc"], float)
        st = np.arange(1, v.size+1, dtype=float)
        if "steps_per_epoch" in fl:
            try:
                spe = float(np.asarray(d["steps_per_epoch"]).ravel()[0])
                if spe > 0: st = st*spe
            except Exception: pass
        return st, v
    return None, None

def is_prime(x):
    if x < 2: return False
    for q in range(2, int(x**0.5)+1):
        if x % q == 0: return False
    return True

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("roots", nargs="+")
    ap.add_argument("--min-r2", type=float, default=0.85)
    ap.add_argument("--json-out", default=None)
    ap.add_argument("--verbose", action="store_true")
    args = ap.parse_args()

    reasons = collections.Counter(); rows = []; seen = set()
    for root in args.roots:
        for path in glob.glob(os.path.join(root, "**", "trace.npz"), recursive=True):
            if path in seen: continue
            seen.add(path)
            m = PAT.search(path)
            if not m: reasons["no-path-match"] += 1; continue
            if "rand_opmul" in path.replace("\\", "/"):
                reasons["random-label run"] += 1; continue
            n, d, seed = int(m.group(1)), int(m.group(2)), int(m.group(3))
            st, v = load(path)
            if st is None: reasons["no val_acc"] += 1; continue
            fit, why = fit_curve(st, v)
            if fit is None: reasons[why] += 1; continue
            if fit["r2"] < args.min_r2: reasons["low r2"] += 1; continue
            rows.append(dict(n=n, d=d, seed=seed, **fit,
                             **{("t%.2f" % lv): onset(fit, lv) for lv in LEVELS}))

    if args.verbose or not rows:
        print("files scanned: %d" % len(seen))
        for k, c in reasons.most_common(): print("  skipped %-20s %d" % (k, c))
        print()
    if not rows: return 2

    by = collections.defaultdict(list)
    for r in rows: by[r["n"]].append(r)
    print("%d runs fitted (r2 >= %.2f)" % (len(rows), args.min_r2)); print()
    print("%-6s %5s %8s %8s %10s %10s %10s" % ("n","runs","med_w","iqr_w","t@0.70","t@0.95","t@0.99"))
    for n in sorted(by):
        rs = by[n]; w = np.array([r["w"] for r in rs]); q1, q3 = np.percentile(w, [25,75])
        med = {lv: float(np.median([r["t%.2f"%lv] for r in rs])) for lv in LEVELS}
        print("%-6d %5d %8.3f %8.3f %10.1f %10.1f %10.1f" % (n,len(rs),float(np.median(w)),q3-q1,
              med[0.70],med[0.95],med[0.99]))
    pw = np.array([r["w"] for r in rows if is_prime(r["n"])])
    cw = np.array([r["w"] for r in rows if not is_prime(r["n"])])
    print()
    if pw.size and cw.size:
        print("prime widths:     n=%d median %.3f" % (pw.size, float(np.median(pw))))
        print("composite widths: n=%d median %.3f" % (cw.size, float(np.median(cw))))
        print("WIDTH RATIO composite/prime = %.3f  (kill if < 1.20)" % (float(np.median(cw))/float(np.median(pw))))
        for lv in LEVELS:
            p = float(np.median([r["t%.2f"%lv] for r in rows if is_prime(r["n"])]))
            c = float(np.median([r["t%.2f"%lv] for r in rows if not is_prime(r["n"])]))
            print("  onset@%.2f prime %8.1f composite %8.1f ratio %.3f" % (lv,p,c,c/p))
        sh = float(np.median([r["t0.99"]-r["t0.70"] for r in rows if not is_prime(r["n"])]))
        print("median composite 0.70->0.99 shift = %.1f steps" % sh)
    else:
        print("only one modulus class present; ratio not computable")
    if args.json_out:
        json.dump(rows, open(args.json_out,"w")); print("\nper-run rows ->", args.json_out)
    return 0

if __name__ == "__main__":
    sys.exit(main())
