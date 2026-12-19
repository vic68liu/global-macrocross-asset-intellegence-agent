"""Reproducibility fingerprint for backtest results (E3-007).

Hashes folds and rounded returns so identical inputs/params produce identical
signatures (T-E3-06).
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Sequence

from app.backtest.engine import FoldResult


def fingerprint(results: Sequence[FoldResult]) -> str:
    payload = [
        {
            "fold": [
                result.fold.train_start,
                result.fold.train_end,
                result.fold.test_start,
                result.fold.test_end,
            ],
            "total_return": round(result.total_return, 12),
            "n_trades": result.n_trades,
        }
        for result in results
    ]
    encoded = json.dumps(payload, sort_keys=True).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()