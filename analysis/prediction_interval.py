#!/usr/bin/env python
"""Prediction intervals for the three held-out levels, as the pre-registrations describe them.

The code that produced the frozen intervals is not in either repository, so this is a
reconstruction from the wording of prereg/threshold-88.md and prereg/threshold-94.md, not
the original implementation. It does three things:

  1. reproduces the pre-registered point predictions for the held-out levels;
  2. builds the interval the pre-registrations describe: the trend's prediction variance
     for a new point, s^2 (1 + 1/n + (x0 - xbar)^2 / Sxx) with s^2 from the five-point
     fit, plus an independent measurement variance taken from the per-threshold reported
     half-widths divided by 1.96 and interpolated in logit, scaled by t(0.975, 3);
  3. prints that interval beside the frozen one, so the narrowing the paper discloses
     (a factor of 1.08 to 1.32) can be read off for every exponent.

Run from a checkout that holds traces/ and the two ledgers, like the other refit scripts:

    python analysis/prediction_interval.py

Only the Python standard library and numpy are used.
"""
import glob
import json
import math
import os
import sys

import numpy as np

USED = (70, 85, 90, 95, 98, 99)
ALL = (70, 85, 88, 90, 92, 94, 95, 98, 99)
NB = 1000
SEED = 0
T3 = 3.182446305284263  # t(0.975, 3), three degrees of freedom from the five-point fit

M = {'A': ('ld',), 'W': ('ld', 'ln', 'c'), 'S': ('ln', 'lp'), 'N': ('ln', 'c')}
EX = (('alpha', 'A', 1), ('nu', 'W', 2), ('g', 'W', 3), ('a', 'S', 1), ('b', 'S', 2))

# fit set per held-out level, the two levels whose reported half-widths are interpolated
# for the measurement variance, the frozen intervals from the pre-registrations, and the
# pre-registered point predictions.
HELD = {
    88: dict(fit=(70, 85, 95, 98, 99), nb=(85, 90),
             frozen={'alpha': (-1.4627, -0.9891), 'nu': (-1.6042, -0.6350),
                     'g': (0.0137, 0.0914), 'a': (-1.6935, -0.6859), 'b': (-0.6490, -0.3911)},
             pre={'alpha': -1.2259, 'nu': -1.1196, 'g': 0.0525, 'a': -1.1897, 'b': -0.5201}),
    92: dict(fit=(70, 85, 90, 98, 99), nb=(90, 95), frozen={},
             pre={'alpha': -1.2198, 'nu': -1.2201, 'g': 0.0648, 'a': -1.3161, 'b': -0.5048}),
    94: dict(fit=(70, 85, 90, 98, 99), nb=(90, 95),
             frozen={'alpha': (-1.4549, -0.9735), 'nu': (-1.8500, -0.6737),
                     'g': (0.0349, 0.1128), 'a': (-2.0076, -0.7469), 'b': (-0.6290, -0.3630)},
             pre={'alpha': -1.2142, 'nu': -1.2619, 'g': 0.0739, 'a': -1.3772, 'b': -0.4960}),
}


def is_prime(x):
    return x > 1 and all(x % q for q in range(2, int(x ** .5) + 1))


def params(n, d):
    return 32 * d * d + (2 * n + 9) * d


def crossing(a, t):
    i = np.nonzero(a >= t)[0]
    return int(i[0]) + 1 if i.size else None


def logit(p):
    q = p / 100.0
    return math.log(q / (1 - q))


def read_traces(root, levels):
    out = {}
    nf = 0
    fs = glob.glob(os.path.join(root, '**', 'trace.npz'), recursive=True)
    fs.sort(key=lambda f: 0 if 'stageb' in f.lower() else 1)
    for f in fs:
        p = os.path.normpath(f).split(os.sep)
        if 'data' not in p:
            continue
        rid = p[len(p) - 2 - p[::-1].index('data')]
        if rid in out:
            continue
        try:
            z = np.load(f)
            if 'val_acc' not in z.files:
                continue
            v = np.asarray(z['val_acc'], float)
        except Exception:
            continue
        nf += 1
        if v.size > 1:
            out[rid] = {t: crossing(v, t) for t in levels}
    return out, nf


def find_ledgers():
    for root in (r'C:\Users\DELL\Downloads\gc', r'C:\Research Paper', '.'):
        g = [x for x in glob.glob(os.path.join(root, '**', 'ledger_stage*.jsonl'), recursive=True)
             if os.path.basename(x) in ('ledger_stageA.jsonl', 'ledger_stageB.jsonl')]
        if g:
            return g
    return []


def load_runs(fs):
    R = []
    seen = set()
    for f in fs:
        for line in open(f, encoding='utf-8'):
            try:
                r = json.loads(line)
            except Exception:
                continue
            if r.get('status') != 'ok' or r.get('kind') != 'task' or r['run_id'] in seen:
                continue
            seen.add(r['run_id'])
            r['c'] = 0.0 if is_prime(r['n']) else 1.0
            R.append(r)
    return R


def ols(xs, ys, x0):
    xs = np.asarray(xs, float)
    ys = np.asarray(ys, float)
    n = len(xs)
    xb = xs.mean()
    yb = ys.mean()
    sxx = float(((xs - xb) ** 2).sum())
    b = float(((xs - xb) * (ys - yb)).sum() / sxx)
    a = yb - b * xb
    res = ys - (a + b * xs)
    s2 = float(res @ res / (n - 2))
    return a + b * x0, s2, xb, sxx, n


