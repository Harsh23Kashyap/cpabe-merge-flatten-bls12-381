"""Discriminating-power check on the development slice: py_ecc unit costs and the cohort size the endpoint needs."""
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
from prt.integrity import open_new  # noqa: E402
from py_ecc.optimized_bls12_381 import G1, G2, multiply, pairing  # noqa: E402


def timed(fn, reps=5):
    ts = []
    for _ in range(reps):
        t0 = time.perf_counter()
        fn()
        ts.append(time.perf_counter() - t0)
    return statistics.median(ts)


def main():
    rng = random.Random(3000)
    k = rng.randrange(1, cpabe.R)
    gt = pairing(G2, G1)
    unit = {"pairing": timed(lambda: pairing(G2, G1)), "exp_g1": timed(lambda: multiply(G1, k)),
            "exp_g2": timed(lambda: multiply(G2, k)), "exp_gt": timed(lambda: gt ** k)}
    base = json.load(open(PKG / "results/baseline-r2/baseline.json"))
    dev = [r for r in base["rows"] if r["key_found"] and r["merge"] != r["flatten"]]
    modeled = [math.log(cpabe.cost(r["merge"], unit) / cpabe.cost(r["flatten"], unit)) for r in dev]
    real = [math.log(c["merge"]["seconds"] / c["flatten"]["seconds"]) for c in base["real_checks"]]
    sd = max(statistics.stdev(modeled), statistics.stdev(real))
    floor = 0.05
    n_needed = max(10, math.ceil((1.96 * sd / floor) ** 2))
    paper_unit = {"pairing": 5.5e-3, "exp_g1": 6.4e-3, "exp_g2": 6.4e-3, "exp_gt": 0.6e-3}
    paper_lr = [math.log(cpabe.cost(r["merge"], paper_unit) / cpabe.cost(r["flatten"], paper_unit)) for r in dev]
    out = {"unit_seconds_median_of_5": unit, "dev_trees_merge_differs": len(dev),
           "modeled_log_ratio_pyecc": {"mean": statistics.mean(modeled), "sd": statistics.stdev(modeled)},
           "modeled_log_ratio_paper_units": {"mean": statistics.mean(paper_lr), "sd": statistics.stdev(paper_lr)},
           "real_log_ratio_small_trees": {"values": real, "mean": statistics.mean(real), "sd": statistics.stdev(real)},
           "sd_used": sd, "precision_floor_ci_half_width": floor, "n_needed": n_needed}
    with open_new(PKG / "results/power_check.json") as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
