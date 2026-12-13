# MANIFEST

Purpose: one inventory of every file the paper depends on, across `LORDOOLAA/threshold-invariance` and `LORDOOLAA/grokking-composite`, so a reader can check that what they cloned is what the numbers were computed from.

Generated 2026-12-13 18:04 EET against these exact commits, each cloned fresh from `main`:

- `threshold-invariance` at `7c17f09699836a96a714d736971746777a1df262`
- This file was committed on top of that commit, so it is not listed in its own table.
- `grokking-composite` at `87e2649f71fbb77b0bd66ba776fa65727fe0f486`

Regeneration: for `threshold-invariance`, `python analysis/bundle_hashes.py` gives a SHA-256 inventory of that checkout (it also lists every trace file and carries a stale "missing" list, see the gaps below). The `grokking-composite` entries were computed directly from a fresh clone, by hashing each file as read from the working tree and from `git show HEAD:<path>` and requiring the two to agree. "Introduced by" is the first commit that added the path (following renames); "Last changed by" is the latest commit that touched it (following renames), each shortened to 8 characters.

## Traces

`traces/` in `threshold-invariance` holds 4,803 `trace.npz` files, 39,617,906 bytes in total, all added in commit `b948b390ee9b7cf6915fdcf435a82c77b0a037eb`. Per-file hashes are omitted because git already carries them (each file is a content-addressed blob in that commit). Layout: `<branch>/runs/<run_id>/data/.../trace.npz`.

## threshold-invariance

