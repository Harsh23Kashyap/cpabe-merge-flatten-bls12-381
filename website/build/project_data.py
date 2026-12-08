"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims]}
    rows = [json.loads(line) for line in open(os.path.join(PKG, "results", "extension", "rows.jsonl")) if line.strip()]
    summary = json.load(open(os.path.join(PKG, "results", "extension", "summary.json")))["summary"]
    keep = ("seed", "leaves", "order", "seconds", "ops", "correct", "log_ratio", "pairings_saved", "seconds_saved", "paper_units_merge_ge_flatten")
    data["trees"] = [{k: r[k] for k in keep} for r in rows]
    data["summary"] = {k: summary[k] for k in ("n", "mean_log_ratio", "ci95", "merge_faster_trees", "paper_units_merge_ge_flatten", "all_correct", "verdict")}
    data["claim_ids_for_export"] = ["C1", "C5", "C6", "C7"]
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
