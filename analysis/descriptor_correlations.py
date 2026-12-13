#!/usr/bin/env python
"""Descriptor correlations behind Appendix A: does any number-theoretic descriptor
predict which composite modulus shifts late?

Reads the traces (crossing epochs at 70 and 99 percent), builds the per-modulus
shift exactly as Appendix A defines it, and tests the five rank correlations the
paper reports (divisor count, number of prime factors, largest prime factor,
phi/n, mean log width) with a permutation test over the moduli.

Run from a checkout that holds traces/ and, for the width column,
width2_rows.json produced by:

    python analysis/analyze_width2.py . --json-out width2_rows.json

Usage:
    python analysis/descriptor_correlations.py [--width-rows width2_rows.json]
Only the Python standard library and numpy are used.
"""
import argparse
import glob
import json
import math
import os
import re
import sys

import numpy as np

PAT = re.compile(r"(?:task|rand)_opmul_n(\d+)_d(\d+)_s(\d+)")
LOW, HIGH = 70, 99
NP = 100000
SEED = 0


def crossing(acc, level):
    i = np.nonzero(acc >= level)[0]
    return int(i[0]) + 1 if i.size else None


def is_prime(x):
    return x > 1 and all(x % q for q in range(2, int(x ** .5) + 1))


def factor(n):
    out = []
    m = n
    q = 2
    while q * q <= m:
        while m % q == 0:
            out.append(q)
            m //= q
        q += 1
    if m > 1:
        out.append(m)
    return out


def divisor_count(n):
    return sum(1 for d in range(1, n + 1) if n % d == 0)


def phi_over_n(n):
    f = set(factor(n))
    v = n
    for q in f:
        v = v // q * (q - 1)
    return v / n


def shifts(root):
    """Per-modulus mean of log10(epoch at 99 percent) - log10(epoch at 70 percent)."""
    fs = glob.glob(os.path.join(root, '**', 'trace.npz'), recursive=True)
    fs.sort(key=lambda f: 0 if 'stageb' in f.lower() else 1)
    seen = set()
    acc = {}
    for f in fs:
        p = os.path.normpath(f).split(os.sep)
        if 'data' not in p:
            continue
        rid = p[len(p) - 2 - p[::-1].index('data')]
        if rid in seen:
            continue
        m = PAT.search(rid)
        if not m:
            continue
        try:
            z = np.load(f)
            if 'val_acc' not in z.files:
                continue
            v = np.asarray(z['val_acc'], float)
        except Exception:
            continue
        if v.size <= 1:
            continue
        seen.add(rid)
        a = crossing(v, LOW)
        b = crossing(v, HIGH)
        if a is None or b is None:
            continue
        n = int(m.group(1))
        acc.setdefault(n, []).append(math.log10(b) - math.log10(a))
    return {n: (float(np.mean(v)), len(v)) for n, v in acc.items()}


def ranks(x):
    x = np.asarray(x, float)
    order = x.argsort()
    r = np.empty(len(x), float)
    r[order] = np.arange(len(x), dtype=float)
    # average ties
    vals, inv, counts = np.unique(x, return_inverse=True, return_counts=True)
    for i, c in enumerate(counts):
        if c > 1:
            m = inv == i
            r[m] = r[m].mean()
    return r


def spearman(x, y):
    rx, ry = ranks(x), ranks(y)
    rx = rx - rx.mean()
    ry = ry - ry.mean()
    den = math.sqrt(float((rx ** 2).sum()) * float((ry ** 2).sum()))
    return float((rx * ry).sum() / den) if den else 0.0


def perm_test(x, y, nperm=NP, seed=SEED):
    rho = spearman(x, y)
    rng = np.random.default_rng(seed)
    y = np.asarray(y, float)
    hits = 0
    for _ in range(nperm):
        if abs(spearman(x, rng.permutation(y))) >= abs(rho) - 1e-15:
            hits += 1
    return rho, (hits + 1) / (nperm + 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', default='.')
    ap.add_argument('--width-rows', default='width2_rows.json')
    ap.add_argument('--permutations', type=int, default=NP)
    a = ap.parse_args()

    S = shifts(a.root)
    if not S:
        print('no traces found under %s' % a.root)
        return 1
    if not os.path.exists(a.width_rows):
        print('width rows not found: %s (run analysis/analyze_width2.py . --json-out %s)'
              % (a.width_rows, a.width_rows))
        return 1
    wr = json.load(open(a.width_rows, encoding='utf-8'))
    wsum = {}
    for row in wr:
        wsum.setdefault(row['n'], []).append(math.log10(row['w']))
    wmean = {n: float(np.mean(v)) for n, v in wsum.items()}

    mods = sorted(n for n in S if not is_prime(n) and n in wmean)
    print('composites with a shift and a width: %d of %d' % (
        len(mods), sum(1 for n in S if not is_prime(n))))
    print('\n%-5s %5s %8s %6s %6s %6s %9s %9s' % (
        'n', 'runs', 'shift', 'divs', 'pf', 'lpf', 'phi/n', 'meanlogw'))
    for n in sorted(S):
        sh, k = S[n]
        f = factor(n)
        print('%-5d %5d %+8.4f %6d %6d %6d %9.4f %9.4f' % (
            n, k, sh, divisor_count(n), len(set(f)), max(f), phi_over_n(n),
            wmean.get(n, float('nan'))))

    cols = [
        ('divisor count', [divisor_count(n) for n in mods]),
        ('number of distinct prime factors', [len(set(factor(n))) for n in mods]),
        ('number of prime factors with multiplicity', [len(factor(n)) for n in mods]),
        ('largest prime factor', [max(factor(n)) for n in mods]),
        ('phi over n', [phi_over_n(n) for n in mods]),
        ('mean log width', [wmean[n] for n in mods]),
    ]
    y = [S[n][0] for n in mods]
    print('\nSpearman rank correlation with the 70->99 shift, over the %d composites' % len(mods))
    print('permutation test, %d permutations, seed %d, two-sided' % (a.permutations, SEED))
    print('%-45s %8s %8s %s' % ('descriptor', 'rho', 'p', 'survives 0.05'))
    for name, x in cols:
        rho, p = perm_test(x, y, a.permutations, SEED)
        print('%-45s %+8.4f %8.4f %s' % (name, rho, p, 'YES' if p < 0.05 else 'no'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
