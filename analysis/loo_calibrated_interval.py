#!/usr/bin/env python
"""Calibrated prediction intervals for the three held-out levels.

The frozen intervals in the paper are the prediction standard deviation times t(0.975, 3)
times a further 1.32, because the reconstruction of the original method gives intervals
1.08 to 1.32 times narrower than the frozen ones. This script drops that factor and
calibrates the interval from out-of-sample residuals instead:

  for each held-out level, take its five fit levels; hold one out at a time, fit the trend
  on the other four, predict the held-out used level, and keep the residual. Five
  residuals give s = sqrt(sum r^2 / (n - 1)); the calibrated interval is the trend
  prediction at the held-out level plus or minus t(0.975, n - 1) s.

It then prints the calibrated interval beside the frozen one and the measured exponent,
and scores whether the measured exponent is inside. It also checks whether a coefficient
held constant across the five fit levels would still cover the measurement, which is the
limit the paper states in section 7.

Three further interval variants are printed for reference: the frozen quantile t(0.975, 3)
instead of t(0.975, 4), the residual scale divided by n instead of n - 1, a
leverage-corrected version (sigma from the leave-one-out residuals, then 1 + leverage at
the new level), and the primary interval with the new level's own measurement variance
added in quadrature.

Run from a checkout that holds traces/ and the two ledgers, like the other refit scripts:

    python analysis/loo_calibrated_interval.py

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
T3 = 3.182446305284263  # t(0.975, 3)
T4 = 2.7764451051977987  # t(0.975, 4)

M = {'A': ('ld',), 'W': ('ld', 'ln', 'c'), 'S': ('ln', 'lp'), 'N': ('ln', 'c')}
EX = (('alpha', 'A', 1), ('nu', 'W', 2), ('g', 'W', 3), ('a', 'S', 1), ('b', 'S', 2))

# fit set per held-out level, the two levels whose half-widths give the measurement
# variance, and the frozen intervals from the pre-registrations (empty where the
# pre-registration or the draft does not report one).
HELD = {
    88: dict(fit=(70, 85, 95, 98, 99), nb=(85, 90),
             frozen={'alpha': (-1.4627, -0.9891), 'nu': (-1.6042, -0.6350),
                     'g': (0.0137, 0.0914), 'a': (-1.6935, -0.6859), 'b': (-0.6490, -0.3911)}),
    92: dict(fit=(70, 85, 90, 98, 99), nb=(90, 95), frozen={'g': (0.0332, 0.0963)}),
    94: dict(fit=(70, 85, 90, 98, 99), nb=(90, 95),
             frozen={'alpha': (-1.4549, -0.9735), 'nu': (-1.8500, -0.6737),
                     'g': (0.0349, 0.1128), 'a': (-2.0076, -0.7469), 'b': (-0.6290, -0.3630)}),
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
    return a + b * x0, xb, sxx, n


def loo(F, ys, x0):
    """Leave-one-level-out residuals on the fit levels, and the interval variants."""
    xs = [logit(k) for k in F]
    pred, xb, sxx, n = ols(xs, ys, x0)
    r = []
    h = []
    for kj in F:
        keep = [k for k in F if k != kj]
        kx = [logit(k) for k in keep]
        ky = [ys[F.index(k)] for k in keep]
        pj, _, _, _ = ols(kx, ky, logit(kj))
        r.append(ys[F.index(kj)] - pj)
        mb = float(np.mean(kx))
        sx = float(((np.array(kx) - mb) ** 2).sum())
        h.append(1.0 / len(kx) + (logit(kj) - mb) ** 2 / sx)
    r = np.array(r)
    s4 = math.sqrt(float((r ** 2).sum()) / (len(F) - 1))
    s5 = math.sqrt(float((r ** 2).sum()) / len(F))
    sig2 = float(np.mean(r ** 2 / (1 + np.array(h))))
    lev = 1 + 1.0 / n + (x0 - xb) ** 2 / sxx
    return dict(pred=pred, r=r, A=T4 * s4, At3=T3 * s4, B=T4 * s5,
                C=T4 * math.sqrt(sig2 * lev))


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

    def ci(key):
        j = S[key][2]
        lo, hi = np.percentile(bo[key][:, j], [2.5, 97.5])
        return float(lo), float(hi)

    print('\nsix used levels, exponents and cell-bootstrap 95%% intervals (seed %d, %d draws)'
          % (SEED, NB))
    print('%-6s ' % 'level' + '  '.join('%-24s' % nm for nm, _, _ in EX))
    for k in USED:
        print('%-6d ' % k + '  '.join('%+8.4f [%+.4f,%+.4f] ' % (
            pt[(k, nm)][S[(k, nm)][2]], *ci((k, nm))) for nm, _, _ in EX))

    print('\ncalibrated intervals from leave-one-level-out residuals')
    print('  A   = pred +/- t(0.975,4) * sqrt(sum r^2 / (n-1))     <- primary')
    print('  A3  = same residuals, t(0.975,3), the frozen quantile')
    print('  B   = sqrt(sum r^2 / n) instead of n-1')
    print('  C   = sigma from the residuals, then 1 + leverage at the new level')
    print('  A+m = A with the new level\'s measurement variance added in quadrature')

    inside = {}
    for H in sorted(HELD):
        cfg = HELD[H]
        F = cfg['fit']
        x0 = logit(H)
        lo_l, hi_l = cfg['nb']
        w = (x0 - logit(lo_l)) / (logit(hi_l) - logit(lo_l))
        print('\n%d percent: fit set %s, logit %.4f, measurement variance from %d and %d '
              '(weight %.4f on %d)' % (H, F, x0, lo_l, hi_l, w, hi_l))
        print('  %-6s %9s %9s %9s  %-19s %-19s %-19s %-19s %s' % (
            'exp', 'pred', 'measured', 'half A', 'calibrated A', 'calibrated C',
            'frozen', 'A + meas var', 'verdict'))
        for nm, md, j in EX:
            ys = [float(pt[(k, nm)][j]) for k in F]
            d = loo(F, ys, x0)
            m = float(pt[(H, nm)][j])
            ml, mh = ci((H, nm))
            half = 0.5 * (ci((lo_l, nm))[1] - ci((lo_l, nm))[0])
            half_hi = 0.5 * (ci((hi_l, nm))[1] - ci((hi_l, nm))[0])
            se_meas = (1 - w) * half / 1.96 + w * half_hi / 1.96
            am = T4 * math.sqrt((d['A'] / T4) ** 2 + se_meas ** 2)
            A = (d['pred'] - d['A'], d['pred'] + d['A'])
            Cc = (d['pred'] - d['C'], d['pred'] + d['C'])
            Am = (d['pred'] - am, d['pred'] + am)
            fz = cfg['frozen'].get(nm)
            ok = A[0] <= m <= A[1]
            inside[(H, nm)] = ok
            print('  %-6s %+9.4f %+9.4f %9.4f  [%+.4f,%+.4f]   [%+.4f,%+.4f]   %-19s [%+.4f,%+.4f] %s' % (
                nm, d['pred'], m, d['A'], A[0], A[1], Cc[0], Cc[1],
                ('[%+.4f,%+.4f]' % fz) if fz else 'not in the draft',
                Am[0], Am[1], 'INSIDE' if ok else 'OUTSIDE'))
            print('        LOO residuals %s  s = %.4f  A3 half %.4f  B half %.4f  '
                  'measured interval [%+.4f,%+.4f]' % (
                      ' '.join('%+.4f' % x for x in d['r']),
                      math.sqrt(float((d['r'] ** 2).sum()) / (len(F) - 1)),
                      d['At3'], d['B'], ml, mh))

    n_in = sum(1 for v in inside.values() if v)
    print('\n%d of %d measured exponents inside their calibrated interval' % (n_in, len(inside)))
    for H in sorted(HELD):
        got = [nm for nm, _, _ in EX if inside[(H, nm)]]
        print('  %d percent: %d of 5 inside%s' % (H, len(got), '' if len(got) == 5 else
                                                  ' (outside: ' + ', '.join(
                                                      nm for nm, _, _ in EX
                                                      if not inside[(H, nm)]) + ')'))

    print('\nconstant-coefficient check: would a coefficient held constant across the five')
    print('fit levels still cover the measurement? (the limit section 7 states)')
    for H in sorted(HELD):
        F = HELD[H]['fit']
        for nm, md, j in EX:
            ys = [float(pt[(k, nm)][j]) for k in F]
            mean = float(np.mean(ys))
            r = [ys[i] - (len(F) * mean - ys[i]) / (len(F) - 1) for i in range(len(F))]
            s4 = math.sqrt(sum(x * x for x in r) / (len(F) - 1))
            half = T4 * s4
            m = float(pt[(H, nm)][j])
            print('  %d %-6s constant %+8.4f  interval [%+.4f,%+.4f]  measured %+8.4f  %s' % (
                H, nm, mean, mean - half, mean + half, m,
                'covered' if abs(m - mean) <= half else 'NOT covered'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
