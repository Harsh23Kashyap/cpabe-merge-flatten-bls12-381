"""Development-slice baseline: operation counts per strategy, the paper's cost model, real decryptions on small trees."""
import json
import random
import statistics
import sys
import time
from pathlib import Path

PKG = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PKG / "src"))
sys.path.insert(0, str(PKG.parents[1] / "toolkit"))
import cpabe  # noqa: E402
from prt.integrity import open_new  # noqa: E402

PAPER_UNIT = {"pairing": 5.5e-3, "exp_g1": 6.4e-3, "exp_g2": 6.4e-3, "exp_gt": 0.6e-3}


def main(out_dir):
    out = PKG / out_dir
    rows = []
    seed = 1000
    for n in range(10, 101, 10):
        for _ in range(3):
            rng = random.Random(seed)
            root = cpabe.random_tree(n, rng)
            S = cpabe.random_key_attrs(root, rng)
            row = {"seed": seed, "leaves": n, "key_found": S is not None}
            if S is not None:
                for name, fn in cpabe.COUNTERS.items():
                    c = fn(root, S)
                    row[name] = c
                    row[name + "_paper_cost_s"] = cpabe.cost(c, PAPER_UNIT)
            rows.append(row)
            seed += 1
    checks = []
    for i, (n, u) in enumerate([(4, 2), (5, 2), (6, 3)]):
        rng = random.Random(2000 + i)
        pk, mk = cpabe.setup(rng)
        root = cpabe.random_tree(n, rng, universe=u)
        S = cpabe.random_key_attrs(root, rng)
        sk = cpabe.keygen(mk, S, rng)
        msg = cpabe.random_message(rng)
        ct = cpabe.encrypt(pk, msg, root, rng)
        rec = {"seed": 2000 + i, "leaves": n, "universe": u}
        for name, fn in cpabe.STRATEGIES.items():
            ops = cpabe.Ops()
            t0 = time.perf_counter()
            ok = fn(sk, ct, root, ops) == msg
            rec[name] = {"correct": ok, "seconds": round(time.perf_counter() - t0, 4), "ops": dict(ops.c),
                         "counter_match": dict(ops.c) == {k: v for k, v in cpabe.COUNTERS[name](root, S).items() if v}}
        checks.append(rec)
    valid = [r for r in rows if r["key_found"]]
    big = [r["naive_paper_cost_s"] for r in valid if r["leaves"] >= 80]
    summary = {
        "trees": len(rows), "trees_with_key": len(valid),
        "flatten_le_naive": sum(r["flatten_paper_cost_s"] <= r["naive_paper_cost_s"] for r in valid),
        "merge_ge_flatten": sum(r["merge_paper_cost_s"] >= r["flatten_paper_cost_s"] for r in valid),
        "merge_differs": sum(r["merge"] != r["flatten"] for r in valid),
        "mean_cost_s": {k: statistics.mean(r[k + "_paper_cost_s"] for r in valid) for k in cpabe.COUNTERS},
        "mean_naive_cost_80_100_s": statistics.mean(big) if big else None,
        "real_correct": sum(all(c[k]["correct"] for k in cpabe.STRATEGIES) for c in checks),
        "real_counter_match": sum(all(c[k]["counter_match"] for k in cpabe.STRATEGIES) for c in checks),
        "real_checks": len(checks),
    }
    with open_new(out / "baseline.json") as f:
        json.dump({"summary": summary, "rows": rows, "real_checks": checks}, f, indent=1)
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "results/baseline")
