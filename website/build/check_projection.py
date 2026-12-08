"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    rows = [json.loads(line) for line in open(os.path.join(PKG, "results", "extension", "rows.jsonl")) if line.strip()]
    by_seed = {r["seed"]: r for r in rows}
    if len(data["trees"]) != len(rows):
        problems.append("tree count differs from rows.jsonl")
    for t in data["trees"]:
        src = by_seed.get(t["seed"])
        if not src or any(src[k] != v for k, v in t.items()):
            problems.append(f"tree {t['seed']} differs from rows.jsonl")
    summary = json.load(open(os.path.join(PKG, "results", "extension", "summary.json")))["summary"]
    for k, v in data["summary"].items():
        if summary[k] != v:
            problems.append(f"summary {k} differs from summary.json")
    for cid in data["claim_ids_for_export"]:
        if cid not in claims:
            problems.append(f"export claim {cid} not in claims.json")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
