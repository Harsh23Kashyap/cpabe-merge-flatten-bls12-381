# Ideas

## Candidates

1. Merge versus flatten on an asymmetric curve: measure whether merging pairings for repeated attributes speeds up decryption on BLS12-381, where pairing cost relative to source-group exponentiation differs from the paper's curve.
2. Cost-optimal leaf selection: flatten picks the satisfying set with the fewest leaves; with merge available, the cheapest set may instead be one with more leaves but fewer distinct attributes. Compare the two selection rules by modeled cost.
3. Attribute repetition sweep: vary the attribute universe size relative to the leaf count and measure how the merge gain changes with the repetition rate, filling in the rule Figure 3(c) leaves unstated.

## Novelty check

Not searched (quick depth). Closest paper met in the reading: the paper itself (Bethencourt, Sahai, Waters, S&P 2007, https://doi.org/10.1109/sp.2007.11), whose Section 5.1 names the G0 versus G1 exponentiation cost as the condition for merge to lose. Later CP-ABE implementation papers that may already report merge on pairing-friendly asymmetric curves were not looked up; any novelty claim stays unmade.

## Chosen hypothesis

Candidate 1. Mechanism: merge replaces 2(|L| - m) pairings with 2m' source-group exponentiations (Section 5.1). If a pairing costs more than the exponentiations merge adds per saved pairing, merge wins. In py_ecc on BLS12-381 one pairing took far longer than one G1 scalar multiplication in the earlier probe (0.23 s versus 0.001 s, 1 trial each), so the prediction is that merge is faster than flatten on trees with at least one repeated used attribute. Outcomes that can be told apart: merge faster (paired log ratio below minus 0.02 with the 95% interval below 0), tie (interval inside plus or minus 0.02), merge slower (interval above 0). Mechanism check: across trees, the per-tree time saved should increase with the number of pairings saved, 2(|L| - m).
