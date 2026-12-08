"""Independent validator for a sealed extension run directory (PROTOCOL.md, primary endpoint and secondary counts).

Reads only raw outputs (rows.jsonl, progress.jsonl, summary.json), results/freeze.json and the run receipt.
Recomputes every reported number from the per-tree rows and checks identities, cohort membership and hashes.
Then plants corruptions and confirms each one is rejected.

Usage: python3 -B validate/validate_extension.py <run_dir relative to package> <out json relative to package>
"""
import copy
import gzip
import hashlib
import json
import math
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIRST_SEED, N_TARGET, MAX_SEEDS, MARGIN, TOL = 5000, 34, 400, 0.02, 1e-9
# Paper Section 5.3: pairing about 5.5 ms, exponentiation in G0 about 6.4 ms and in G1 (target group) about 0.6 ms.
# In the asymmetric mapping both source groups take the G0 cost.
PAPER_MS = {"pairing": 5.5, "exp_g1": 6.4, "exp_g2": 6.4, "exp_gt": 0.6}
SIZES = {6, 8, 10, 12}


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def read_jsonl(path):
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]


def avg_ranks(xs):
    s = sorted(xs)
    first = {}
    last = {}
    for i, v in enumerate(s):
        first.setdefault(v, i)
        last[v] = i
    return [(first[v] + last[v]) / 2 for v in xs]


def pearson(a, b):
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    den = math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))
    return num / den if den else float("nan")


def recompute(rows):
    lr = [math.log(r["seconds"]["merge"] / r["seconds"]["flatten"]) for r in rows]
    n = len(lr)
    mean = sum(lr) / n
    sd = math.sqrt(sum((x - mean) ** 2 for x in lr) / (n - 1))
    half = 1.96 * sd / math.sqrt(n)
    lo, hi = mean - half, mean + half
    if hi < 0 and mean < -MARGIN:
        verdict = "merge faster"
    elif lo > 0 and mean > MARGIN:
        verdict = "merge slower"
    elif lo >= -MARGIN and hi <= MARGIN:
        verdict = "tie"
    else:
        verdict = "inconclusive"
    psaved = [r["ops"]["flatten"].get("pairing", 0) - r["ops"]["merge"].get("pairing", 0) for r in rows]
    ssaved = [r["seconds"]["flatten"] - r["seconds"]["merge"] for r in rows]
    paper_ge = 0
    for r in rows:
        cm = sum(PAPER_MS[k] * v for k, v in r["ops"]["merge"].items())
        cf = sum(PAPER_MS[k] * v for k, v in r["ops"]["flatten"].items())
        paper_ge += cm >= cf
    return {"n": n, "mean_log_ratio": mean, "ci95": [lo, hi], "ci_half_width": half, "verdict": verdict,
            "merge_faster_trees": sum(x < 0 for x in lr),
            "mechanism_spearman_pairings_saved_vs_seconds_saved": pearson(avg_ranks(psaved), avg_ranks(ssaved)),
            "paper_units_merge_ge_flatten": paper_ge,
            "all_correct": all(r["correct"] is True for r in rows)}


def close(a, b):
    if isinstance(a, list):
        return isinstance(b, list) and len(a) == len(b) and all(close(x, y) for x, y in zip(a, b))
    if isinstance(a, float) or isinstance(b, float):
        return isinstance(b, (int, float)) and abs(a - b) <= TOL * max(1.0, abs(a))
    return a == b


