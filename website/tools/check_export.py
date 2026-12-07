"""Check a pair report exported from the site against data.json and the saved .npy outputs.

Usage, from the package root: python3 website/tools/check_export.py <report.json>
Exit 0 and PASS when every value in the report matches; exit 1 with the differences otherwise.
"""
import hashlib
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "build"))
from project_data import per_pair_error  # noqa: E402

ARMS = ("A", "B", "C", "D")


def load_data():
    for rel in ("website/dist/data.json", "website/public/data.json"):
        path = os.path.join(PKG, rel)
        if os.path.exists(path):
            return json.load(open(path))
    raise SystemExit("FAIL no data.json; run npm run build in website/ first")


def check(report, data):
    problems = []
    need = ("schema", "kind", "package_version", "data_sha256", "claim_ids", "condition", "pair", "errors",
            "log10_C_over_A", "log10_B_over_A", "C_below_A", "cohort_median_C_over_A")
    missing = [k for k in need if k not in report]
    if missing:
        return [f"missing fields: {', '.join(missing)}"]
    if report["schema"] != 1 or report["kind"] != "vqs-drift-pair-report":
        problems.append("not a pair report (schema or kind)")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    digest = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()
    if digest != data["data_sha256"] or report["data_sha256"] != digest:
        problems.append("data_sha256 does not match data.json")
    if report["package_version"] != data["package_version"]:
        problems.append("package_version differs from data.json")
    claim_ids = {c["id"] for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    if not report["claim_ids"] or not set(report["claim_ids"]) <= claim_ids:
        problems.append(f"claim_ids not in claims.json: {report['claim_ids']}")
    cond = next((c for c in data["conditions"] if c["id"] == report["condition"]), None)
    if cond is None:
        return problems + [f"unknown condition {report['condition']}"]
    n = len(cond["errors"]["A"])
    if not isinstance(report["pair"], int) or not 1 <= report["pair"] <= n:
        return problems + [f"pair {report['pair']} outside 1 to {n}"]
    i = report["pair"] - 1
    for arm in ARMS:
        saved = per_pair_error(os.path.join(PKG, "results", "extension", f"{cond['id']}-{arm}-sigma_d.npy"))[i]
        if report["errors"].get(arm) != cond["errors"][arm][i] or report["errors"].get(arm) != saved:
            problems.append(f"arm {arm} error {report['errors'].get(arm)} differs from the saved output {saved}")
    e = report["errors"]
    if all(isinstance(e.get(a), float) and e[a] > 0 for a in ("A", "B", "C")):
        if abs(report["log10_C_over_A"] - math.log10(e["C"] / e["A"])) > 1e-12:
            problems.append("log10_C_over_A does not follow from the errors")
        if abs(report["log10_B_over_A"] - math.log10(e["B"] / e["A"])) > 1e-12:
            problems.append("log10_B_over_A does not follow from the errors")
        if report["C_below_A"] is not (e["C"] < e["A"]):
            problems.append("C_below_A does not follow from the errors")
    if report["cohort_median_C_over_A"] != cond["median_C_over_A"]:
        problems.append("cohort median differs from data.json")
    return problems


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    report = json.load(open(sys.argv[1]))
    problems = check(report, load_data())
    for p in problems:
        print("FAIL", p)
    if problems:
        sys.exit(1)
    print(f"export check PASS: pair {report['pair']} of {report['condition']}, 4 arm errors match the saved outputs, claims {', '.join(report['claim_ids'])}")


if __name__ == "__main__":
    main()
