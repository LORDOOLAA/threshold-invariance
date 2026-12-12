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

