"""Backtest report artifact (E3 deliverable): reproducible JSON summary."""

from __future__ import annotations

import json
from collections.abc import Sequence
from pathlib import Path

from app.backtest.engine import FoldResult
from app.backtest.metrics import equity_curve, max_drawdown
from app.backtest.repro import fingerprint


def build_report(results: Sequence[FoldResult]) -> dict:
    fold_returns = [result.total_return for result in results]
    curve = equity_curve(fold_returns)
    return {
        "fingerprint": fingerprint(results),
        "folds": [
            {
                "train": [result.fold.train_start, result.fold.train_end],
                "test": [result.fold.test_start, result.fold.test_end],
                "total_return": round(result.total_return, 12),
                "n_trades": result.n_trades,
            }
            for result in results
        ],
        "summary": {
            "n_folds": len(results),
            "total_return": round(curve[-1] / curve[0] - 1.0, 12) if curve else 0.0,
            "max_drawdown": round(max_drawdown(curve), 12),
        },
    }


def write_report(report: dict, path: str | Path) -> Path:
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return destination