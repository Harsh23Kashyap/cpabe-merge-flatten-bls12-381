"""Compare a clean rerun directory with the first sealed run by the PROTOCOL.md rerun tolerance.

Exact: included seeds, skipped seeds and reasons, leaves, run order, operation counts, correctness flags,
paper-unit flags, pairings saved, n, merge-faster count is reported but timing-dependent.
Tolerance: same verdict and mean log ratio within 0.05. Per-tree timings are excluded from exact comparison.

Usage: python3 -B validate/compare_rerun.py <first run dir> <rerun dir> <out json>
"""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXACT_ROW = ["seed", "leaves", "order", "ops", "correct", "paper_units_merge_ge_flatten", "pairings_saved"]


def load(d):
    with open(os.path.join(PKG, d, "rows.jsonl")) as f:
        rows = [json.loads(x) for x in f if x.strip()]
    with open(os.path.join(PKG, d, "summary.json")) as f:
        return rows, json.load(f)


def main(a, b, out_rel, commands):
    ra, sa = load(a)
    rb, sb = load(b)
    diffs = []
    if [r["seed"] for r in ra] != [r["seed"] for r in rb]:
        diffs.append("included seeds differ")
    if sa["skipped"] != sb["skipped"]:
        diffs.append("skipped seeds or reasons differ")
    for x, y in zip(ra, rb):
        for k in EXACT_ROW:
            if x[k] != y[k]:
                diffs.append(f"seed {x['seed']}: {k} differs")
    A, B = sa["summary"], sb["summary"]
    for k in ("n", "verdict", "all_correct", "paper_units_merge_ge_flatten"):
        if A[k] != B[k]:
            diffs.append(f"summary.{k}: {A[k]} vs {B[k]}")
    dm = abs(A["mean_log_ratio"] - B["mean_log_ratio"])
    if dm > 0.05:
        diffs.append(f"mean_log_ratio differs by {dm:.4f} > 0.05")
    rec = {"label": "clean rerun",
           "environment": "same locked environment/.venv (uv.lock, no new build), python -B, PYTHONDONTWRITEBYTECODE=1, "
                          "empty PYTHONPYCACHEPREFIX so no saved bytecode was read, UV_NO_CACHE=1",
           "commands": commands,
           "compared": [f"rows[].{k}" for k in EXACT_ROW] + ["skipped", "summary.n", "summary.verdict", "summary.all_correct",
                                                            "summary.paper_units_merge_ge_flatten", "summary.mean_log_ratio"],
           "excluded_fields": ["rows[].seconds", "rows[].log_ratio", "rows[].seconds_saved", "progress t",
                               "summary.ci95", "summary.ci_half_width", "summary.merge_faster_trees",
                               "summary.mechanism_spearman_pairings_saved_vs_seconds_saved"],
           "tolerances": {"summary.mean_log_ratio": 0.05, "summary.verdict": "exact", "counts and seeds": "exact"},
           "first": {"dir": a, "mean_log_ratio": A["mean_log_ratio"], "ci95": A["ci95"], "verdict": A["verdict"],
                     "merge_faster_trees": A["merge_faster_trees"]},
           "rerun": {"dir": b, "mean_log_ratio": B["mean_log_ratio"], "ci95": B["ci95"], "verdict": B["verdict"],
                     "merge_faster_trees": B["merge_faster_trees"]},
           "mean_log_ratio_abs_difference": dm,
           "matched": not diffs, "differences": diffs}
    with open(os.path.join(PKG, out_rel), "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({"matched": rec["matched"], "differences": diffs, "dm": dm}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:])
