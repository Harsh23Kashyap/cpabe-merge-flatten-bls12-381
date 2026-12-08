# Exposure ledger

Every look at data or outcomes before the seal.

| Date | What was seen | Slice | Seeds | Purpose |
|---|---|---|---|---|
| 2026-12-06 | Operation counts and paper-unit modeled costs, all strategies | 30 development trees, 10 to 100 leaves | 1000 to 1029 | Baseline run 1 and run 2 |
| 2026-12-06 | Correctness, counts and single-run wall clock of naive, flatten, merge | 3 small development trees | 2000 to 2002 | Baseline real decryption check; merge faster than flatten on 3 of 3 |
| 2026-12-06 | py_ecc unit costs (median of 5) and modeled log ratio merge/flatten | 13 development trees where merge differs | 1000 to 1029, timing seed 3000 | Discriminating-power check, results/power_check.json |
| 2026-12-06 | Eligibility only (satisfying key found, repeated used attribute), no timings or outcomes | evaluation seeds | 5000 to 5399 | Confirm 34 eligible trees exist: 234 of 400 eligible, 34th at seed 5054 |
