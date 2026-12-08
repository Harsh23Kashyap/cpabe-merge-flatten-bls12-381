# Claims

Every sentence and number that may appear on the site or in the email. Evidence paths are relative to the package root.

## C1
On 34 of 34 random access trees of 6 to 12 leaves, merge decryption ran faster than flatten on BLS12-381 in py_ecc 8.0.0.

- Label: actual local execution
- Evidence: results/extension/summary.json#/summary/merge_faster_trees, results/extension/summary.json#/summary/n, results/extension-validation.json#/passed
- Display values: 34, 6, 12, 8.0.0, 12-381

## C2
Mean paired ln(t_merge / t_flatten) was -0.569, 95% interval [-0.647, -0.491]; merge took about 0.57 of flatten's time.

- Label: actual local execution
- Evidence: results/extension/summary.json#/summary/mean_log_ratio, results/extension/summary.json#/summary/ci95, results/extension-validation.json#/recomputed
- Display values: -0.569, 95%, -0.647, -0.491, 0.57

## C3
Pre-registered verdict: merge faster (target: mean below -0.02 with the interval below 0); 34 of 34 trees favour merge against a sign-test floor of 24 of 34.

- Label: locally frozen
- Evidence: PROTOCOL.md, results/freeze.json, results/extension/summary.json#/summary/verdict
- Display values: -0.02, 0, 34, 24

## C4
Pairings saved and seconds saved have a Spearman correlation of 0.919 over 34 trees; merge saved 2 to 12 pairings per tree, mean 4.18.

- Label: actual local execution
- Evidence: results/extension/summary.json#/summary/mechanism_spearman_pairings_saved_vs_seconds_saved, results/extension/rows.jsonl
- Display values: 0.919, 34, 2, 12, 4.18

## C5
Every decryption returned the encrypted message on 34 of 34 trees for both strategies.

- Label: actual local execution
- Evidence: results/extension/summary.json#/summary/all_correct
- Display values: 34

## C6
Median decryption time over the 34 trees: flatten 4.39 s, merge 2.68 s.

- Label: actual local execution
- Evidence: results/extension/rows.jsonl
- Display values: 34, 4.39, 2.68

## C7
Under the paper's unit costs (5.5 ms per pairing, 6.4 ms per source-group exponentiation), the same operation counts predict merge at least as slow as flatten on 34 of 34 trees.

- Label: actual local execution
- Evidence: results/extension/summary.json#/summary/paper_units_merge_ge_flatten, BASELINE_FIDELITY.md
- Display values: 5.5, 6.4, 34

## C8
In py_ecc a pairing took 0.229 s against 0.0037 s, 0.0139 s and 0.0128 s for a G1, G2 and GT exponentiation. A pairing therefore costs about 16 to 62 exponentiations.

- Label: actual local execution
- Evidence: results/power_check.json
- Display values: 0.229, 0.0037, 0.0139, 0.0128, 1, 2, 16, 62

## C9
The difference from the paper comes from a different setup: asymmetric BLS12-381 in pure-Python py_ecc instead of a symmetric supersingular curve in a C toolkit.

- Label: actual local execution
- Evidence: PROTOCOL.md, BASELINE_FIDELITY.md
- Display values: 12-381

## C10
A separate validator recomputed every number from the raw rows: 13 of 13 checks pass and 9 of 9 planted corruptions were rejected.

- Label: separately implemented local validation
- Evidence: results/extension-validation.json#/checks, results/extension-validation.json#/corruption_tests
- Display values: 13, 9

## C11
A clean rerun matched seeds, operation counts and correctness on 34 of 34 rows; rerun mean ln ratio -0.523, 95% interval [-0.641, -0.405], a difference of 0.047 against a 0.05 tolerance; merge faster on 33 of 34 trees.

- Label: clean rerun
- Evidence: results/rerun.json#/matched, results/rerun.json#/rerun, results/rerun.json#/mean_log_ratio_abs_difference
- Display values: 34, -0.523, 95%, -0.641, -0.405, 0.047, 0.05, 33

## C12
The planned 95% half-width was 0.05; the observed standard deviation of 0.232 against the planned 0.147 widened it to 0.078.

- Label: actual local execution
- Evidence: PROTOCOL.md, results/extension/summary.json#/summary/ci_half_width, results/extension/rows.jsonl
- Display values: 95%, 0.05, 0.232, 0.147, 0.078

## C13
The naive strategy's modeled cost at 80 to 100 leaves was 0.549 s over 8 trees, about 4.2 times the 0.13 s read off Figure 3(c); the cause is unresolved and naive was left out of the extension.

- Label: actual local execution
- Evidence: BASELINE_FIDELITY.md, results/baseline-r2
- Display values: 80, 100, 0.549, 8, 4.2, 0.13, 3

## C14
21 of 55 examined seeds were skipped because merge and flatten would do the same operations.

- Label: actual local execution
- Evidence: results/extension/summary.json#/skipped
- Display values: 21, 55
