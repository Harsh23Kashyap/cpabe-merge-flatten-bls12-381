"""Sealed extension run: wall-clock merge versus flatten on BLS12-381 (PROTOCOL.md). Refuses to run if the seal changed."""
import json
import math
import random
import statistics
import sys
import time
from pathlib import Path

PKG = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PKG / "src"))
sys.path.insert(0, str(PKG.parents[1] / "toolkit"))
import cpabe  # noqa: E402
from prt.integrity import append_progress, check_seal, open_new  # noqa: E402

N_TARGET = 34
FIRST_SEED = 5000
MAX_SEEDS = 400
SIZES = (6, 8, 10, 12)
MARGIN = 0.02


def draw(seed):
    rng = random.Random(seed)
    n = rng.choice(SIZES)
    root = cpabe.random_tree(n, rng, universe=n // 2)
    S = cpabe.random_key_attrs(root, rng)
    return rng, n, root, S


def eligible(root, S):
    return S is not None and cpabe.count_merge(root, S) != cpabe.count_flatten(root, S)


def ranks(xs):
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    r = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        for t in range(i, j + 1):
            r[order[t]] = (i + j) / 2
        i = j + 1
    return r


def spearman(a, b):
    ra, rb = ranks(a), ranks(b)
    ma, mb = statistics.mean(ra), statistics.mean(rb)
    num = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    den = math.sqrt(sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb))
    return num / den if den else float("nan")


def summarize(rows):
    lr = [r["log_ratio"] for r in rows]
    n = len(lr)
    mean = statistics.mean(lr)
    half = 1.96 * statistics.stdev(lr) / math.sqrt(n) if n > 1 else float("inf")
    lo, hi = mean - half, mean + half
    if hi < 0 and mean < -MARGIN:
        verdict = "merge faster"
    elif lo > 0 and mean > MARGIN:
        verdict = "merge slower"
    elif -MARGIN <= lo and hi <= MARGIN:
        verdict = "tie"
    else:
        verdict = "inconclusive"
    return {"n": n, "mean_log_ratio": mean, "ci95": [lo, hi], "ci_half_width": half, "verdict": verdict,
            "merge_faster_trees": sum(x < 0 for x in lr),
            "mechanism_spearman_pairings_saved_vs_seconds_saved": spearman(
                [r["pairings_saved"] for r in rows], [r["seconds_saved"] for r in rows]),
            "paper_units_merge_ge_flatten": sum(r["paper_units_merge_ge_flatten"] for r in rows),
            "all_correct": all(r["correct"] for r in rows)}


def main(out_dir):
    changed = check_seal(str(PKG))
    if changed:
        sys.exit(f"seal check failed: {changed}")
    out = PKG / out_dir
    paper_unit = {"pairing": 5.5e-3, "exp_g1": 6.4e-3, "exp_g2": 6.4e-3, "exp_gt": 0.6e-3}
    rows_f = open_new(out / "rows.jsonl")
    progress = out / "progress.jsonl"
    rows, skipped = [], []
    for seed in range(FIRST_SEED, FIRST_SEED + MAX_SEEDS):
        if len(rows) >= N_TARGET:
            break
        rng, n, root, S = draw(seed)
        if not eligible(root, S):
            skipped.append({"seed": seed, "reason": "no satisfying key" if S is None else "no repeated used attribute"})
            continue
        pk, mk = cpabe.setup(rng)
        sk = cpabe.keygen(mk, S, rng)
        msg = cpabe.random_message(rng)
        ct = cpabe.encrypt(pk, msg, root, rng)
        order = ("flatten", "merge") if seed % 2 == 0 else ("merge", "flatten")
        sec, ok, ops = {}, True, {}
        for name in order:
            o = cpabe.Ops()
            t0 = time.perf_counter()
            res = cpabe.STRATEGIES[name](sk, ct, root, o)
            sec[name] = time.perf_counter() - t0
            ok = ok and res == msg
            ops[name] = dict(o.c)
        cf, cm = cpabe.count_flatten(root, S), cpabe.count_merge(root, S)
        row = {"seed": seed, "leaves": n, "order": order, "seconds": sec, "ops": ops, "correct": ok,
               "log_ratio": math.log(sec["merge"] / sec["flatten"]),
               "pairings_saved": cf["pairing"] - cm["pairing"], "seconds_saved": sec["flatten"] - sec["merge"],
               "paper_units_merge_ge_flatten": cpabe.cost(cm, paper_unit) >= cpabe.cost(cf, paper_unit)}
        rows.append(row)
        rows_f.write(json.dumps(row) + "\n")
        rows_f.flush()
        append_progress(progress, {"seed": seed, "included": len(rows), "t": time.time()})
    rows_f.close()
    result = {"summary": summarize(rows) if len(rows) > 1 else None, "skipped": skipped,
              "reached_target": len(rows) >= N_TARGET}
    with open_new(out / "summary.json") as f:
        json.dump(result, f, indent=1)
    print(json.dumps(result["summary"], indent=1))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "results/extension")
