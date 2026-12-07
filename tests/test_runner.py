import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import run_extension  # noqa: E402
from guard import sha256_file  # noqa: E402


def _package(tmp_path, content="sealed"):
    (tmp_path / "results").mkdir()
    (tmp_path / "PROTOCOL.md").write_text(content)
    seal = {"files": {"PROTOCOL.md": sha256_file(str(tmp_path / "PROTOCOL.md"))}}
    (tmp_path / "results" / "freeze.json").write_text(json.dumps(seal))
    return tmp_path


def test_preflight_passes_on_intact_seal(tmp_path):
    assert run_extension.preflight(str(_package(tmp_path))) == []


def test_preflight_refuses_changed_protocol(tmp_path):
    pkg = _package(tmp_path)
    (pkg / "PROTOCOL.md").write_text("edited after the seal")
    assert run_extension.preflight(str(pkg)) == ["changed: PROTOCOL.md"]


def test_preflight_refuses_without_seal(tmp_path):
    assert run_extension.preflight(str(tmp_path))[0].startswith("no seal")


def test_preflight_refuses_existing_results(tmp_path):
    pkg = _package(tmp_path)
    (pkg / "results" / "extension").mkdir()
    (pkg / "results" / "extension" / "summary.json").write_text("{}")
    assert any("already holds results" in p for p in run_extension.preflight(str(pkg)))


def test_cohort_rule_is_fixed():
    assert (run_extension.EVAL_SEED, run_extension.PAIRS, run_extension.VERTICES) == (20261202, 50, 200)
    assert run_extension.STEPS == (100, 400, 1600)
