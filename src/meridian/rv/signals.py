"""Close-of-day signals. Exposure becomes effective on the next observed interval."""

import numpy as np
import pandas as pd
from numpy.typing import NDArray

Array = NDArray[np.float64]


def zscore(level: pd.Series, window: int) -> pd.Series:
    """Standardise a close against the preceding window, excluding that close."""
    past = level.shift().rolling(window, min_periods=window)
    return (level - past.mean()) / past.std().replace(0, np.nan)


def fly_signal(
    z: pd.Series, expected: pd.Series, entry: float, exit_z: float, max_hold: int, filtered: bool
) -> pd.Series:
    """Select receive (+1), pay (−1) or flat at each close from z and signed carry in bp."""
    positions = np.zeros(len(z))
    side, held = 0, 0
    for i, (score, carry) in enumerate(zip(z, expected, strict=True)):
        if side:
            if not np.isfinite(score) or abs(score) <= exit_z or held >= max_hold:
                side, held = 0, 0
        elif np.isfinite(score) and abs(score) >= entry:
            candidate = 1 if score < 0 else -1
            if not filtered or candidate * carry > 0:
                side = candidate
        positions[i] = side
        held += int(side != 0)
    return pd.Series(positions, index=z.index)


def policy_signal(dates: pd.DatetimeIndex, gaps: pd.Series, threshold: float) -> pd.Series:
    """Re-evaluate at calendar month end, with weekend signals effective next trading day."""
    available = gaps.sort_index()
    previous = dates.to_period("M") - 1
    out = available.reindex(previous.to_timestamp("M")).to_numpy(dtype=float, copy=True)
    # On the actual calendar month end its close and policy gap are already available.
    mask = dates.is_month_end
    out[mask] = available.reindex(dates[mask]).to_numpy(dtype=float)
    return pd.Series(np.where(out > threshold, 1.0, np.where(out < -threshold, -1.0, 0.0)), index=dates)


def hold_weights(side: pd.Series, weights: pd.DataFrame) -> pd.DataFrame:
    """Lock DV01 hedge ratios on entry until exit or reversal."""
    entry = side.ne(side.shift()) & side.ne(0)
    return weights.where(entry, axis=0).ffill().mul(side, axis=0).where(side.ne(0), 0, axis=0)
