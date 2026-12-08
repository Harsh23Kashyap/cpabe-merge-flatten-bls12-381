# scripts

- `baseline.py <out dir>`: baseline of Figure 3(c) ordering on seeded random trees, plus real decryptions on small trees. Refuses an existing directory.
- `power_check.py`: times one pairing and one exponentiation per group and writes results/power_check.json once.
- `run_extension.py <out dir>`: the sealed extension (merge versus flatten, seeds from 5000 until 34 eligible trees). Exits if any sealed file changed. Takes about 6.5 minutes on this laptop.

Run each from `environment/` with `uv run python ../scripts/<name>.py`.
