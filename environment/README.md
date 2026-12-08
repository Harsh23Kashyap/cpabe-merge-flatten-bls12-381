# Environment

Fresh machine setup (macOS or Linux, CPU only):

1. Install uv (for example `brew install uv`).
2. `cd environment && uv sync` installs the locked set from uv.lock into environment/.venv (py_ecc 8.0.0, pytest 8.3.4, CPython 3.13 chosen by uv).
3. Tests: `cd environment && uv run pytest -q ../tests`.
4. Development baseline: `cd environment && uv run python ../scripts/baseline.py results/<new-dir>` (refuses an existing output directory).
5. Discriminating-power check: `cd environment && uv run python ../scripts/power_check.py` (writes results/power_check.json once).
6. Sealed extension: `cd environment && uv run python ../scripts/run_extension.py results/extension`. It exits if any sealed file changed.

No network access, credentials or compilers are needed after `uv sync`.
