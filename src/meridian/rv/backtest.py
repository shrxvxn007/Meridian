"""Walk-forward DV01-space accounting, including both portfolio boundary costs."""

from typing import Any

import numpy as np
import pandas as pd
from numpy.typing import NDArray

from meridian.rv.signals import hold_weights

Array = NDArray[np.float64]


def ledger(
    positions: pd.DataFrame,
    moves: pd.DataFrame,
    carry: pd.DataFrame,
    roll: pd.DataFrame,
    cost: Array,
    side: pd.Series,
) -> pd.DataFrame:
    """Positions are *held* over each return row; moves, carry and roll are bp."""
    w = positions.to_numpy(dtype=float)
    if not len(w):
        return pd.DataFrame(
            columns=["yield", "carry", "roll", "costs", "turnover", "side", "pnl"], index=positions.index
        )
    if not np.isfinite(w).all():
        raise ValueError("Nonfinite trade weights")
    change = np.abs(np.diff(w, axis=0, prepend=np.zeros((1, w.shape[1]))))
    change[-1] += abs(w[-1])
    result = pd.DataFrame(index=positions.index)
    for name, legs in [("yield", -moves), ("carry", carry), ("roll", roll)]:
        values = legs.reindex(index=positions.index, columns=positions.columns).to_numpy(dtype=float)
        if np.any((w != 0) & ~np.isfinite(values)):
            raise ValueError(f"Missing {name} on an open leg")
        result[name] = np.where(w == 0, 0.0, w * values).sum(axis=1)
    result["costs"] = -(change @ cost)
    result["turnover"] = change.sum(axis=1)
    for j, term in enumerate(positions.columns):
        result[f"dv01_{term:g}"] = w[:, j]
    result["side"] = side
    result["pnl"] = result[["yield", "carry", "roll", "costs"]].sum(axis=1)
    return result


def episodes(side: Array) -> tuple[NDArray[np.int64], NDArray[np.int64]]:
    """Return entry and exclusive exit indices of signed holding intervals."""
    before = np.r_[0.0, side[:-1]]
    after = np.r_[side[1:], 0.0]
    return np.flatnonzero((side != 0) & (side != before)), np.flatnonzero(
        (side != 0) & (side != after)
    ) + 1


def metrics(book: pd.DataFrame, year: int) -> dict[str, Any]:
    """Summarise daily bp P&L and signed holdings using the configured trading days per year."""
    pnl = book.pnl.astype(float)
    if len(book) == 0:
        return {
            k: 0 if k in ("days", "trades") else np.nan
            for k in (
                "days",
                "trades",
                "annual_mean",
                "vol",
                "sharpe",
                "hit_rate",
                "avg_hold",
                "max_dd",
                "calmar",
                "turnover",
                "yield",
                "carry",
                "roll",
                "costs",
            )
        }
    mean, vol = float(pnl.mean() * year), float(pnl.std() * np.sqrt(year))
    equity = np.r_[0.0, np.cumsum(pnl.to_numpy())]
    dd = float((np.maximum.accumulate(equity) - equity).max())
    groups = (b for _, b in book.groupby("block", sort=False)) if "block" in book else iter([book])
    holds = []
    for group in groups:
        starts, ends = episodes(group.side.to_numpy(dtype=float))
        holds.extend((ends - starts).tolist())
    out = {
        "days": len(pnl),
        "trades": len(holds),
        "annual_mean": mean,
        "vol": vol,
        "sharpe": mean / vol if vol > 0 else np.nan,
        "hit_rate": float((pnl[book.side != 0] > 0).mean()),
        "avg_hold": float(np.mean(holds)) if holds else np.nan,
        "max_dd": dd,
        "calmar": mean / dd if dd > 0 else np.nan,
        "turnover": float(book.turnover.sum()),
    }
    return out | {name: float(book[name].sum()) for name in ["yield", "carry", "roll", "costs"]}


def baseline_blocks(
    blocks: list[tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]],
    cost: Array,
    draws: int,
    seed: int,
    year: int,
    actual: pd.DataFrame,
) -> tuple[float, int]:
    """Pool simulated P&L moments over disjoint tradable blocks, including idle days."""
    ref = metrics(actual, year)["sharpe"]
    if not np.isfinite(ref) or len(actual) < 2 or not any(b.side.ne(0).any() for b, _, _ in blocks):
        return np.nan, 0
    rng = np.random.default_rng(seed)
    totals = np.zeros(draws)
    squares = np.zeros(draws)
    for book, weights, leg_pnl in blocks:
        s = book.side.to_numpy(dtype=float)
        starts, ends = episodes(s)
        if not len(starts):
            continue
        lengths, tags = ends - starts, s[starts]
        w = weights.to_numpy(dtype=float)
        legs = leg_pnl.to_numpy(dtype=float)
        spare = int(len(s) - lengths.sum())
        for i in range(draws):
            order = rng.permutation(len(starts))
            # Separate adjacent trades of the same sign by a flat day. When a
            # permutation cannot fit, the observed ordering is always feasible.
            if (tags[order][1:] == tags[order][:-1]).sum() > spare:
                order = np.arange(len(starts))
            ordered = tags[order]
            gaps = np.r_[0, (ordered[1:] == ordered[:-1]).astype(int)]
            dividers = np.sort(
                rng.choice(spare - int(gaps.sum()) + len(starts), len(starts), replace=False)
            )
            entries = (
                dividers
                - np.arange(len(starts))
                + np.r_[0, np.cumsum(lengths[order])[:-1]]
                + gaps.cumsum()
            )
            exits = entries + lengths[order]
            exposures = w[entries] * ordered[:, None]
            shifts = np.zeros((len(s) + 1, w.shape[1]))
            np.add.at(shifts, entries, exposures)
            np.add.at(shifts, exits, -exposures)
            held = shifts[:-1].cumsum(axis=0)
            pnl = (held * legs).sum(axis=1) - np.abs(shifts[:-1]) @ cost
            pnl[-1] -= np.abs(shifts[-1]) @ cost
            totals[i] += pnl.sum()
            squares[i] += pnl @ pnl
    count = len(actual)
    sd = np.sqrt(np.maximum(0.0, (squares - totals**2 / count) / (count - 1)))
    with np.errstate(invalid="ignore", divide="ignore"):
        trial = np.sqrt(year) * (totals / count) / sd
    valid = trial[np.isfinite(trial)]
    return (
        (float(100 * ((valid < ref).sum() + 0.5 * (valid == ref).sum()) / len(valid)), len(valid))
        if len(valid)
        else (np.nan, 0)
    )


def strategy_run(
    side: pd.Series,
    weights: pd.DataFrame,
    moves: pd.DataFrame,
    carry: pd.DataFrame,
    roll: pd.DataFrame,
    cost: Array,
    always: bool = False,
) -> pd.DataFrame:
    """Accept start-of-interval sides/ratios already lagged by the calling engine."""
    pos = weights if always else hold_weights(side, weights)
    return ledger(pos, moves, carry, roll, cost, side)