| Repository | Path | Bytes | SHA-256 | Introduced by | Last changed by | Role |
|---|---|---:|---|---|---|---|
| threshold-invariance | `.gitattributes` | 13 | `d70441d335e93f8423c24af1fad4cd1a4113810dd41229bc65fe40b6f5e46508` | `b948b390` | `b948b390` | Marks *.npz as binary |
| threshold-invariance | `CORRECTIONS.md` | 9227 | `701834903b943b315bc48260743cb6412682c8f8a5457737a42940f3f521b0f5` | `6fb2a3e0` | `7c17f096` | Correction record: the 19:25 coverage entry, the entry on how that correction was made, and the entry recording that the coverage paragraph in the pre-registration was never actually corrected. The path was added by b9984893 (replacing the stray directory); the first entry dates from 6fb2a3e0, which git follows across the replacement; and the 13 December entry recording that the Appendix A descriptor sentence is wrong for mean log transition width |
| threshold-invariance | `README.md` | 10535 | `efbfbfee38c44d1fc568be8218bb8ad832c43101329548f42e2f3ad48759667b` | `9d054663` | `7c17f096` | Reproduction instructions |
| threshold-invariance | `analysis/analyze_width.py` | 6878 | `f80a22d3d179b8804975dfd866c322183e77eb4b0d3e22db811c98b9f4363623` | `ab61df3e` | `ab61df3e` | Width asymmetry, log-odds line fit per run (alternative estimator; fits no runs at its default r2 0.90) |
| threshold-invariance | `analysis/analyze_width2.py` | 5173 | `0811c2e94f659a2be0e4e2c93251614b596e937a91d54c00d1997f7e553b3961` | `ab61df3e` | `ab61df3e` | Width asymmetry, grid-search fit; its --json-out file is the width-rows generator |
| threshold-invariance | `analysis/bundle_hashes.py` | 4868 | `9f73b3ab3364db69d42b814f71f214fc9c3f43b041b33161b3f87ee0a65a618c` | `3f774f20` | `c96ca7c8` | Per-repository SHA-256 inventory for this repository |
| threshold-invariance | `analysis/descriptor_correlations.py` | 5833 | `0639aa692d47c6a3acd1eafd84e44a34bd7dfcdd9df9605a21ea2c3aea67e147` | `7c17f096` | `7c17f096` | Descriptor correlations of Appendix A: the per-modulus 70 to 99 percent shift, five descriptors, Spearman rank correlations over the twelve composites and a permutation test over the moduli; mean log transition width survives at rho +0.748, p 0.008, which CORRECTIONS.md records |
| threshold-invariance | `analysis/gc_boot2.py` | 5302 | `e428c64ebec7be01ba48f5910c07616f62443a71b76a2e691e565f95a6977db3` | `921f3bd7` | `a71f4014` | Two-level bootstrap |
| threshold-invariance | `analysis/gc_threshold_88.py` | 7581 | `ab7d0084583484ea2db6b52953f32e7273c0c2160d995d31057ab4f550194c59` | `7650fcde` | `7650fcde` | Same refit with the held-out 88 percent level (TH has 70,85,88,90,95,98,99); fits each exponent on the logit of the level over 70,85,95,98,99 and scores the measured exponents against the intervals in prereg/threshold-88.md |
| threshold-invariance | `analysis/gc_threshold_92.py` | 6489 | `be9ffc552bbddae6f6bc58c9840b73ea611869769a4a2a0eb0e34b3c51f19002` | `ab61df3e` | `ab61df3e` | Same refit with the held-out 92 percent level (TH has 70,85,90,98,99,92) |
| threshold-invariance | `analysis/gc_threshold_94.py` | 6492 | `5eea6f01bca928110c12963eda1bc355fb5e3be3ba22033292f824b80882c799` | `ab61df3e` | `ab61df3e` | Same refit with the held-out 94 percent level added to TH |
| threshold-invariance | `analysis/gc_threshold_refit.py` | 6484 | `f63a6a3e4eff74f7987c2fde99fe47c32c1582d3e821d09c46c030efff98fd55` | `ab61df3e` | `ab61df3e` | Six-level (70,85,90,95,98,99) threshold table: exponents alpha, nu, g, a, b per level, class shifts and ratio |
| threshold-invariance | `analysis/gc_trainval_split.py` | 6618 | `a87947433d15d4d5b387233ede455159af98f4ca02bec059956d46c4ef5ad383` | `69c5a667` | `69c5a667` | Split of the movement in g between the fitting curve and the generalisation gap, on the refit's own sample and fit; the gap is the per-run difference of the base-ten crossing epochs, so the fitted coefficient splits exactly |
| threshold-invariance | `analysis/loo_calibrated_interval.py` | 12737 | `81cc58fbe3751a9a1d57b6ea6d68b87c7c0667440f24e69b84e6e263e31e8da9` | `f827c6a3` | `f827c6a3` | Calibrated prediction intervals for the held-out levels from leave-one-level-out residuals on each level's five fit levels, replacing the 1.32 factor; scored beside the frozen intervals and beside a coefficient held constant across the fit levels |
| threshold-invariance | `analysis/pairs.py` | 5731 | `5d7cfd186f6db70b7a730ebf8703d0fce32d5eff5130075fa4f49e3bb638b86b` | `921f3bd7` | `7a78f846` | Paired contrasts and leave-one-modulus-out; fits the six used levels 70, 85, 90, 95, 98 and 99 percent, so the contrasts are the five steps the paper reports plus the 70 to 99 endpoint |
| threshold-invariance | `analysis/prediction_interval.py` | 9798 | `7c044ec5fc6f3f0b77153f36a0be3d23fd105e3a074d4931b411531b994afd2d` | `28d19631` | `28d19631` | Reconstruction of the prediction intervals the 88 and 94 percent pre-registrations describe, printed beside the frozen intervals so the disclosed narrowing can be read off; the original implementation is in neither repository |
| threshold-invariance | `analysis/width_by_threshold.py` | 5644 | `1c1782cae3444ec6f87c03773728287ac807ae3007cfc27db3a490341ea34206` | `a7aa188c` | `a7aa188c` | Span sensitivity of the unexplained fraction F = 1 - W/S over cumulative spans from 70 percent, and its non-monotonicity in the endpoint; reads width2_rows.json and runs the refit for the crossing matrix |
| threshold-invariance | `analysis/width_ratio_boot.py` | 2564 | `c1622a1f5455162ca60144e36ad7609321eae33af83cebb5927033f1eb5182d4` | `222f94fe` | `222f94fe` | Cell-level bootstrap for the width ratio and the unexplained fraction; reads width2_rows.json |
| threshold-invariance | `prereg/threshold-88.md` | 4810 | `9639f08cfbfcd9ed03855af35e8f57a9d66a236cbd17f750e209b6acafc3186a` | `3c8771d3` | `3c8771d3` | Pre-registration of the 88 percent held-out test |
| threshold-invariance | `prereg/threshold-94.md` | 4999 | `207217dfbe10952d585eea8bd8ec9388a9674f355d73de91878a08dc4384e210` | `e474ab33` | `026e5853` | Pre-registration of the 94 percent held-out test (introduced as a different path name; see Introduced column) |

