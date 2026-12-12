# threshold-invariance

Pre-registrations for the threshold-invariance work.

The first is [prereg/threshold-94.md](prereg/threshold-94.md), committed before any 94 percent crossing was extracted.

## Reproduction

The scripts that produced the numbers in the paper are in `analysis/`. They are published exactly as they were run, including the local default paths hard-coded in them, and deliberately not tidied: these are the copies that generated the paper's numbers rather than a cleaned-up version of them.

Run order:

1. `analysis/gc_threshold_refit.py` builds the level table: the five exponents (alpha, nu, g, a, b) at each threshold, the per-run crossing epochs, the class shift and its ratio. It checks the crossing epochs it reads from the traces against the ones the ledger records at 98 and 99 percent, and stops if they agree on less than 99 percent of comparisons.
2. `analysis/gc_threshold_94.py` and `analysis/gc_threshold_92.py` are the same refit with the held-out level added to `TH`. They produce the 94 percent and 92 percent held-out levels.
3. `analysis/analyze_width.py` and `analysis/analyze_width2.py` produce the width asymmetry. Both fit a sigmoid in log-step to each run's per-epoch accuracy curve and extract a centre and a width per curve; `analyze_width2.py` does the same fit by grid search over the whole curve at 0.70, 0.95 and 0.99.
   `analyze_width.py` (the log-odds fit) is the alternative estimator to `analyze_width2.py` (the grid-search fit). On these curves it reaches at most r2 0.88, with a median of 0.67, so at its default `--min-r2 0.90` it fits no runs and prints "no fittable runs". That is why the paper reports the grid-search fit, and discloses the log-odds width ratio of about 1.10 as a qualification. Running the other script gives a different number, not an error.
4. `analysis/width_ratio_boot.py` puts a cell-level bootstrap interval on the composite/prime width ratio and on the unexplained fraction 1 - W/S. Run `analysis/analyze_width2.py` first with `--json-out`, from the directory that holds `traces/`: `python analysis/analyze_width2.py . --json-out width2_rows.json`. Then run `python analysis/width_ratio_boot.py width2_rows.json` (the argument defaults to `width2_rows.json` in the working directory). The script also reads `ledger_stageA.jsonl`, `ledger_stageB.jsonl` and `gc_threshold_refit.py` from the working directory, and it opens the latter by bare name, so copy `analysis/gc_threshold_refit.py` into the directory you run it from. It runs the refit's own `main()` unchanged to get the shift sample. It resamples cells (modulus, width pair), 1,000 resamples, seed 0.
5. `analysis/pairs.py` produces the paired contrasts and the leave-one-modulus-out table.
6. `analysis/gc_boot2.py` produces the two-level bootstrap.

Inputs:

- `ledger_stageA.jsonl` and `ledger_stageB.jsonl`, the run ledgers. They are public in [LORDOOLAA/grokking-composite](https://github.com/LORDOOLAA/grokking-composite) under `data/`; copy or symlink them into the working directory before running anything.
- The per-run trace archives (`trace.npz`). They are in this repository under `traces/`, added in commit b948b39: 4,803 files, 39,617,906 bytes (about 38 MB). Each one sits at `<branch>/runs/<run_id>/data/.../trace.npz`, with the run id as the path component immediately before `data`: the scripts take the run id from that position and join the traces to the ledgers on it. Keep that layout if you move them.
- `analyze_width.py` and `analyze_width2.py` take the trace roots as positional arguments, for example `python analysis/analyze_width.py <root>`.

Where the scripts look:

`gc_threshold_refit.py`, `gc_threshold_94.py`, `gc_threshold_92.py`, `pairs.py` and `gc_boot2.py` look for validation traces under `C:\Research Paper` first and fall back to the current working directory only if that search finds no validation traces. On another machine, run them from a directory that contains the traces. The intended path is to clone this repository and `LORDOOLAA/grokking-composite`, copy or symlink `ledger_stageA.jsonl` and `ledger_stageB.jsonl` from the latter's `data/` into the root of this repository, and run the scripts from that root, where `traces/` is found by the current-directory fallback. They look for the ledgers under `C:\Users\DELL\Downloads\gc`, then `C:\Research Paper`, then the current directory, and use the first of those that has them.
