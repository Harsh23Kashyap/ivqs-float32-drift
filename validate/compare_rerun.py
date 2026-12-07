"""Compare the clean rerun directory with the sealed run under PROTOCOL.md's rerun tolerance.

Usage: python -B validate/compare_rerun.py results/extension results/rerun-1 results/rerun.json
"""
import hashlib
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRIMARY_TOL = 1e-12
EXCLUDED = ("seconds",)


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def flatten(obj, prefix=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from flatten(v, f"{prefix}.{k}" if prefix else k)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from flatten(v, f"{prefix}[{i}]")
    else:
        yield prefix, obj


def main(orig_rel, new_rel, out_rel):
    orig, new = os.path.join(PKG, orig_rel), os.path.join(PKG, new_rel)
    differences, compared = [], []
    npys = sorted(f for f in os.listdir(orig) if f.endswith(".npy"))
    missing = sorted(set(npys) ^ {f for f in os.listdir(new) if f.endswith(".npy")})
    differences += [f"file present in only one run: {m}" for m in missing]
    same_bytes = 0
    for f in npys:
        if f in missing:
            continue
        compared.append(f"{new_rel}/{f} (sha256)")
        if sha256(os.path.join(orig, f)) == sha256(os.path.join(new, f)):
            same_bytes += 1
        else:
            differences.append(f"{f}: sha256 differs")
    with open(os.path.join(orig, "summary.json")) as f:
        a = dict(flatten(json.load(f)))
    with open(os.path.join(new, "summary.json")) as f:
        b = dict(flatten(json.load(f)))
    keys = sorted(set(a) | set(b))
    excluded = [k for k in keys if k.split(".")[-1] in EXCLUDED]
    max_abs = 0.0
    n_fields = 0
    for k in keys:
        if k in excluded:
            continue
        n_fields += 1
        if k not in a or k not in b:
            differences.append(f"summary field present in only one run: {k}")
        elif a[k] != b[k]:
            if isinstance(a[k], float) and isinstance(b[k], float):
                max_abs = max(max_abs, abs(a[k] - b[k]))
            differences.append(f"summary.{k}: {a[k]} vs {b[k]}")
    primary_keys = ["results.box999-n100.log10_C_over_A.median", "results.box999-n100.log10_C_over_A.ci95[0]",
                    "results.box999-n100.log10_C_over_A.ci95[1]"]
    primary_ok = all(abs(a[k] - b[k]) <= PRIMARY_TOL for k in primary_keys)
    compared += [f"{new_rel}/summary.json: {n_fields} fields, every field except the per-condition seconds"]
    record = {
        "label": "clean rerun",
        "environment": ("the locked environment/.venv (CPython 3.13.14, numpy 2.5.5 from environment/uv.lock), no new build; "
                        "python -B with PYTHONDONTWRITEBYTECODE=1, PYTHONPYCACHEPREFIX set to an empty directory so no "
                        "existing .pyc was read, PYTHONNOUSERSITE=1, and a minimal environment (PATH, HOME) with no credentials"),
        "commands": [
            "cd <toolkit> && python3 -m prt heavy -- python3 -c \"<run_with_receipt([<package>/environment/.venv/bin/python, -B, "
            "<package>/scripts/run_extension.py, --out, results/rerun-1], <package>/results/receipt-rerun-1.json.gz, cwd=<package>, "
            "env=<minimal env above>)>\" > <package>/results/rerun-1-heavy.log 2>&1",
            f"<package>/environment/.venv/bin/python -B validate/compare_rerun.py {orig_rel} {new_rel} {out_rel}",
        ],
        "runner_exit": ("returncode 1: the runner wrote every output and summary.json to results/rerun-1, then stopped with "
                        "FileExistsError when it tried to create results/extension-run.json, which the sealed run already holds; "
                        "results/extension-run.json was not changed"),
        "compared": compared,
        "excluded_fields": ["summary.json results.*.seconds (timings)", "progress.jsonl (timestamps and timings)"],
        "tolerances": {"npy files": "byte-identical sha256",
                       "summary.json fields": "exact equality",
                       "primary median and 95% interval (results.box999-n100.log10_C_over_A)": f"{PRIMARY_TOL} decades (PROTOCOL.md, this laptop)"},
        "npy_identical": f"{same_bytes} of {len(npys)}",
        "summary_fields_equal": f"{n_fields - sum(1 for d in differences if d.startswith('summary'))} of {n_fields}",
        "max_abs_numeric_difference": max_abs,
        "primary_within_tolerance": primary_ok,
        "matched": not differences and primary_ok,
        "differences": differences,
    }
    with open(os.path.join(PKG, out_rel), "x") as f:
        json.dump(record, f, indent=1)
    print(json.dumps({k: record[k] for k in ("npy_identical", "summary_fields_equal", "max_abs_numeric_difference",
                                             "primary_within_tolerance", "matched")}, indent=1))
    return 0 if record["matched"] else 1


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:4]))