## grokking-composite

### Ledgers

| Repository | Path | Bytes | SHA-256 | Introduced by | Last changed by | Role |
|---|---|---:|---|---|---|---|
| grokking-composite | `data/environment_stageA.jsonl` | 3372 | `7f397367bc8a15121b398cf49f41381d53e88a21d1135c010128c809303a2b74` | `65d221d1` | `7250f6a7` | Hardware and library record for the Stage A runs |
| grokking-composite | `data/ledger_stageA.jsonl` | 405774 | `c52d8503f3276d777de1a07249a446f9778df22ba5822e97c8339e64172f1a51` | `65d221d1` | `7250f6a7` | Stage A run ledger (read by the refit scripts) |
| grokking-composite | `data/ledger_stageB.jsonl` | 1520979 | `dd4f4e9c3fc81e960800077f1a3b96ef3207171479d0bf3db0253df5adc1a995` | `65d221d1` | `7250f6a7` | Stage B run ledger (read by the refit scripts) |
| grokking-composite | `data/ledger_stageD.jsonl` | 1582031 | `53548fa6acbe40608b09c725b3eb760f684a3ef157723170624041552e914097` | `65d221d1` | `8844a74d` | Stage D run ledger (not read by any threshold-invariance script) |

### Run-producing pipeline

| Repository | Path | Bytes | SHA-256 | Introduced by | Last changed by | Role |
|---|---|---:|---|---|---|---|
| grokking-composite | `pipeline/README_KAGGLE.md` | 7674 | `e3111cd66de2e1ae32db814915c68fce448aa8c19bf930c999a41ece193b3180` | `65d221d1` | `65d221d1` | Stage B Kaggle run sheet |
| grokking-composite | `pipeline/analyze.py` | 18370 | `158bfe7d8622279645d487a626ca01ca95ab539a1ea01117bf83db7ffcf9ffb1` | `65d221d1` | `65d221d1` | Pre-registered estimators |
| grokking-composite | `pipeline/kaggle_driver.py` | 19112 | `d0de2d8887c72b685577351b588fc7ccad9d1dcbe4ba6d55bf834ad7f54c4286` | `65d221d1` | `65d221d1` | Kaggle port of the Stage B driver |
| grokking-composite | `pipeline/law.py` | 2875 | `c0214571d1249145c7dcc085ce3c3a888c0c12f047b87b703cff5e6855371006` | `65d221d1` | `5a893d20` | Published law constants |
| grokking-composite | `pipeline/runner.py` | 13161 | `ce27eb019693b8b826f865194ffd8f50c8e595444d07d00258211cd6e8caae0f` | `65d221d1` | `65d221d1` | Resumable driver; runs the reference training code as a subprocess and writes the ledger |
| grokking-composite | `pipeline/stageb_kaggle.ipynb` | 5234 | `fab2aa9b862c6d33c36ab2af1cac267eb806678b69bf5c87389175c28b41a85e` | `65d221d1` | `65d221d1` | Kaggle notebook for the Stage B run |
| grokking-composite | `pipeline/timing.py` | 1052 | `e2bf9255025017f48d87bdd2f334f1747314af69dffdc749de0bbbd1b05b8897` | `65d221d1` | `65d221d1` | Prints wall time per run from a ledger and projects total time |
| grokking-composite | `pipeline/verify_stageB.py` | 17190 | `fb0f4b9bf74a10b7ba72e29de4a740668ca3a39e1132cbd88df17be4c213b698` | `65d221d1` | `65d221d1` | Integrity check of a results folder before the numbers are used |

### Analysis code

