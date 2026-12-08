# Substance

## What an expert learns

The Section 5.1 trade of pairings for exponentiations, which lost on the paper's symmetric curve, wins on asymmetric BLS12-381 in py_ecc: merge took about 0.57 of flatten's time on 34 of 34 trees of 6 to 12 leaves, because a pairing there costs 16 to 62 exponentiations.

## Strongest objection

The result rests on pure-Python py_ecc, where pairings are unusually expensive relative to exponentiations; an optimized C library such as the one the paper used could narrow or reverse the gap, and the trees here (6 to 12 leaves) are far smaller than the paper's 100. Each strategy was also timed once per tree, and the rerun drifted by 0.047 against a 0.05 tolerance.

## Auditor verdict

Accept. All 14 claims in claims.json trace to saved outputs (summary.json, rows.jsonl, power_check.json, rerun.json, extension-validation.json, BASELINE_FIDELITY.md), and the spot recomputations from raw rows match (n 34, mean -0.569, medians 4.39 s and 2.68 s, 2 to 12 pairings saved, mean 4.18, SD 0.232, 21 of 21 skips with reason "no repeated used attribute"). The stated shortfalls (half-width 0.078 against 0.05, rerun drift 0.047 against 0.05, naive scale gap) are disclosed, not hidden. Not parked as thin. Auditor, stage 17, 2026-12-06.
