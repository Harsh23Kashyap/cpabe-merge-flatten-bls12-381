import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import run_extension as rx  # noqa: E402


def test_summarize_verdicts():
    def rows(vals):
        return [{"log_ratio": v, "pairings_saved": i, "seconds_saved": -v, "paper_units_merge_ge_flatten": True,
                 "correct": True} for i, v in enumerate(vals)]
    assert rx.summarize(rows([-0.3, -0.4, -0.35, -0.32]))["verdict"] == "merge faster"
    assert rx.summarize(rows([0.3, 0.4, 0.35, 0.32]))["verdict"] == "merge slower"
    assert rx.summarize(rows([0.001, -0.001, 0.002, -0.002]))["verdict"] == "tie"


def test_refuses_existing_output(tmp_path, monkeypatch):
    monkeypatch.setattr(rx, "check_seal", lambda pkg: [])
    monkeypatch.setattr(rx, "PKG", tmp_path)
    monkeypatch.setattr(rx, "N_TARGET", 0)
    rx.main("out")
    with pytest.raises(FileExistsError):
        rx.main("out")


def test_refuses_broken_seal(monkeypatch):
    monkeypatch.setattr(rx, "check_seal", lambda pkg: ["changed: PROTOCOL.md"])
    with pytest.raises(SystemExit):
        rx.main("never-written")


def test_spearman_monotone():
    assert rx.spearman([1, 2, 3, 4], [2, 4, 6, 9]) == pytest.approx(1.0)
