# Feasibility

- Machine: Apple M4 Pro laptop, CPU only.
- Tools: uv 0.11.31 (Homebrew), CPython 3.13.14 selected by uv (system python3 is 3.14.6 and is used only for the prt toolkit).
- Python packages, pinned in environment/pyproject.toml and locked in environment/uv.lock (17 packages resolved, sha256 41517253d51d2d44d5339986676a234ee792b63ab518b176b4d1a93a2d216a1a): py_ecc 8.0.0 (MIT), pytest 8.3.4.
- Install commands used: `cd environment && uv lock && uv sync`.
- Input revisions: the paper PDF, sha256 050ad8e01d2743aa7da5f9cf08aab743f29562ddac0dc67bcf15ce1778b42a6f (SOURCES.md). No datasets: trees and keys are generated from seeds.
- Code: src/cpabe.py is a fresh reimplementation of Section 4.2 and the three strategies of Section 5.1. No third-party code is copied.
- Preflight, 2026-12-06: `uv run pytest -q ../tests` passed 7 of 7 tests in 11.7 s (real decryption by all 3 strategies on small trees, counters equal to the arithmetic performed, runner refuses a broken seal and an existing output).
- Unit costs measured on this laptop (median of 5 calls each, results/power_check.json): pairing 0.229 s, G1 scalar multiplication 0.0037 s, G2 scalar multiplication 0.0139 s, GT exponentiation 0.0128 s.
- Time fit: the development baseline (30 count-only trees plus 3 real decryption checks) finished within one heavy-lock run; the sealed extension decrypts 34 trees of 6 to 12 leaves twice each, estimated at under 10 minutes from the per-pairing cost (not yet run).
