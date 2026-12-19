"""Backtest report artifact tests (E3 deliverable)."""

import json

from app.backtest.engine import run_walk_forward
from app.backtest.report import build_report, write_report

RETURNS = [0.01, 0.02, -0.01] * 10


def _strategy(history):
    return 1.0 if history and sum(history[-3:]) > 0 else -1.0


def _results():
    return run_walk_forward(RETURNS, train_size=10, test_size=5, strategy=_strategy)


def test_report_contains_fingerprint_and_folds(tmp_path) -> None:
    results = _results()

    report = build_report(results)

    assert report["fingerprint"]
    assert report["summary"]["n_folds"] == len(results)
    assert len(report["folds"]) == len(results)

    path = write_report(report, tmp_path / "report.json")
    assert path.exists()
    assert json.loads(path.read_text(encoding="utf-8")) == report


def test_report_is_reproducible() -> None:
    assert build_report(_results()) == build_report(_results())