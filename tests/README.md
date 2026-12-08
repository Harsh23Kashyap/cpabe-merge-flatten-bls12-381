# tests

`test_cpabe.py` checks decryption correctness and the operation counters for each strategy (including a regression test for the naive exponent counter fault found in baseline run 1). `test_runner.py` checks the runner's statistics helpers. Run: `cd environment && uv run pytest -q ../tests` (7 tests).
