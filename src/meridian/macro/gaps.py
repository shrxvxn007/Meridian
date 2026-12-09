"""Endpoint HP trends and calendar-aligned observable macro inputs."""

import numpy as np
import pandas as pd

from meridian.config import Macro


def one_sided_hp(series: pd.Series, smoothing: float) -> pd.Series:
    """HP endpoint in O(n), using the diffuse local-linear-trend state recursion.

    The first two observations can fit a straight line exactly. At t=1 the
    level and slope error covariance is [[1,1],[1,2]] in measurement-variance units.
    """
    data = series.dropna().to_numpy(dtype=float)
    result = data.copy()
    if len(data) >= 2:
        state = np.array([data[1], data[1] - data[0]])
        cov = np.array([[1.0, 1.0], [1.0, 2.0]])
        trans = np.array([[1.0, 1.0], [0.0, 1.0]])
        # A shock to the second difference changes both current level and slope.
        for i in range(2, len(data)):
            pred = trans @ state
            prior = trans @ cov @ trans.T + np.ones((2, 2)) / smoothing
            gain = prior[:, 0] / (1 + prior[0, 0])
            state = pred + gain * (data[i] - pred[0])
            cov = prior - np.outer(gain, prior[0])
            result[i] = state[0]
    return pd.Series(result, index=series.dropna().index).reindex(series.index)


def available(series: pd.Series, dates: pd.DatetimeIndex, lag: int) -> pd.Series:
    """Forward-fill only after a fixed release lag in calendar months."""
    s = series.dropna().copy()
    s.index = s.index.to_period("M").to_timestamp("M") + pd.offsets.MonthEnd(lag)
    return s.reindex(dates, method="ffill")


def uk_macro(
    rate: pd.Series, cpi: pd.Series, unemployment: pd.Series, gdp: pd.Series, cfg: Macro
) -> pd.DataFrame:
    policy = rate.resample("ME").last().dropna()
    d = policy.index
    trend = one_sided_hp(unemployment, cfg.hp_monthly)
    u = available(unemployment, d, cfg.uk_labour_lag)
    star = available(trend, d, cfg.uk_labour_lag)
    if cfg.uk_gap == "okun":
        gap = -cfg.okun * (u - star)
    else:
        log_gdp = np.log(gdp)
        gap = available(
            100 * (log_gdp - one_sided_hp(log_gdp, cfg.hp_quarterly)), d, cfg.uk_quarterly_lag
        )
    return pd.DataFrame(
        {
            "policy_rate": policy,
            "inflation": available(cpi, d, cfg.uk_cpi_lag),
            "unemployment": u,
            "u_star": star,
            "gap": gap,
        }
    ).rename_axis("date")
