"""Check an exported tree comparison against the data bundled with the site. Exit 0 only if every field matches."""
import hashlib
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CANDIDATES = [os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")]


def main(path):
    exp = json.load(open(path))
    data = json.load(open(next(p for p in CANDIDATES if os.path.exists(p))))
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    problems = []
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("bundled data.json does not match its own sha256")
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("export data_sha256 differs from the bundled data")
    if exp.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    known = {c["id"] for c in data["claims"]}
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= known:
        problems.append("claim_ids missing or unknown")
    if exp.get("kind") != "cpabe-tree-comparison":
        problems.append("unexpected kind")
    trees = {t["seed"]: t for t in data["trees"]}
    tree = exp.get("tree", {})
    src = trees.get(tree.get("seed"))
    if src is None:
        problems.append("seed not in the bundled data")
    else:
        for k, v in src.items():
            if tree.get(k) != v:
                problems.append(f"field {k} differs from the bundled data")
        ratio = math.log(src["seconds"]["merge"] / src["seconds"]["flatten"])
        if abs(ratio - src["log_ratio"]) > 1e-9:
            problems.append("log_ratio does not match the seconds")
        faster = "merge" if src["seconds"]["merge"] < src["seconds"]["flatten"] else "flatten"
        if exp.get("faster") != faster:
            problems.append("faster label does not match the seconds")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
