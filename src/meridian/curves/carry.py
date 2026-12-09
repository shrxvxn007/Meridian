"""Par-bond carry and roll-down in bp per unit of receive DV01."""

import numpy as np
from numpy.typing import NDArray
import pandas as pd

Array = NDArray[np.float64]


def duration(terms: Array, rates: Array, coupons: int) -> Array:
    """Modified duration in years for par yields in percent and coupons paid per year."""
    y = rates / 100
    with np.errstate(invalid="ignore", divide="ignore"):
        d = -np.expm1(-coupons * terms * np.log1p(y / coupons)) / y
    return np.asarray(np.where(abs(y) < 1e-12, terms, d), dtype=float)


def carry_roll(
    wide: pd.DataFrame, funding: pd.Series, terms: Array, years: float, coupons: int
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Carry and roll for the stated holding period (years), from each day's curve."""
    rates = wide.reindex(columns=terms).to_numpy(dtype=float)
    order = np.argsort(wide.columns.to_numpy(dtype=float))
    all_t = np.asarray(wide.columns, dtype=float)[order]
    near = []
    for row in wide.to_numpy(dtype=float)[:, order]:
        finite = np.isfinite(row)
        near.append(
            np.interp(terms - years, all_t[finite], row[finite], left=np.nan, right=np.nan)
            if finite.any()
            else np.full(len(terms), np.nan)
        )
    fund = funding.dropna().sort_index().reindex(wide.index, method="ffill").to_numpy()[:, None]
    c = (rates - fund) * 100 * years / duration(terms, rates, coupons)
    return (
        pd.DataFrame(c, index=wide.index, columns=terms),
        pd.DataFrame(100 * (rates - np.asarray(near)), index=wide.index, columns=terms),
    )
