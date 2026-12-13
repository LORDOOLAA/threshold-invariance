# Corrections

## 12 December 2026, 19:25 EET: the coverage figure in the 94 percent pre-registration is wrong

`prereg/threshold-94.md` states that coverage is "15 of the 20 moduli, 4 primes and 11 composites", and names five moduli as carrying no usable traces: 121, 125, 135, 138 and 143.

The second half of that is wrong for 125. Modulus 125 does contribute runs to the analysis sample, eight of them. Running leave-one-modulus-out at 19:21 on 12 December, after the pre-registration and after the 94 percent measurement, printed a row for 125, which is only possible if 125 is in the fitted sample.

The correct figures are:

- 16 of the 20 moduli are represented, not 15.
- 4 primes and 12 composites, not 4 and 11.
- Modulus 125 is present but thin, at eight runs, and should be described that way rather than as absent.
- Moduli 121, 135, 138 and 143 carry no usable traces and are genuinely absent.

What is not changed: the prediction in `prereg/threshold-94.md`, its interval, the hit rule, the falsifier, and the 94 percent measurement that scored against them. None of those depend on the coverage count. This is a descriptive error in a scope paragraph, corrected after the fact and recorded here rather than edited silently into a document that carries a timestamp.

The origin of the error is worth recording. The coverage sentence was written from a census of `trace.npz` files per modulus, which found eight files for 125 and was read as "effectively absent". Eight files is enough to place 125 in the sample when its runs reach every threshold, which some of them do. Counting files is not the same as counting the runs that survive into the fitted sample, and the sentence should have been written from the latter.

## 12 December 2026, 21:37 EET: how the 94 percent coverage correction was actually made

The entry above says the coverage correction was "recorded here rather than edited silently into a document that carries a timestamp". That sentence is wrong about what happened, and the record should say so rather than leave it standing.

The corrected coverage paragraph was written into `prereg/threshold-94.md` itself. The path was deleted and rewritten several times in fifteen minutes. The sequence, read from the repository:

- `9d054663` at 18:50:08 EET, the first commit, adds only a README that already points at `prereg/threshold-94.md`.
- `ccb964e7` at 18:50:57 EET adds that file, 84 lines. The prediction first exists here.
- `5b206fa7` at 18:58:33 EET deletes it, while a corrected copy was being uploaded.
- `e474ab33` at 18:59:16 EET adds the corrected file under the temporary path `prereg/4-threshold-94.md`, 86 lines.
- `844c952a` at 19:00:09 EET adds the same corrected file again, as `prereg/7-threshold-94.md`, a duplicate upload of identical content.
- `026e5853` at 19:05:12 EET renames `4-threshold-94.md` to `threshold-94.md`, with no change in content.
- `70c3fe1f` at 19:05:51 EET deletes the duplicate `7-threshold-94.md`.

All seven are web-interface commits carrying GitHub's own committer signature, so their timestamps are GitHub's and are covered by that signature.

What the replacement changed is one paragraph: the closing scope statement, which in `ccb964e7` said coverage was 15 of the 20 moduli and named three as untraced, and in the current file names five. Nothing above that paragraph differs. The predicted g of +0.0739 with interval [+0.0349, +0.1128], the other four predicted coefficients, the hit rule and the falsifier are byte-identical between `ccb964e7` and the current file, which any reader can confirm by diffing the two.

The repository does not record when the 94 percent measurement was run, so on its own it cannot say whether the correction came before or after it. That measurement is recorded outside the repository: the message that both creates the script computing a 94 percent crossing and runs it, together with the output it produced, was recorded at 18:52:47 EET. The replacement at 18:58 to 19:05 therefore came after the measurement, and that is why this entry exists. The correction should have gone through this file at the time, and it did not.

The same timestamps bear on the interval between the prediction and the measurement, which is the question a reader will actually ask. The repository establishes that the prediction was committed at 16:50:57Z. The run that produced the 94 percent result is the message recorded at 18:52:47 EET, one minute fifty seconds later. The order of the two is what those records show, and the interval is very short. The two timestamps come from different systems and therefore different clocks, so a margin of under two minutes should be read with that in mind; the six to thirteen minute margin on the replacement does not depend on it. The paper states the interval as short rather than treating it as insulation.

