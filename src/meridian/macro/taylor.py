"""Smoothed Taylor rules in percent and HAC delta-method uncertainty."""

import numpy as np
import pandas as pd
import statsmodels.api as sm

from meridian.config import Macro


def target(
    pi: float | pd.Series,
    gap: float | pd.Series,
    real: float,
    phi_pi: float,
    phi_y: float,
    pi_star: float,
) -> float | pd.Series:
    """Unsmoothed policy target in percent, with inflation and output gaps in percentage points."""
    return real + pi + phi_pi * (pi - pi_star) + phi_y * gap


def recover(params: np.ndarray, pi_star: float) -> tuple[np.ndarray, np.ndarray]:
    """Return (rho, phi_pi, phi_y, r_star) and its Jacobian in OLS parameter order."""
    c, rho, bpi, by = params
    d = 1 - rho
    if abs(d) < 1e-8:
        raise ValueError("Structural parameters unidentified at unit smoothing")
    phi = bpi / d - 1
    jac = np.array(
        [
            [0, 1, 0, 0],
            [0, bpi / d**2, 1 / d, 0],
            [0, by / d**2, 0, 1 / d],
            [1 / d, (c + pi_star * bpi) / d**2, pi_star / d, 0],
        ]
    )
    return np.array([rho, phi, by / d, c / d + pi_star * phi]), jac


def design(data: pd.DataFrame, cfg: Macro, country: str) -> pd.DataFrame:
    """Align monthly rate levels, inflation and the gap under the configured lower-bound rule."""
    y = data.policy_rate.copy()
    floor = y <= cfg.floor(country) + cfg.elb_band_bp / 100 + 1e-12
    shadow = country == "us" and cfg.elb_handling == "shadow"
    if shadow:
        y = y.mask(floor, data["shadow"])
    pi = data["core_inflation" if country == "us" else "inflation"]
    frame = pd.DataFrame({"y": y, "const": 1.0, "lag": y.shift(), "pi": pi, "gap": data.gap})
    if not shadow:
        frame.loc[floor, "y"] = np.nan
    return frame


def estimate(sample: pd.DataFrame, target_pi: float, lags: int) -> dict:
    """Recover structural coefficients and their delta-method errors from monthly HAC OLS."""
    clean = sample.dropna()
    x = clean[["const", "lag", "pi", "gap"]]
    if len(clean) <= 4 or np.linalg.matrix_rank(x) < 4:
        raise ValueError("Insufficient independent observations")
    fit = sm.OLS(clean.y, x).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    structural, jac = recover(fit.params.to_numpy(), target_pi)
    se = np.sqrt(np.maximum(np.diag(jac @ fit.cov_params().to_numpy() @ jac.T), 0))
    names = ["rho", "phi_pi", "phi_y", "r_star"]
    return dict(zip(names, structural)) | dict(zip([n + "_se" for n in names], se)) | {"n": len(clean)}


def rolling(data: pd.DataFrame, cfg: Macro, country: str) -> pd.DataFrame:
    """Forecast each month's rate from last month's information; keep every estimable window."""
    frame = design(data, cfg, country)
    out = pd.DataFrame(index=data.index)
    pi = frame.pi
    for name, phi_y in [("taylor", cfg.phi_y), ("balanced", cfg.balanced_phi_y)]:
        out[name] = target(pi, data.gap, cfg.real_neutral, cfg.phi_pi, phi_y, cfg.inflation_target)
    estimates = []
    for end in range(cfg.window - 1, len(data)):
        sample = frame.iloc[end + 1 - cfg.window : end + 1]
        if sample.dropna().shape[0] >= cfg.min_obs:
            try:
                estimates.append(
                    {"date": data.index[end], **estimate(sample, cfg.inflation_target, cfg.hac_lags)}
                )
            except ValueError:
                continue
    names = ["rho", "phi_pi", "phi_y", "r_star"]
    coeff = (
        pd.DataFrame(estimates, columns=["date", *names, *[n + "_se" for n in names], "n"])
        .set_index("date")
        .reindex(out.index)
        .astype(float)
    )
    out = out.join(coeff)
    implied = coeff.rho * data.policy_rate + (1 - coeff.rho) * target(
        pi, data.gap, coeff.r_star, coeff.phi_pi, coeff.phi_y, cfg.inflation_target
    )
    out["implied"] = implied.shift()
    out["actual"] = data.policy_rate
    out["rule_gap_bp"] = 100 * (out.actual - out.implied)
    out["elb"] = data.policy_rate <= cfg.floor(country) + cfg.elb_band_bp / 100 + 1e-12
    return out
