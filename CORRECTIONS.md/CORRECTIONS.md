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