## 12 December 2026, 21:57 EET: the coverage paragraph in the pre-registration was never actually corrected

Both entries above can be read as saying the coverage sentence in `prereg/threshold-94.md` now reads correctly. It does not. The file at HEAD still says "Coverage is 15 of the 20 moduli, 4 primes and 11 composites", and it still lists 125 among the moduli that carry no usable traces.

The replacement made at 18:59 changed "three untraced" to "five untraced" and left the count at 15, which is the opposite of the correction the first entry describes. The correct statement is that 16 of the 20 moduli are represented, four primes and twelve composites, with 125 present but thin at eight runs and 121, 135, 138 and 143 absent. That is what the refit sample shows, and it is what the paper says.

The pre-registration is left as it stands rather than edited a third time, because editing a document that carries a timestamp is the thing this file exists to prevent. A reader should take the coverage figure from this entry rather than from the pre-registration.


## 13 December 2026, 18:02 EET: the Appendix A descriptor sentence is wrong for mean log transition width

Appendix A of the draft says the per-modulus crossing shift "correlates with divisor count, with the number of
prime factors, with the largest prime factor, with phi over n and with mean log width, and none of those five
rank correlations survives a permutation test over the moduli". That is right for the first four and wrong for
the fifth.

`analysis/descriptor_correlations.py`, published in this commit, computes the shift the way Appendix A defines
it (mean over complete validation runs of log10 of the epoch at 99 percent minus the same at 70 percent), the
five descriptors, the Spearman rank correlation over the twelve composites, and a permutation test over the
moduli (100,000 permutations, seed 0, two-sided). On this sample:

| descriptor | rho | p |
|---|---:|---:|
| divisor count | +0.458 | 0.135 |
| number of distinct prime factors | +0.351 | 0.267 |
| number of prime factors with multiplicity | +0.252 | 0.434 |
| largest prime factor | -0.025 | 0.942 |
| phi over n | -0.217 | 0.502 |
| mean log transition width | +0.748 | 0.007 |

Four of the five do not survive. Mean log transition width survives at rho +0.748, p 0.007 with the
script's default 100,000 permutations (0.008 at 20,000), which is the same finding either way.

This is not an artefact of one implementation choice. Five variants of the width quantity were tried: the mean
of log10 of the grid-search transition width over every fitted run, the same over only the runs that enter the
shift, log10 of the mean width, the mean width itself, and the median log width. The correlation holds at rho
+0.726 to +0.748 with p 0.008 to 0.010 in all five (20,000 permutations each; the script's default 100,000 gives
p 0.007 to 0.009), and every width row in `width2_rows.json` already passes the
paper's own r2 0.85 floor (the range is 0.863 to 0.999), so the floor does not select a different set.

A sixteen-moduli reading is not the one the sentence is about, and it would be misleading. For a prime modulus
the divisor count is 2, the largest prime factor is the modulus itself and phi over n is near 1, so correlating
against the shift across all sixteen moduli mostly re-measures the prime-composite separation. Over the sixteen
all five descriptors come out significant, at p between 0.0004 and 0.018, which is that separation reappearing
rather than a finding about composites. The appendix sentence is explicitly about the twelve composites.

The surviving correlation is not a problem for the paper. Section 6 already reports that the fitted transition
width accounts for about three quarters of the class difference, so a width correlation inside the composites is
that same quantity showing up again rather than a competing explanation. What it does mean is that the appendix
cannot say no descriptor predicts which composite is late: width does, and the appendix should say so.

What changes: the Appendix A sentence becomes four of the five not surviving, with mean log transition width
surviving at rho +0.748, p 0.007. The draft text is being changed separately. No number in the tables, no
verdict, and no pre-registration changes.

The original descriptor script was never published, so this entry rests on a reimplementation from the
appendix's own description. If the original used a different width quantity, the correlation above is the
quantity to compare it against.
