"""Profiled NSS fits to continuously compounded zero yields (%, maturity in years)."""

from dataclasses import dataclass

import numpy as np
import pandas as pd
from numpy.typing import NDArray
from scipy.optimize import minimize

from meridian.config import Curves

Array = NDArray[np.float64]


@dataclass(frozen=True)
class Fit:
    beta: Array
    decay: Array
    rmse_bp: float
    n_points: int


def basis(terms: Array, decay: Array) -> Array:
    """Return the four NSS yield loadings for positive maturities and decays in years."""
    x = terms[:, None] / decay
    exp = np.exp(-x)
    level = -np.expm1(-x) / x
    return np.column_stack(
        (np.ones(len(terms)), level[:, 0], level[:, 0] - exp[:, 0], level[:, 1] - exp[:, 1])
    )


def fit_curve(terms: Array, rates: Array, cfg: Curves, previous: Fit | None = None) -> Fit:
    """Fit continuously compounded spot yields in percent and return unweighted RMSE in bp."""
    good = np.isfinite(rates) & np.isfinite(terms) & (terms > 0)
    t, y = terms[good], rates[good]
    if len(y) < 6:
        raise ValueError("Six observed maturities required")
    bounds = np.array([cfg.lambda1, cfg.lambda2], dtype=float)
    gap = cfg.lambda_gap

    # Optimise the second decay in [0,1] conditional on the first decay. This
    # enforces the minimum separation even at either boundary.
    def decode(x: Array) -> Array:
        floor = max(bounds[1, 0], x[0] + gap + 1e-8)
        return np.array([x[0], floor + (bounds[1, 1] - floor) * x[1]])

    def encode(d: Array) -> Array:
        floor = max(bounds[1, 0], d[0] + gap + 1e-8)
        return np.array([d[0], np.clip((d[1] - floor) / (bounds[1, 1] - floor), 0, 1)])

    root_w = np.ones_like(t) if cfg.weights == "equal" else 1 / np.sqrt(t)
    if np.ptp(y) < 1e-12:
        return Fit(np.array([y[0], 0, 0, 0]), decode(np.array([bounds[0].mean(), 0.5])), 0.0, len(y))

    def solve(d: Array) -> tuple[Array, Array, Array]:
        a = basis(t, d)
        beta = np.linalg.lstsq(a * root_w[:, None], y * root_w, rcond=None)[0]
        return beta, a @ beta - y, a

    def objective(x: Array) -> tuple[float, Array]:
        d = decode(x)
        b, res, a = solve(d)
        xs = t[:, None] / d
        exp = np.exp(-xs)
        curvature = a[:, 2:]
        db = curvature / d
        db[:, 0] = b[1] * db[:, 0] + b[2] * (curvature[:, 0] - xs[:, 0] * exp[:, 0]) / d[0]
        db[:, 1] = b[3] * (curvature[:, 1] - xs[:, 1] * exp[:, 1]) / d[1]
        weight = root_w**2
        gradient = 2e4 * (db.T @ (weight * res)) / weight.sum()
        floor = max(bounds[1, 0], d[0] + gap + 1e-8)
        grad1 = gradient[0] + (gradient[1] * (1 - x[1]) if floor > bounds[1, 0] else 0.0)
        return float(1e4 * np.average(res**2, weights=weight)), np.array(
            [grad1, gradient[1] * (bounds[1, 1] - floor)]
        )

    def refine(x: Array) -> Fit:
        result = minimize(
            objective,
            x,
            jac=True,
            method="L-BFGS-B",
            bounds=[tuple(bounds[0]), (0.0, 1.0)],
            options={"ftol": 1e-10, "maxiter": 80},
        )
        d = decode(result.x)
        beta, res, _ = solve(d)
        return Fit(beta, d, float(100 * np.sqrt(np.mean(res**2))), len(y))

    if previous is not None:
        fit = refine(encode(previous.decay))
        if fit.rmse_bp <= cfg.warm_ratio * max(previous.rmse_bp, 1e-8):
            return fit
    candidates = [
        np.array([one, two])
        for one in np.linspace(float(bounds[0, 0]), float(bounds[0, 1]), int(cfg.grid_steps))
        for two in np.linspace(0, 1, cfg.grid_steps)
    ]
    start = min(candidates, key=lambda x: objective(x)[0])
    cold = refine(start)
    return cold if previous is None or cold.rmse_bp < fit.rmse_bp else fit


def daily_fit(wide: pd.DataFrame, cfg: Curves) -> pd.DataFrame:
    """Fit each dated row of percent yields, carrying decay estimates across observed dates."""
    rows = []
    previous = None
    for day, row in zip(wide.index, wide.to_numpy(dtype=float), strict=True):
        if np.isfinite(row).sum() < 6:
            continue
        previous = fit_curve(np.asarray(wide.columns, dtype=float), row, cfg, previous)
        rows.append((day, *previous.beta, *previous.decay, previous.rmse_bp, previous.n_points))
    frame = pd.DataFrame(
        rows,
        columns=[
            "date",
            "beta0",
            "beta1",
            "beta2",
            "beta3",
            "lambda1",
            "lambda2",
            "rmse_bp",
            "n_points",
        ],
    )
    return frame.assign(flagged=frame.rmse_bp.gt(cfg.flag_rmse_bp))


def published_yields(frame: pd.DataFrame, terms: Array) -> Array:
    """Evaluate one set of GSW/NSS parameters per row, in percent."""
    b = frame[["beta0", "beta1", "beta2", "beta3"]].to_numpy(dtype=float)
    d = frame[["lambda1", "lambda2"]].to_numpy(dtype=float)
    x1 = terms[None, :] / d[:, 0, None]
    x2 = terms[None, :] / d[:, 1, None]
    l1, l2 = -np.expm1(-x1) / x1, -np.expm1(-x2) / x2
    return np.asarray(
        b[:, 0, None]
        + b[:, 1, None] * l1
        + b[:, 2, None] * (l1 - np.exp(-x1))
        + b[:, 3, None] * (l2 - np.exp(-x2)),
        dtype=float,
    )


def gsw_parameters(frame: pd.DataFrame) -> pd.DataFrame:
    return frame.rename(
        columns={**{f"BETA{i}": f"beta{i}" for i in range(4)}, "TAU1": "lambda1", "TAU2": "lambda2"}
    )


def treasury_proxy(frame: pd.DataFrame, months: int, step: int) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Three-month Treasury forwards with term premium. All yields in percent."""
    parameters = ["beta0", "beta1", "beta2", "beta3", "lambda1", "lambda2"]
    data = gsw_parameters(frame).dropna(subset=parameters).set_index("date").sort_index()
    data = data.groupby(data.index.to_period("M")).tail(1)
    h = np.arange(1, months + 1)
    right = np.ceil(h / step) * step / 12
    left = right - step / 12
    z = published_yields(data, right)
    zprev = published_yields(data, np.where(left > 0, left, 1.0))
    fw = (right * z - left * zprev) / (right - left)
    idx = data.index.to_period("M").to_timestamp("M")
    return pd.DataFrame(fw, index=idx, columns=h), pd.DataFrame(
        published_yields(data, h / 12), index=idx, columns=h
    )