def main():
    fs = find_ledgers()
    if not fs:
        print('no ledger_stageA/B.jsonl found')
        return 1
    R = load_runs(fs)
    T, nf = read_traces(r'C:\Research Paper', ALL)
    if not nf:
        T, nf = read_traces('.', ALL)
    agree = total = 0
    for r in R:
        q = T.get(r['run_id'])
        if q:
            agree += (q.get(98) == r.get('e_val98')) + (q.get(99) == r.get('e_val99'))
            total += 2
    print('traces %d files; trace vs ledger agreement at 98/99: %d/%d = %.2f%%'
          % (nf, agree, total, 100.0 * agree / total if total else 0.0))
    if total and agree < 0.99 * total:
        print('*** trace reader does not reproduce the ledger; stopping')
        return 1

    V = {}
    for t in ALL:
        d = {}
        for r in R:
            v = T.get(r['run_id'], {}).get(t)
            if v:
                d[r['run_id']] = math.log10(v)
        V[t] = d
    ids = set(r['run_id'] for r in R)
    for k in V:
        ids &= set(V[k])
    B = {r['run_id']: r for r in R}
    U = sorted((B[i] for i in ids), key=lambda r: r['run_id'])
    print('sample %d runs, %d cells' % (len(U), len({(r['n'], r['dim']) for r in U})))

    C = {}
    for r in U:
        C.setdefault('ld', []).append(math.log10(r['dim']))
        C.setdefault('ln', []).append(math.log10(r['n']))
        C.setdefault('lp', []).append(math.log10(params(r['n'], r['dim'])))
        C.setdefault('c', []).append(r['c'])
    C = {k: np.array(v) for k, v in C.items()}
    keys = [(r['n'], r['dim']) for r in U]
    uniq = sorted(set(keys))
    idx = {k: i for i, k in enumerate(uniq)}
    cell = np.array([idx[k] for k in keys])
    nc = len(uniq)
    Y = {k: np.array([V[k][r['run_id']] for r in U]) for k in ALL}

    S = {}
    for k in ALL:
        for nm, md, j in EX:
            X = np.column_stack([np.ones(len(U))] + [C[c] for c in M[md]])
            s = np.zeros((nc, X.shape[1], X.shape[1]))
            t = np.zeros((nc, X.shape[1]))
            for c in range(nc):
                m = cell == c
                Xc = X[m]
                s[c] = Xc.T @ Xc
                t[c] = Xc.T @ Y[k][m]
            S[(k, nm)] = (s, t, j)

    def solve(key, cs):
        s, t, _ = S[key]
        A = s[cs].sum(0)
        b = t[cs].sum(0)
        try:
            return np.linalg.solve(A, b)
        except Exception:
            return np.linalg.lstsq(A, b, rcond=None)[0]

    allc = np.arange(nc)
    pt = {k: solve(k, allc) for k in S}
    rng = np.random.default_rng(SEED)
    bo = {k: np.zeros((NB, pt[k].size)) for k in S}
    for b in range(NB):
        cs = rng.integers(0, nc, nc)
        for k in S:
            bo[k][b] = solve(k, cs)
    hw = {}
    for k in S:
        j = S[k][2]
        lo, hi = np.percentile(bo[k][:, j], [2.5, 97.5])
        hw[k] = 0.5 * float(hi - lo)

    print('\nsix used levels, exponents and cell-bootstrap half-widths (seed %d, %d draws)'
          % (SEED, NB))
    print('%-6s ' % 'level' + '  '.join('%-18s' % nm for nm, _, _ in EX))
    for k in USED:
        print('%-6d ' % k + '  '.join('%+8.4f hw %.4f ' % (pt[(k, nm)][S[(k, nm)][2]], hw[(k, nm)])
                                      for nm, _, _ in EX))

    print('\nreconstruction of the pre-registered interval')
    print('  pred = OLS on logit(level) over the fit set; s^2 from that fit (3 df)')
    print('  var = s^2 (1 + 1/n + (x0 - xbar)^2 / Sxx) + v_meas, v_meas from the')
    print('        interpolated half-widths / 1.96; interval = pred +/- t(0.975,3) sqrt(var)')
    for H in sorted(HELD):
        cfg = HELD[H]
        F = cfg['fit']
        x0 = logit(H)
        lo_l, hi_l = cfg['nb']
        w = (x0 - logit(lo_l)) / (logit(hi_l) - logit(lo_l))
        print('\n%d percent: fit set %s, logit %.4f, measurement variance from %d and %d '
              '(weight %.4f on %d)' % (H, F, x0, lo_l, hi_l, w, hi_l))
        print('  %-6s %10s %10s %10s  %-20s %-20s %s' % (
            'exp', 'pred', 'prereg', 'diff', 'reconstructed', 'frozen', 'frozen/recon hw'))
        for nm, md, j in EX:
            ys = [float(pt[(k, nm)][j]) for k in F]
            pred, s2, xb, sxx, n = ols([logit(k) for k in F], ys, x0)
            se_meas = (1 - w) * hw[(lo_l, nm)] / 1.96 + w * hw[(hi_l, nm)] / 1.96
            pv = s2 * (1 + 1.0 / n + (x0 - xb) ** 2 / sxx)
            half = T3 * math.sqrt(pv + se_meas ** 2)
            fz = cfg['frozen'].get(nm)
            ratio = ('%.3f' % ((0.5 * (fz[1] - fz[0])) / half)) if fz else 'n/a'
            print('  %-6s %+10.4f %+10.4f %+10.4f  [%+.4f,%+.4f]   %-20s %s' % (
                nm, pred, cfg['pre'][nm], pred - cfg['pre'][nm],
                pred - half, pred + half,
                ('[%+.4f,%+.4f]' % fz) if fz else 'not in the draft', ratio))
    print('\nA ratio above 1 means the reconstruction is narrower than the frozen interval.')
    print('The paper discloses 1.08 to 1.32 for the 92 percent reconstruction; the ratios')
    print('printed here are what this implementation actually gives.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