| Repository | Path | Bytes | SHA-256 | Introduced by | Last changed by | Role |
|---|---|---:|---|---|---|---|
| grokking-composite | `code/__pycache__/an_stageB.cpython-310.pyc` | 18412 | `5bf7252e19771a31333213e97b6343996797062cb6731368aa83496686318d35` | `8844a74d` | `2c6cd7f2` | Stray compiled file |
| grokking-composite | `code/__pycache__/figdata.cpython-310.pyc` | 7958 | `023487dbbe4d4e38d7cc7a7216839ce6a969e2edd20336e120bf6f1ec55c6c23` | `8844a74d` | `2c6cd7f2` | Stray compiled file |
| grokking-composite | `code/__pycache__/keff.cpython-310.pyc` | 23193 | `4d629316de444254449d1e49d5c457ebeaa7b6db7e9f2428c0a81f368abe4de4` | `8844a74d` | `2c6cd7f2` | Stray compiled file |
| grokking-composite | `code/__pycache__/makefigs.cpython-310.pyc` | 13662 | `b5aa4c34c9deb398ab33099ec4ebd60efb2bd1afe351a3df77f7cca2a23a830e` | `8844a74d` | `2c6cd7f2` | Stray compiled file |
| grokking-composite | `code/an_stageB.py` | 13025 | `1efe101284567f67fa68e3541ff53812b4755b5b177b563e5e3ed81950f316ff` | `65d221d1` | `8844a74d` |  |
| grokking-composite | `code/an_stageB2.py` | 6531 | `bce7e6df52914c5c1628b1f0a2e737f29bfc6f0fa31c0a1f9ed1efbcced90945` | `65d221d1` | `8844a74d` |  |
| grokking-composite | `code/figdata.py` | 7160 | `9c3bdb3f0308591b206123ed77b602c17e680d6485d3d9c37096ab7d1bd801eb` | `65d221d1` | `8844a74d` |  |
| grokking-composite | `code/fixfigs.py` | 5933 | `c6a1d86d6c8e7487e3e373fd53242054186b5e7e80c7f49befe67d96d80f7e6c` | `65d221d1` | `a81268b3` |  |
| grokking-composite | `code/keff.py` | 22143 | `a3b651165df3e3ea706254550bb2b200dbbc5e7dd9bc143be5ecbf1d51019f9d` | `169df194` | `8844a74d` |  |
| grokking-composite | `code/levels.py` | 3313 | `f562e8ca7649b7c4f0d7c53c3b7dfdf8c30d5e10df593abf6bb5695d7cc54c52` | `169df194` | `8844a74d` |  |
| grokking-composite | `code/makefigs.py` | 11476 | `39b599021809086b1dc8f27110ef91613ca3a8cd5c9cf2f2a5fd302be8a4c658` | `65d221d1` | `5c368216` |  |
| grokking-composite | `code/mktables.py` | 10213 | `8b74e201ee155031340ec86eef2f08407c4cd08f501b5d9aa72739ab6031ade4` | `65d221d1` | `f1fb0a94` |  |
| grokking-composite | `code/sens.py` | 12988 | `34534379a3abeecfc953f40bfe925d84a4673f2624501aee031cd7cd1b22c566` | `65d221d1` | `c0e068b0` |  |
| grokking-composite | `code/sens_cross.py` | 16192 | `bf39e438358e3fe3dc34e5ea01d62f2c6dfa58de3fcb3ead5f8191b0bb8dcbbd` | `65d221d1` | `c0e068b0` |  |
| grokking-composite | `code/speccurve/MASK.npy` | 5888 | `dced39f7f4acf466f224c13674cc22edde7bc1b14cf9bfec634cef923defd6ab` | `7250f6a7` | `8844a74d` |  |
| grokking-composite | `code/speccurve/R.npy` | 46208 | `7a3a842b7630e3cbf70a829d80f9eaa5809cb65a58c4ce44f0bc9cdce4a1e532` | `7250f6a7` | `8844a74d` |  |
| grokking-composite | `code/speccurve/README.md` | 2743 | `9b3a41ae3048fc42b4c6ed520121697e231cddba6fd7e870825f38f05d37ae4a` | `7250f6a7` | `5a893d20` |  |
| grokking-composite | `code/speccurve/curve_out.json` | 4583 | `b542eedf61ca2f04c1c387faa56e5b05b32ae3821c85748493f778ceae013796` | `5a893d20` | `2c6cd7f2` |  |
| grokking-composite | `code/speccurve/sc.py` | 7504 | `d7ba1de32b6941b6de47324937c0a16f395a1adb7d35d963618af3941961546a` | `7250f6a7` | `8844a74d` |  |
| grokking-composite | `code/speccurve/sc2.py` | 8678 | `b587d382283b95d4a9c3e5862f53086480cef0a4c4cf784fe1f2e918d6ae6db9` | `7250f6a7` | `7420f04d` |  |
| grokking-composite | `code/speccurve/specs.json` | 66178 | `fc14e44a794b9a08d23e0cce304047c0812174bb673daaf60db400506f66b770` | `7250f6a7` | `8844a74d` |  |
| grokking-composite | `code/speccurve/tab_levels.tex` | 812 | `fb4cdc2ea3b2670f87b1f6387ad345ef6441ddc35c86d233ce7521bebdd08fce` | `5a893d20` | `8844a74d` |  |
| grokking-composite | `code/speccurve/tab_oneway.tex` | 379 | `19338888e598d4ebea2244a8cbef179a1e2c1c83c32189a6beca04398841be94` | `5a893d20` | `8844a74d` |  |
| grokking-composite | `code/split_test.py` | 6248 | `f6dd85960c067d9c6b3c98f65526d5fee5f38248965be2fd834f63fc01ac597a` | `169df194` | `169df194` |  |