def run_checks(rows, progress, summary):
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    seeds = [r["seed"] for r in rows]
    skipped = summary["skipped"]
    sk_seeds = [s["seed"] for s in skipped]
    add("row count equals target 34", len(rows) == N_TARGET, f"{len(rows)} rows")
    add("included seeds strictly ascending and unique", seeds == sorted(set(seeds)), "")
    covered = sorted(seeds + sk_seeds)
    expected = list(range(FIRST_SEED, max(seeds) + 1))
    add("included plus skipped cover seeds 5000..last with no gap or overlap", covered == expected,
        f"{len(seeds)} included + {len(sk_seeds)} skipped over {len(expected)} seeds")
    add("stop rule: last seed is the 34th inclusion, within 400 seeds",
        len(rows) == N_TARGET and max(seeds) < FIRST_SEED + MAX_SEEDS and summary.get("reached_target") is True, "")
    add("skip reasons are protocol reasons",
        all(s["reason"] in ("no satisfying key", "no repeated used attribute") for s in skipped), "")
    add("progress seeds equal row seeds in order", [p["seed"] for p in progress] == seeds, "")
    add("progress included counter runs 1..n", [p["included"] for p in progress] == list(range(1, len(rows) + 1)), "")
    add("progress times non-decreasing", all(a["t"] <= b["t"] for a, b in zip(progress, progress[1:])), "")
    bad = []
    for r in rows:
        s, o = r["seconds"], r["ops"]
        want_order = ["flatten", "merge"] if r["seed"] % 2 == 0 else ["merge", "flatten"]
        if list(r["order"]) != want_order or list(s.keys()) != want_order or list(o.keys()) != want_order:
            bad.append((r["seed"], "order"))
        if r["leaves"] not in SIZES:
            bad.append((r["seed"], "leaves"))
        if not (s["merge"] > 0 and s["flatten"] > 0):
            bad.append((r["seed"], "nonpositive time"))
            continue
        if not close(r["log_ratio"], math.log(s["merge"] / s["flatten"])):
            bad.append((r["seed"], "log_ratio identity"))
        if not close(r["seconds_saved"], s["flatten"] - s["merge"]):
            bad.append((r["seed"], "seconds_saved identity"))
        if r["pairings_saved"] != o["flatten"].get("pairing", 0) - o["merge"].get("pairing", 0):
            bad.append((r["seed"], "pairings_saved identity"))
        if o["merge"] == o["flatten"]:
            bad.append((r["seed"], "ineligible: merge counts equal flatten"))
        if o["flatten"].get("exp_g1", 0) or o["flatten"].get("exp_g2", 0):
            bad.append((r["seed"], "flatten used source-group exponentiations"))
        cm = sum(PAPER_MS[k] * v for k, v in o["merge"].items())
        cf = sum(PAPER_MS[k] * v for k, v in o["flatten"].items())
        if r["paper_units_merge_ge_flatten"] is not (cm >= cf):
            bad.append((r["seed"], "paper_units flag"))
        if r["correct"] is not True:
            bad.append((r["seed"], "decryption incorrect"))
    add("per-row identities, order rule, eligibility and correctness", not bad, json.dumps(bad[:10]))
    rec = recompute(rows)
    mism = [k for k, v in rec.items() if not close(v, summary["summary"].get(k))]
    add("summary.json equals recomputation from rows", not mism, f"mismatched: {mism}")
    add("sign test floor: merge faster on at least 24 of 34 agrees with verdict",
        rec["verdict"] != "merge faster" or rec["merge_faster_trees"] >= 24, f"{rec['merge_faster_trees']} of {rec['n']}")
    return checks, rec


