# Protocol: merge versus flatten CP-ABE decryption on BLS12-381

## Status at registration

UNRUN; locally frozen on 2026-12-06 by `python3 -m prt seal` (results/freeze.json). The development slice (seeds 1000 to 1029, 2000 to 2002, timing seed 3000) was used before the seal; see results/exposure-ledger.md. Evaluation seeds 5000 onward were inspected only for eligibility, never timed.

## Question

Does the "merge" decryption strategy of Bethencourt, Sahai, Waters (S&P 2007, Section 5.1), which the paper found slower than "flatten" on a symmetric 512-bit supersingular curve, run faster than flatten on the asymmetric BLS12-381 curve in py_ecc 8.0.0?

## Hypothesis

Merge replaces 2(|L| - m) pairings with 2m' source-group exponentiations. On BLS12-381 in py_ecc a pairing (0.229 s) costs about 16 to 62 times a G1, G2 or GT exponentiation (0.0037 s, 0.0139 s, 0.0128 s; medians of 5), whereas on the paper's curve a G0 exponentiation (6.4 ms) cost more than a pairing (5.5 ms). Prediction: merge is faster than flatten, mean paired log ratio ln(t_merge / t_flatten) below minus 0.02 with the 95% interval below 0. Development-slice expectation: modeled minus 0.19 (13 trees), measured minus 0.47 (3 small trees).

## Data

None external. Access trees, keys and messages are generated from integer seeds by src/cpabe.py: tree generator of Section 5.3, thresholds uniform in [1, number of children], leaf count drawn uniformly from {6, 8, 10, 12}, leaf attributes drawn with replacement from a universe of half the leaf count, key attributes rejection-sampled as random subsets that satisfy the tree (at most 20000 tries).

## Evaluation cohort

Seeds 5000, 5001, ... in order; a seed is included if a satisfying key is found and the merge operation counts differ from flatten (at least one repeated attribute among the used leaves); otherwise it is skipped with its reason recorded. Stop at 34 included trees or after 400 seeds. Eligibility check before the seal: 234 of 400 eligible, the 34th at seed 5054. Unit of analysis: one tree (one key, one ciphertext).

## Methods

For each included tree: setup, keygen, encrypt, then time one decryption with flatten and one with merge using time.perf_counter, in the order flatten then merge on even seeds and merge then flatten on odd seeds. Each decryption is checked against the encrypted message and its operation counter is recorded. Runner: scripts/run_extension.py, which checks the seal, refuses to overwrite results, and writes rows.jsonl, progress.jsonl and summary.json under results/extension/. Command: `cd toolkit && python3 -m prt heavy -- bash -c "cd <pkg>/environment && uv run python ../scripts/run_extension.py results/extension"`.

## Control

Flatten, the paper's best strategy on its curve, run on the same tree, key and ciphertext in the same process; it differs from merge only in combining leaves with the same attribute.

## Primary endpoint

Mean over the cohort of ln(t_merge / t_flatten). Target: below minus 0.02 with the 95% interval entirely below 0 ("merge faster").

## Analysis plan

- Independent unit: the tree; one paired difference per tree, no clustering (each tree has its own seed, keys and ciphertext).
- Interval: mean plus or minus 1.96 standard deviations over the square root of n.
- Sample size: development standard deviation of the log ratio 0.147 (3 small trees, the larger of the two development estimates); n = ceil((1.96 x 0.147 / 0.05)^2) = 34 gives a 95% half-width of about 0.05, the precision floor. Minimum detectable mean log ratio at this n: about 0.05 in either direction.
- Discordant-pair floor: the sign test is reported as the count of trees where merge is faster; at least 24 of 34 are needed for a two-sided sign test at 0.05 to agree with the "merge faster" verdict.
- Equivalence margin for a tie: plus or minus 0.02 on the log ratio; tie only if the full interval lies inside it.
- Verdicts: "merge faster", "merge slower", "tie", otherwise "inconclusive" (computed by summarize in scripts/run_extension.py).
- Seeds: as in Evaluation cohort; random.Random(seed) drives every draw for that tree.
- Mechanism check: Spearman correlation between pairings saved (flatten pairings minus merge pairings) and seconds saved (t_flatten minus t_merge); the mechanism is supported if it is positive.

## Secondary measures

- Number of trees on which the paper's unit costs predict merge at least as slow as flatten (expected 34 of 34, the paper's ordering).
- Correctness: all decryptions return the message.
- Skipped seeds and reasons.

## Costs

About 34 x 2 decryptions of 3 to 25 pairings at 0.229 s each, plus keygen and encryption: estimated under 10 minutes CPU on one core. No network, no paid service.

## Rerun tolerance

A clean rerun into a new directory must give the same verdict and a mean log ratio within 0.05 of the first run; operation counts and included seeds must match exactly.

## Failure handling

Any incorrect decryption stops interpretation: the run is kept, the verdict is "pipeline fault", and a fix goes into AMENDMENT-1.md with a new run directory. A crash or timeout is kept with its log and rerun into a new directory under an amendment. Fewer than 34 eligible trees within 400 seeds: analyze what exists and report the shortfall.

## Validation scope

Validates only wall-clock ordering of two decryption strategies in pure-Python py_ecc on one laptop for trees of 6 to 12 leaves. It does not say anything about optimized C pairing libraries, larger trees, the naive strategy's scale gap (BASELINE_FIDELITY.md), or the security of the scheme.

## Unrun

- The extension itself: `cd <workspace>/toolkit && python3 -m prt heavy -- bash -c "cd ./environment && uv run python ../scripts/run_extension.py results/extension"`.
- The clean rerun: same command with `results/extension-rerun`.
- Novelty search for later CP-ABE implementation work on asymmetric curves (quick depth).
