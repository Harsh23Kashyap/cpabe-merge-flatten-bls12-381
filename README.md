# Merge versus flatten decryption in CP-ABE on BLS12-381

This study reruns one design choice from the paper "Ciphertext-Policy Attribute-Based Encryption" by Bethencourt, Sahai and Waters (IEEE S&P 2007). Section 5.1 of the paper compares three ways to decrypt: naive, flatten and merge. On the paper's symmetric 512-bit curve, merge was slower than flatten. This study asks whether that ordering holds on the asymmetric BLS12-381 curve in the pure-Python library py_ecc 8.0.0.

## Finding

- Merge decrypted faster than flatten on 34 of 34 random access trees (6 to 12 leaves; seeds 5000 to 5054, 21 skipped by the pre-registered eligibility rule).
- Mean paired ln(t_merge / t_flatten) = -0.569, 95% interval [-0.647, -0.491]. Pre-registered verdict: "merge faster".
- Control: flatten on the same tree, key and ciphertext, in the same process, order alternated by seed. Median time over the 34 trees: flatten 4.39 s, merge 2.68 s.
- Under the paper's own unit costs, the operation counts of the same 34 trees predict merge at least as slow as flatten on 34 of 34. The counts reproduce the paper's ordering; what differs is the cost of a pairing relative to an exponentiation (py_ecc: pairing 0.229 s, G1 exponentiation 0.0037 s). This is a difference in setup, not evidence that the paper's measurement was wrong.
- Decryption returned the right message on 34 of 34 trees for both strategies.

Main limits: one laptop, pure Python, one timing per strategy per tree, trees of 6 to 12 leaves only. The planned 95% half-width was 0.05; the observed one was 0.078. The clean rerun gave -0.523 [-0.641, -0.405], a difference of 0.047 against a 0.05 tolerance, with merge faster on 33 of 34 trees. The naive strategy's scale in the baseline (0.549 s modeled against about 0.13 s in Figure 3(c), at 80 to 100 leaves) is unexplained, so naive was left out of the extension. FINDINGS.md and CLAIMS.md have the details.

## What was done

- Reproduced: the paper's Figure 3(c) ordering under paper unit costs on 29 of 29 seeded trees (BASELINE_FIDELITY.md, results/baseline-r2).
- Extended and measured: merge versus flatten in real seconds on BLS12-381 (PROTOCOL.md, sealed in results/freeze.json; results/extension).
- Checked: a separate validator (validate/) recomputed every number from raw rows (13 of 13 checks; 9 of 9 planted corruptions rejected), and a clean rerun matched seeds, counts and verdict (results/rerun.json).
- Application: the website shows the 34 paired timings and a tree bench where each tree's pairings, exponentiations and seconds can be compared and exported.

## Run it

Needs uv, Python 3.13 (uv picks it), Node 20.19 or later (for Vite 7). No network after install, no credentials.

```
cd environment && uv sync && uv run pytest -q ../tests && cd ..
python3 -B validate/validate_extension.py results/extension "$(mktemp -d)/validation.json"
cd environment && uv run python ../scripts/run_extension.py results/<new-dir> && cd ..
cd website && npm ci && npm run build && npm run check && npm run preview
```

The extension run takes about 6.5 minutes on one laptop core. `validate/compare_rerun.py` compares a new run with results/extension under the PROTOCOL.md tolerance. `SITE_BASE` sets the site's base path.

## Evidence labels

- actual local execution: results/extension, results/baseline-r2
- locally frozen: PROTOCOL.md and the files hashed in results/freeze.json
- separately implemented local validation: results/extension-validation.json
- clean rerun: results/extension-rerun, results/rerun.json
- locally QA checked: the website (qa/qa-report.json, 38 of 38 checks)
- awaiting deployment: the hosted site
- unrun: naive at scale, a C pairing library, a novelty search

## Licenses and credits

Our code is MIT (LICENSE). py_ecc is MIT. See THIRD_PARTY_NOTICES.md and DATA_AND_LICENSES.md. The paper is cited, not copied.

Written with AI assistance and checked by the author. Not affiliated with or endorsed by the paper's authors or their institutions.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