def main(run_dir, out_rel):
    rd = os.path.join(PKG, run_dir)
    files = {f"{run_dir}/{n}": os.path.join(rd, n) for n in ("rows.jsonl", "progress.jsonl", "summary.json")}
    rows = read_jsonl(files[f"{run_dir}/rows.jsonl"])
    progress = read_jsonl(files[f"{run_dir}/progress.jsonl"])
    with open(files[f"{run_dir}/summary.json"]) as f:
        summary = json.load(f)
    checks, rec = run_checks(rows, progress, summary)

    freeze = json.load(open(os.path.join(PKG, "results/freeze.json")))
    changed = [p for p, h in freeze["files"].items() if sha256(os.path.join(PKG, p)) != h]
    checks.append({"name": "sealed files match freeze.json hashes", "ok": not changed, "detail": f"changed: {changed}"})
    name = os.path.basename(run_dir.rstrip("/"))
    cands = [os.path.join(PKG, "results/receipts", f"{name}{suf}.json.gz") for suf in ("-run", "")]
    receipt = next((c for c in cands if os.path.exists(c)), cands[0])
    inputs = {k: sha256(v) for k, v in files.items()}
    if os.path.exists(receipt):
        r = json.load(gzip.open(receipt))
        out = r.get("stdout", "")
        printed = json.loads(out[out.index("{"):]) if "{" in out else {}
        ok = r.get("returncode") == 0 and not r.get("timed_out") and all(close(v, printed.get(k)) for k, v in rec.items())
        checks.append({"name": "receipt exit 0 and printed summary equals recomputation", "ok": ok, "detail": os.path.relpath(receipt, PKG)})
        inputs[os.path.relpath(receipt, PKG)] = sha256(receipt)
    else:
        checks.append({"name": "run receipt present", "ok": False, "detail": f"missing {os.path.relpath(receipt, PKG)}"})

    def rejected(rs, ps, sm):
        try:
            c, _ = run_checks(rs, ps, sm)
            return not all(x["ok"] for x in c)
        except (KeyError, ValueError, ZeroDivisionError, TypeError):
            return True

    corruptions = []
    rs = copy.deepcopy(rows); rs[0], rs[1] = rs[1], rs[0]
    corruptions.append(("reorder: swap rows 1 and 2", rs, progress, summary))
    rs = copy.deepcopy(rows); rs[5]["seconds"]["merge"] *= 1.5
    corruptions.append(("score change: merge time of row 6 times 1.5", rs, progress, summary))
    rs = copy.deepcopy(rows); rs[5]["seconds"]["merge"] *= 1.5
    rs[5]["log_ratio"] = math.log(rs[5]["seconds"]["merge"] / rs[5]["seconds"]["flatten"])
    rs[5]["seconds_saved"] = rs[5]["seconds"]["flatten"] - rs[5]["seconds"]["merge"]
    corruptions.append(("score change with consistent row fields, summary left as is", rs, progress, summary))
    corruptions.append(("membership change: drop the last row", copy.deepcopy(rows[:-1]), progress[:-1], summary))
    sm = copy.deepcopy(summary); moved = sm["skipped"].pop(0)
    rs = copy.deepcopy(rows) + [dict(copy.deepcopy(rows[-1]), seed=moved["seed"])]
    corruptions.append(("membership change: skipped seed moved into the cohort", rs, progress, sm))
    rs = copy.deepcopy(rows); rs[3]["correct"] = False
    corruptions.append(("label flip: correct true to false on row 4", rs, progress, summary))
    rs = copy.deepcopy(rows); rs[2]["paper_units_merge_ge_flatten"] = not rs[2]["paper_units_merge_ge_flatten"]
    corruptions.append(("label flip: paper-units flag on row 3", rs, progress, summary))
    sm = copy.deepcopy(summary); sm["summary"]["verdict"] = "inconclusive"
    corruptions.append(("label flip: verdict", rows, progress, sm))
    rs = copy.deepcopy(rows); rs[4]["order"] = list(reversed(rs[4]["order"]))
    corruptions.append(("label flip: run order of row 5", rs, progress, summary))
    tests = [{"name": n, "rejected": rejected(a, b, c)} for n, a, b, c in corruptions]

    passed = all(c["ok"] for c in checks) and all(t["rejected"] for t in tests)
    record = {"validator": "validate/validate_extension.py", "run_dir": run_dir, "inputs": inputs, "passed": passed,
              "checks": checks, "corruption_tests": tests,
              "recomputed": {"primary_endpoint": rec["mean_log_ratio"], **rec}}
    out_path = os.path.join(PKG, out_rel)
    with open(out_path, "x") as f:
        json.dump(record, f, indent=1)
    print(json.dumps({"passed": passed, "failed_checks": [c["name"] for c in checks if not c["ok"]],
                      "unrejected": [t["name"] for t in tests if not t["rejected"]],
                      "primary_endpoint": rec["mean_log_ratio"], "verdict": rec["verdict"]}, indent=1))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
