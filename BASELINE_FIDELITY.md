# Baseline fidelity

Written 2026-12-06 before the baseline ran. Verdict appended after.

## Reported

Figure 3(c) and the Section 5.3 text of Bethencourt, Sahai, Waters (S&P 2007), page 10: decryption time on random trees of up to 100 leaves for naive, flatten and merge. Ordering stated in the text: flatten below naive; merge above flatten on their curve. Plot values read by eye: about 0.12 to 0.14 s for naive near 80 to 100 leaves. Section 5.1 gives the operation counts per strategy; Section 5.3 gives unit costs of 5.5 ms per pairing, 6.4 ms per G0 exponentiation and 0.6 ms per G1 exponentiation. No authors' outputs, logs or timing data are released, so this is a run of the smallest baseline that shows the ordering, not a replay.

## Ours

- Fresh reimplementation (src/cpabe.py) on py_ecc 8.0.0, BLS12-381, asymmetric: h, C, C_y, D'_j in G1; H(j), D, D_j, C'_y in G2. The paper's single source group G0 splits into G1 and G2 here; the paper's G1 (target group) is GT here.
- Tree generator as described in Section 5.3; thresholds uniform in [1, number of children] (our choice, not stated); leaf attributes drawn with replacement from a universe the size of the leaf count (our choice, not stated); key attributes: random subsets of the leaf attributes rejection-sampled until satisfying, as described.
- Naive selects the first k satisfied children in child order (the paper says "arbitrarily").
- Measured quantity: operation counts per strategy. Time is modeled as counts times the paper's unit costs (merge source-group exponentiations charged at the G0 rate), so the comparison to Figure 3(c) is of ordering and rough scale, not wall clock.
- Development slice: tree sizes 10, 20, ..., 100, 3 trees each (30 trees), seeds 1000 to 1029. Real decryption check: 3 small trees (4 to 6 leaves, attribute universe 2 or 3 so merge has repeats), seeds 2000 to 2002.

## Tolerance

Fixed before running:
1. Real decryption: all 3 strategies return the encrypted message on 3 of 3 small trees, and the counted operations equal the counters of the arithmetic actually performed on 3 of 3.
2. Ordering under the paper's unit costs: modeled flatten cost is at most naive on 30 of 30 trees and strictly lower on the mean; modeled merge cost is at least flatten on 30 of 30 trees.
3. Scale: mean modeled naive cost over the 80, 90 and 100 leaf trees lies within a factor of 2 of 0.13 s (0.065 s to 0.26 s).

## Verdict

Run 2026-12-06. Two runs, both kept: results/baseline/ (log results/baseline.log) and results/baseline-r2/ (log results/baseline-r2.log).

- Run 1 found a counter fault: on 1 of 3 small trees the naive counter said 4 GT exponentiations while the real decryption did 6. The literal recursive DecryptNode also exponentiates inside subtrees it later discards, which my first counter missed. The counter was corrected (src/cpabe.py, count_naive), a regression test was added (tests/test_cpabe.py), and run 2 was written to a new directory. Only naive exponent counts changed between runs.
- Tolerance 1, run 2: all 3 strategies returned the message on 3 of 3 small trees; counters matched the arithmetic on 3 of 3. Within tolerance.
- Tolerance 2, run 2: 1 of 30 trees (seed 1029, 100 leaves) got no satisfying key in 20000 random subsets and is excluded, so the denominator is 29. Modeled flatten cost at most naive on 29 of 29; mean 0.085 s versus 0.368 s. Modeled merge cost at least flatten on 29 of 29 (strictly higher on the 13 of 29 trees where merge differs from flatten). Within tolerance: the paper's ordering is reproduced under the paper's unit costs.
- Tolerance 3, run 2: mean modeled naive cost over the 8 trees of 80 to 100 leaves is 0.549 s, about 4.2 times the 0.13 s read off Figure 3(c). Outside tolerance. Under our key sampler, naive pairs every matched leaf (69 to 119 pairings per tree at 80 to 100 leaves), as the Section 5.1 text describes, which at 5.5 ms per pairing already exceeds the plotted time. I could not tell whether the cpabe toolkit prunes subtrees, uses a different threshold rule or samples keys differently; the toolkit source was not read. Decision: the extension compares only flatten and merge, whose counts do not depend on this, and the naive scale gap is reported as an unresolved discrepancy.
- Wall clock on the 3 small trees in py_ecc (single runs): merge took less time than flatten on 3 of 3 (1.29 s versus 1.74 s, 0.73 s versus 1.19 s, 1.25 s versus 2.20 s). This is development-slice exposure and is logged in results/exposure-ledger.md.