### Pre-registration

| Repository | Path | Bytes | SHA-256 | Introduced by | Last changed by | Role |
|---|---|---:|---|---|---|---|
| grokking-composite | `prereg/baseline.md` | 9779 | `dd3e296ff6035adfaa7982b0e83b2a09640efc1ec023df131966d8529eebdd00` | `47552506` | `65d221d1` |  |
| grokking-composite | `prereg/predictions.md` | 8950 | `e3281ee43b1259453fe81af6126886800b021a96e108201360a842436220a3f1` | `0f4af06b` | `65d221d1` |  |

### Paper source and table sources

| Repository | Path | Bytes | SHA-256 | Introduced by | Last changed by | Role |
|---|---|---:|---|---|---|---|
| grokking-composite | `paper/main.aux` | 20249 | `e514a6192ce5c3f29cf40b24bf75abfefb53b8f5abd2402b4412614c57385130` | `c4fc13b9` | `2c6cd7f2` |  |
| grokking-composite | `paper/main.log` | 14113 | `ff84d343725370ceef74a7f59d767418b9c7858bce441cfb04a0328ba0973b3b` | `c4fc13b9` | `2c6cd7f2` |  |
| grokking-composite | `paper/main.pdf` | 576749 | `05867d1b9bdcc16bb38a648fa8a213563791dc76bcb3da7d6ea20666c9c36091` | `cda2a95f` | `87e2649f` | Compiled paper as deposited |
| grokking-composite | `paper/main.tex` | 93673 | `8978c232871695e473c1405817cd993738b1fcbb8c211cbb3a22fcf7f2bb0857` | `42a3c965` | `4aef90ad` | LaTeX source of the paper as deposited in this repository (earlier paper, see gaps) |
| grokking-composite | `paper/tab/t1.tex` | 4126 | `805ab04a75e4a62a0681f1aecd91c09bb2f8b9a457e5033425f3f2f5eccdca24` | `65d221d1` | `c4fc13b9` |  |
| grokking-composite | `paper/tab/t1_generated.tex` | 4393 | `5236cbe4277e7749350797ea49a08c37ba06763a1109fa04b00de7fbde359f95` | `65d221d1` | `c4fc13b9` |  |
| grokking-composite | `paper/tab/t2.tex` | 1619 | `f99d855d253805150d2a355aba1f367bd360da4740a9ed9b7967ba232d86fb7a` | `65d221d1` | `c4fc13b9` |  |
| grokking-composite | `paper/tab/t3.tex` | 891 | `57a34cbdef68abeb23518a5904e1581014cf33f1fd4d3af412a28c321af97287` | `65d221d1` | `da1645b5` |  |
| grokking-composite | `paper/tab/t4.tex` | 2854 | `ba3046609d5803c5bc66c4c3e8a15b1c13c14fb3881e0b1aac23b74523a3905a` | `65d221d1` | `c0e068b0` |  |
| grokking-composite | `paper/tab/t5.tex` | 1832 | `9f5ae64bb565faf5f3b139ef8b8c2d3a6916cb2951ded6615bc9291b2d7f009f` | `65d221d1` | `c0e068b0` |  |
| grokking-composite | `paper/tab/t6_component.tex` | 2571 | `62cb82f51195e116e0c969728885f5bd880b3b95193742d58d0f41f67455c53f` | `7250f6a7` | `7250f6a7` |  |
| grokking-composite | `paper/tab/t7.tex` | 1900 | `fcee1ea3302421b1e193944ddcaba4b2d6dd2c3a511cbcf498cb0246e1cba47b` | `169df194` | `c4fc13b9` |  |

