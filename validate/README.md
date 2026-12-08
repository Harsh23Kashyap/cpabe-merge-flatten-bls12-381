# validate

Written separately from the producer code; imports nothing from src/ or scripts/.

- `validate_extension.py <run dir> <out json>`: recomputes the primary endpoint (mean ln(t_merge / t_flatten), 95% interval, verdict) and every count in summary.json from rows.jsonl, checks per-row identities, the cohort rule (seeds 5000 onward, 34 included, skips with protocol reasons), the run-order rule, progress.jsonl, the freeze.json hashes and the run receipt, then plants 9 corruptions and requires each to be rejected. Run: `python3 -B validate/validate_extension.py results/extension results/<new>-validation.json` (refuses to overwrite).
- `compare_rerun.py <first dir> <rerun dir> <out json>`: applies the PROTOCOL.md rerun tolerance (exact seeds, skips, operation counts and flags; same verdict; mean log ratio within 0.05) and writes results/rerun.json.
