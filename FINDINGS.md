# Findings: merge versus flatten CP-ABE decryption on BLS12-381

Source paper: Bethencourt, Sahai, Waters, "Ciphertext-Policy Attribute-Based Encryption", IEEE S&P 2007. Question: does the "merge" decryption strategy of Section 5.1, which the paper measured as slower than "flatten" on a symmetric 512-bit supersingular curve, run faster than flatten on the asymmetric BLS12-381 curve in pure-Python py_ecc 8.0.0?

## Primary result

Label: actual local execution of a locally frozen protocol, checked by a separately implemented local validation and a clean rerun.

- On 34 of 34 random access trees (6 to 12 leaves, seeds 5000 to 5054, 21 seeds skipped by the pre-registered eligibility rule), merge decrypted faster than flatten.
- Mean paired ln(t_merge / t_flatten) = -0.569, 95% interval [-0.647, -0.491]. Merge took about 0.57 of flatten's time on the geometric mean. Pre-registered verdict: "merge faster" (target: mean below -0.02 with the interval below 0).
- Sign test: 34 of 34 trees favour merge; the pre-registered floor was 24 of 34.
- Mechanism: Spearman correlation between pairings saved and seconds saved is 0.919 over 34 trees, positive as predicted. Merge saved 2 to 12 pairings per tree (mean 4.18).
- Every decryption returned the encrypted message: 34 of 34 trees, both strategies.

## Control

Flatten, the paper's best strategy on its own curve, ran on the same tree, key and ciphertext in the same process, with the order alternated by seed parity. Median decryption time over the 34 trees: flatten 4.39 s, merge 2.68 s.

Under the paper's own unit costs (5.5 ms per pairing, 6.4 ms per source-group exponentiation), the operation counts of these same 34 trees predict merge at least as slow as flatten on 34 of 34. So the counts reproduce the paper's ordering, and only the cost of a pairing relative to an exponentiation differs. In py_ecc a pairing took 0.229 s against 0.0037 s (G1), 0.0139 s (G2) and 0.0128 s (GT) per exponentiation; in the paper an exponentiation in its source group cost more than a pairing.

## How this relates to the paper

This differs from the paper's result because the setup differs: a different curve family (asymmetric BLS12-381 instead of a symmetric supersingular curve), a different library (pure-Python py_ecc instead of the paper's C toolkit on PBC), and different hardware. It is not evidence that the paper's measurement was wrong. The paper's operation-count analysis holds here on 34 of 34 trees.

## Checks

- Separate validator (validate/validate_extension.py, no imports from the runner) recomputed every number above from the raw rows: 13 of 13 checks pass, and 9 of 9 planted corruptions of the data were rejected.
- Clean rerun into results/extension-rerun with the same locked environment: included seeds, skipped seeds, operation counts and correctness matched exactly on 34 of 34 rows. Rerun mean ln ratio -0.523, 95% interval [-0.641, -0.405], verdict "merge faster". The difference from the first run is 0.047, inside the 0.05 tolerance but close to it. In the rerun merge was faster on 33 of 34 trees (seed 5006 was the exception). Rerun timings were slower overall (flatten median 7.40 s), which points to a busier machine during the rerun.

## What failed or fell short

- Precision: the planned 95% half-width was 0.05, set from a development standard deviation of 0.147 on 3 small trees. The observed standard deviation was 0.232, so the half-width was 0.078. The interval still lies entirely below -0.49, far from the -0.02 target, so the verdict does not depend on this, but the precision plan was optimistic.
- Baseline scale: in the baseline (BASELINE_FIDELITY.md) the naive strategy's modeled cost at 80 to 100 leaves was 0.549 s over 8 trees, about 4.2 times the 0.13 s read off Figure 3(c), outside the factor-of-2 tolerance. I could not resolve why; the paper's toolkit source was not read. Naive was left out of the extension for that reason.
- A first baseline run had a naive operation-counter fault (4 counted GT exponentiations against 6 performed on 1 of 3 small trees). It was fixed with a regression test and rerun into a new directory; both runs are kept.

## Limits

- One laptop, pure-Python py_ecc, single timing per strategy per tree. Optimized C pairing libraries change the pairing-to-exponentiation cost ratio and could reverse the result.
- Trees of 6 to 12 leaves only, with thresholds uniform in [1, number of children] and leaf attributes drawn with replacement; these rules are my choices where the paper is silent. The paper's plots go to 100 leaves.
- Only trees where merge differs from flatten were included (34 of 55 seeds examined); on the other 21 the two strategies do the same operations.
- Nothing here bears on the security of the scheme.

## Unrun

- Naive strategy at scale, and the cause of the 4.2 times scale gap: needs reading the cpabe toolkit source.
- The same comparison on a C pairing library (for example a native BLS12-381 implementation): not attempted at quick depth.
- Novelty search for later CP-ABE implementation work on asymmetric curves: not done.