### Paper figures

| Repository | Path | Bytes | SHA-256 | Introduced by | Last changed by | Role |
|---|---|---:|---|---|---|---|
| grokking-composite | `paper/fig/f0_construction.pdf` | 17946 | `32865da27984710ee53fbc0b3c9a00c7e3c44be337d8276e30efc8bcdeae9d6b` | `7250f6a7` | `7250f6a7` |  |
| grokking-composite | `paper/fig/f0_construction.png` | 88354 | `200840e02d3eef4ef916fe5730b70f8957eaee9c1b13378a0b77b2c1e6e00c49` | `7250f6a7` | `7250f6a7` |  |
| grokking-composite | `paper/fig/f1_mechanism.pdf` | 27545 | `f578f7101b924bda9b87f54fc42d3655a424e3acc192d0e127ac7c91c26b373d` | `65d221d1` | `2c6cd7f2` |  |
| grokking-composite | `paper/fig/f1_mechanism.png` | 253928 | `c343c5717d43cfe485452f56dc7bda6ba9a0375cb683fb13f7789359f2bb8d0c` | `65d221d1` | `c4fc13b9` |  |
| grokking-composite | `paper/fig/f2_against_law.pdf` | 23872 | `82cabcf4d0b1f3396db72ce6c11a1b103f81f76782cf351c8277c650f71cef09` | `65d221d1` | `2c6cd7f2` |  |
| grokking-composite | `paper/fig/f2_against_law.png` | 132847 | `41ac5d1242dee87b314b3fd52e5418ccf3a76ee780da2bbcd8c8b9b55efdad8f` | `65d221d1` | `c4fc13b9` |  |
| grokking-composite | `paper/fig/f3_attribution.pdf` | 21976 | `3a4ae8aa5c20a816935b75fa7eb7efbda6b42b675537eb1205b8082122858871` | `65d221d1` | `2c6cd7f2` |  |
| grokking-composite | `paper/fig/f3_attribution.png` | 117226 | `065fb7e3dcd3c83f5f1f7599f851a9cb40ee0331d0a37f06783dcd1d98587226` | `65d221d1` | `2c6cd7f2` |  |
| grokking-composite | `paper/fig/f4_delay.pdf` | 22137 | `9ca0d470477722e36fe898eb23fb52ff2038b09bd8f487b9e96239b3b9a9470a` | `65d221d1` | `2c6cd7f2` |  |
| grokking-composite | `paper/fig/f4_delay.png` | 133559 | `0f3f7b553c773d604617784fa739cde060993e24b29d0a6c0e92c39a2be0d829` | `65d221d1` | `c4fc13b9` |  |
| grokking-composite | `paper/fig/speccurve.png` | 178145 | `f371ccd56b9a62cd3b8d92f572e44e71e8b9ac5410f632c72ece83c873a4045f` | `7250f6a7` | `c4fc13b9` |  |

### Repository files

