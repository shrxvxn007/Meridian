"""Policy forecasts and market-minus-rule gaps, using data available at each origin."""

import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.tsa.api import VAR

from meridian.config import Macro
from meridian.macro.taylor import target


def forward(
    t1: float | np.ndarray, t2: float | np.ndarray, z1: float | np.ndarray, z2: float | np.ndarray
) -> float | np.ndarray:
    """Continuously compounded interval forward in percent; maturities in years."""
    if np.any(np.asarray(t2) <= np.asarray(t1)):
        raise ValueError("Forward interval must have positive length")
    return (np.asarray(t2) * z2 - np.asarray(t1) * z1) / (np.asarray(t2) - np.asarray(t1))


def forecast(econ: pd.DataFrame, horizon: int, lags: int) -> tuple[np.ndarray, np.ndarray]:
    """VAR and random-walk macro forecasts, shape (months, inflation/gap)."""
    values = econ.to_numpy(dtype=float)
    fit = VAR(values).fit(lags)
    return fit.forecast(values[-lags:], horizon), np.tile(values[-1], (horizon, 1))


def market_paths(curve: pd.DataFrame, horizon: int) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Month-end forward and spot panels. Interpolate only within published maturities."""
    terms = np.arange(1, horizon + 1) / 12
    months = pd.RangeIndex(1, horizon + 1)
    if curve.empty:
        empty = pd.DataFrame(index=pd.DatetimeIndex([], name="date"), columns=months, dtype=float)
        return empty.copy(), empty
    closing_dates = curve.groupby(curve.date.dt.to_period("M")).date.max()
    curve = curve[curve.date.isin(closing_dates)]
    daily = {}
    for part, sub in curve.groupby("curve"):
        wide = sub.pivot(index="date", columns="maturity_years", values="rate_pct").sort_index()
        # Preserve an entire close. Taking last independently by column splices days.
        wide = wide.groupby(wide.index.to_period("M")).tail(1)
        panel = []
        for _, row in wide.iterrows():
            clean = row.dropna()
            panel.append(
                np.interp(terms, clean.index.to_numpy(dtype=float), clean, left=np.nan, right=np.nan)
                if len(clean)
                else np.full(horizon, np.nan)
            )
        daily[part.split("_")[-1]] = pd.DataFrame(
            panel, index=wide.index.to_period("M").to_timestamp("M"), columns=np.arange(1, horizon + 1)
        )
    month_ends = closing_dates.index.to_timestamp("M")
    spot = daily.get("spot", pd.DataFrame(index=month_ends, columns=months, dtype=float))
    prior = spot.shift(1, axis=1)
    prior[1] = 0.0
    boot = pd.DataFrame(
        forward(terms - 1 / 12, terms, prior.to_numpy(), spot.to_numpy()),
        index=spot.index,
        columns=spot.columns,
    )
    return daily.get("fwd", boot).combine_first(boot), spot


def paths(
    macro: pd.DataFrame,
    fits: pd.DataFrame,
    market: pd.DataFrame,
    spots: pd.DataFrame,
    cfg: Macro,
    country: str,
) -> pd.DataFrame:
    """Form percent rate paths at each month end and keep later outcomes in separate columns."""
    pi = "inflation" if country == "uk" else "core_inflation"
    econ = macro[[pi, "gap"]]
    months = cfg.horizon
    # A partial final calendar month has no realised month-end forecast outcome.
    spots = spots.loc[: macro.index.max()]
    market = market.loc[: macro.index.max()]
    records = []
    for i in range(cfg.window - 1, len(econ)):
        day = econ.index[i]
        s = fits.loc[day]
        hist = econ.iloc[i + 1 - cfg.window : i + 1]
        if not np.isfinite(s.rho) or hist.isna().to_numpy().any():
            continue
        try:
            var, rw = forecast(hist, months, cfg.var_lags)
        except (ValueError, np.linalg.LinAlgError):
            continue
        rates = [s.actual, s.actual]
        for j in range(months):
            dest = day + pd.offsets.MonthEnd(j + 1)
            realized = econ.loc[dest].to_numpy() if dest in econ.index else [np.nan, np.nan]
            for k, pair in enumerate([var[j], rw[j]]):
                goal = target(pair[0], pair[1], s.r_star, s.phi_pi, s.phi_y, cfg.inflation_target)
                rates[k] = s.rho * rates[k] + (1 - s.rho) * goal
            m = market.at[day, j + 1] if day in market.index else np.nan
            z = spots.at[day, j + 1] if day in spots.index else np.nan
            future = spots.at[dest, j + 1] if dest in spots.index else np.nan
            records.append(
                (
                    day,
                    j + 1,
                    rates[0],
                    rates[1],
                    m,
                    100 * (m - rates[0]),
                    100 * (future - z),
                    var[j, 0] - realized[0],
                    var[j, 1] - realized[1],
                    rw[j, 0] - realized[0],
                    rw[j, 1] - realized[1],
                )
            )
    return pd.DataFrame(
        records,
        columns=[
            "date",
            "months",
            "rule",
            "rule_rw",
            "market",
            "gap_bp",
            "future_change_bp",
            "var_pi_error",
            "var_gap_error",
            "rw_pi_error",
            "rw_gap_error",
        ],
    )


def diagnostics(panel: pd.DataFrame, horizons: list[int]) -> pd.DataFrame:
    """Regress future bp moves on bp gaps, using HAC lags for overlapping monthly horizons."""
    records = []
    for h in horizons:
        f = panel[panel.months == h]
        d = f[["gap_bp", "future_change_bp"]].dropna()
        stats = {"months": h, "n": len(d), "b": np.nan, "t": np.nan, "r2": np.nan}
        if len(d) > 2 and d.gap_bp.nunique() > 1:
            fit = sm.OLS(d.future_change_bp, sm.add_constant(d.gap_bp)).fit(
                cov_type="HAC", cov_kwds={"maxlags": h - 1}
            )
            stats.update(b=fit.params["gap_bp"], t=fit.tvalues["gap_bp"], r2=fit.rsquared)
        for v in ["var_pi", "var_gap", "rw_pi", "rw_gap"]:
            stats[v + "_rmse"] = np.sqrt((f[v + "_error"] ** 2).mean())
        records.append(stats)
    return pd.DataFrame(records)