| Repository | Path | Bytes | SHA-256 | Introduced by | Last changed by | Role |
|---|---|---:|---|---|---|---|
| grokking-composite | `LICENSE` | 1067 | `db4bc1327c199bf8550ac71289a7e9f63044caf5668158bd7a4075cc01ff8550` | `65d221d1` | `65d221d1` |  |
| grokking-composite | `LICENSE-CC-BY-4.0` | 905 | `b405fe1ff38c75c3fc43ef0ca1338603c4b45790690c21d7ebafef9fe750acb7` | `65d221d1` | `65d221d1` |  |
| grokking-composite | `README.md` | 7858 | `ff823c978ab246e893912e1c5486ef7e3cb482fade2e9bfcb650c0264fcb7cce` | `5677a491` | `5a893d20` |  |
| grokking-composite | `reproduce.sh` | 1894 | `74c671acecbac37868a1624d905c9acd781dd7298413dd532c738f58042c0995` | `65d221d1` | `5a893d20` | Rebuilds figures and tables from the ledgers |
| grokking-composite | `requirements.txt` | 557 | `9c3b298c7a49211bed66318962d56b75fb7bae24c66fb61c0318a2185fcc4f59` | `65d221d1` | `7250f6a7` |  |

## Cited or expected but not present

Checked against the contents of both repositories at the commits above.

| Item | Status | Note |
|---|---|---|
| Reference implementation `github.com/PerceptronV/grokking-capacity` at commit `154fbf2` (model and training loop that produced every trace) | EXTERNAL, NOT COPIED | Cited in `grokking-composite/README.md`; `pipeline/runner.py` runs it as a subprocess. It is in neither repository. The commit hash is recorded in the README and in the environment record, not independently verified here. |
| Paper draft with the threshold-invariance results (sections 6 and 10) | NOT PRESENT | Intentionally not in either repository. `grokking-composite/paper/main.tex` is the earlier paper and does not contain these results. |
| Generator for the threshold-invariance manuscript Tables 2 to 4 | NOT VERIFIED | `analysis/bundle_hashes.py` records it as missing. `grokking-composite/code/` generates the earlier paper's tables (`keff.py` for t2 and t7, `mktables.py`, `sens.py`). Whether any of that produces the draft's Tables 2 to 4 could not be checked without the draft. |
| Standalone table data for the draft | NOT PRESENT | No separate table data files in either repository. |
| Output of `gc_threshold_refit.py`, `gc_threshold_94.py`, `gc_threshold_92.py`, `analyze_width2.py` (width rows), `pairs.py`, `gc_boot2.py`, `gc_trainval_split.py`, `gc_threshold_88.py` | NOT STORED | The scripts print to the terminal or write on request; no run output is committed. They are regenerated by running them (see README). |
| `width2_rows.json` | NOT STORED | Produced by `python analysis/analyze_width2.py . --json-out width2_rows.json`; input to `width_ratio_boot.py`. |
| Original descriptor-correlation script behind Appendix A | NOT PRESENT | Never published. `analysis/descriptor_correlations.py` is a reimplementation from the appendix's own description of the shift and the descriptors, not that script |
| Original prediction-interval implementation behind the frozen intervals | NOT PRESENT | The frozen intervals in the two later pre-registrations were produced by code in neither repository. `analysis/prediction_interval.py` is a reconstruction from the wording of those pre-registrations, not that code: it reproduces every pre-registered point prediction and gives half-width ratios of 1.03 to 1.16 against the frozen intervals, where the paper discloses 1.08 to 1.32 |
| `matched_onset_check.py` | NOT PRESENT | Exploratory, not cited, deliberately not published. |
| `gc_threshold_refit.py` reachable as `gc_threshold_refit.py` from the working directory | NOTE | `width_ratio_boot.py` opens it by bare name; copy it from `analysis/` into the working directory. |

Resolved since `analysis/bundle_hashes.py` was written (its "missing" list is out of date for these): the two ledgers (present in `grokking-composite/data/`), the Stage A environment record (`grokking-composite/data/environment_stageA.jsonl`), the trace inputs (`threshold-invariance/traces/`), and a LaTeX source (the earlier paper only).

## Housekeeping notes

- `threshold-invariance/CORRECTIONS.md` was a stray directory (a failed upload) holding a file of the same name; commit `b9984893` replaced it with a real file.
- `grokking-composite/code/__pycache__/` holds four compiled `.pyc` files and `paper/main.aux` and `main.log` are build artefacts, all committed.
- `grokking-composite/data/ledger_stageD.jsonl` is not read by any script in `threshold-invariance`.
- `prereg/threshold-94.md` was first added as another path and renamed; its content hash is unaffected.
