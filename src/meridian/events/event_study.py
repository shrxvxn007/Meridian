"""Daily event windows and expanding, paired next-decision forecasts."""

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy.optimize import minimize
from scipy.special import ndtr, ndtri

from meridian.config import Events


def event_panel(
    votes: pd.DataFrame, curve: pd.DataFrame, funding: pd.Series, cfg: Events
) -> pd.DataFrame:
    """Match meeting-day bp moves and compute the signed market proxy at the next forecast close."""
    spot = (
        curve[curve.curve == "ois_spot"]
        .pivot(index="date", columns="maturity_years", values="rate_pct")
        .sort_index()
    )
    hs = [1, *cfg.horizons]
    spot = spot.reindex(columns=[h / 12 for h in hs])
    spot.columns = hs
    prev = spot.shift()
    changes = 100 * (spot - prev)
    span = spot.index.to_series().diff().dt.days
    changes = changes.where(span.le(cfg.max_close_age_days), axis=0)
    changes = changes.rename(columns={1: "surprise", **{h: f"move_{h}" for h in hs[1:]}})
    events = votes.set_index("meeting_date").sort_index().join(changes)
    events["next_date"] = events.index.to_series().shift(-1)
    events["next_class"] = np.sign(events.decision_bp.shift(-1)) + 1
    events["emergency"] = events.index.isin(pd.to_datetime(cfg.emergencies))
    events["next_emergency"] = events.next_date.isin(pd.to_datetime(cfg.emergencies))
    events["simultaneous"] = events.index >= pd.Timestamp(cfg.simultaneous_from)
    market = []
    asof = []
    overnight = funding.dropna().sort_index()
    for meeting_day, next_day in events.next_date.items():
        before = spot.index.searchsorted(next_day, side="left") - 1 if pd.notna(next_day) else -1
        asof.append(spot.index[before] if before >= 0 else pd.NaT)
        if before < 0:
            market.append(np.nan)
            continue
        quote = spot.index[before]
        # SONIA for quote day is published the next business morning.
        fix = overnight.loc[overnight.index < quote].tail(1)
        maturity = quote + pd.DateOffset(months=1)
        if (
            quote < meeting_day
            or next_day - quote > pd.Timedelta(days=cfg.max_close_age_days)
            or fix.empty
            or (quote - fix.index[0]).days > cfg.max_close_age_days
        ):
            market.append(np.nan)
            continue
        # Convert the OIS zero from continuous to simple annualised percent.
        yearfrac = (maturity - quote).days / 365.0
        spot_simple = 100 * np.expm1(spot.iloc[before][1] / 100 * yearfrac) / yearfrac
        post = (maturity - next_day).days / (maturity - quote).days
        expectation = 100 * (spot_simple - fix.iloc[0]) / post if post > 0 else np.nan
        market.append(np.clip(expectation / cfg.decision_step_bp, -1.0, 1.0))
    events["market_asof"] = pd.to_datetime(asof)
    events["market"] = market
    events["proxy_cut"] = (-events.market).clip(lower=0.0)
    events["proxy_hike"] = events.market.clip(lower=0.0)
    events["proxy_hold"] = 1 - events.market.abs()
    return events.reset_index()


def reaction(data: pd.DataFrame, horizon: int, features: list[str]) -> list[dict]:
    """Estimate HC1 errors for a meeting-day OIS move in bp at the given month tenor."""
    columns = ["surprise", *features]
    y = f"move_{horizon}"
    d = data[[y, *columns]].dropna()
    out = {"months": horizon, "n": len(d)}
    if (
        len(d) <= len(columns) + 1
        or np.linalg.matrix_rank(np.c_[np.ones(len(d)), d[columns]]) < len(columns) + 1
    ):
        return [
            out | {"term": c, "coefficient": np.nan, "se": np.nan, "p": np.nan}
            for c in ["const", *columns]
        ]
    fit = sm.OLS(d[y], sm.add_constant(d[columns], has_constant="add")).fit(cov_type="HC1")
    return [
        out | {"term": c, "coefficient": fit.params[c], "se": fit.bse[c], "p": fit.pvalues[c]}
        for c in fit.params.index
    ]


def ordered_probs(theta: np.ndarray, x: np.ndarray) -> np.ndarray:
    """Ordered probit with two ordered thresholds and no intercept in the linear predictor."""
    low = theta[0] - x @ theta[2:]
    high = low + np.exp(theta[1])
    # Use the upper-tail difference when both bounds are positive.
    mid = np.where(low > 0, ndtr(-low) - ndtr(-high), ndtr(high) - ndtr(low))
    p = np.column_stack((ndtr(low), mid, ndtr(-high)))
    return p


def probit_predict(x: np.ndarray, y: np.ndarray, next_x: np.ndarray, ridge: float) -> np.ndarray:
    counts = np.bincount(y, minlength=3)
    cuts = ndtri(np.cumsum(counts)[:2] / len(y))
    initial = np.r_[cuts[0], np.log(cuts[1] - cuts[0]), np.zeros(x.shape[1])]

    def loss(theta: np.ndarray) -> tuple[float, np.ndarray]:
        eta = x @ theta[2:]
        lo = theta[0] - eta
        width = np.exp(theta[1])
        high = lo + width
        p = ordered_probs(theta, x)[np.arange(len(y)), y].clip(1e-14)
        dl = np.exp(-(lo**2) / 2) / np.sqrt(2 * np.pi) * np.choose(y, [1.0, -1.0, 0.0])
        dh = np.exp(-(high**2) / 2) / np.sqrt(2 * np.pi) * np.choose(y, [0.0, 1.0, -1.0])
        dq = (dl + dh) / p
        return float(-np.log(p).sum() + 0.5 * ridge * (theta[2:] @ theta[2:])), np.r_[
            -dq.sum(), -width * (dh / p).sum(), x.T @ dq + ridge * theta[2:]
        ]

    fit = minimize(
        loss,
        initial,
        jac=True,
        method="L-BFGS-B",
        bounds=[(None, None), (-8, 5)] + [(None, None)] * x.shape[1],
    )
    if not fit.success:
        raise ValueError("Ordered probit did not converge")
    return ordered_probs(fit.x, next_x[None, :])[0]


def predictions(events: pd.DataFrame, cfg: Events) -> pd.DataFrame:
    """Score the two probability forecasts on identical meetings using public training labels."""
    d = events.dropna(subset=["market", "split", "next_class", "next_date"]).sort_values("meeting_date")
    result = []
    x = d[["market", "split"]].to_numpy(dtype=float)
    y = d.next_class.to_numpy(dtype=int)
    for i in range(cfg.min_train, len(d)):
        # A training label is public by the forecast origin (the close BEFORE the next decision).
        known = d.next_date.iloc[:i].le(d.market_asof.iloc[i]).to_numpy()
        idx = np.flatnonzero(known)
        if len(idx) < cfg.min_train or len(np.unique(y[idx])) < 3:
            continue
        try:
            pair = [probit_predict(x[idx, :k], y[idx], x[i, :k], cfg.probit_ridge) for k in (1, 2)]
        except ValueError:
            pair = [np.full(3, np.nan), np.full(3, np.nan)]
        for name, p in zip(["OIS alone", "OIS + split"], pair, strict=True):
            result.append(
                {
                    "meeting_date": d.meeting_date.iloc[i],
                    "next_date": d.next_date.iloc[i],
                    "market_asof": d.market_asof.iloc[i],
                    "training_meetings": len(idx),
                    "status": "scored" if np.isfinite(p).all() else "paired fit failed",
                    "model": name,
                    "outcome": y[i],
                    "p_cut": p[0],
                    "p_hold": p[1],
                    "p_hike": p[2],
                    "log_loss": -np.log(max(p[y[i]], 1e-14)),
                    "brier": np.sum((p - np.eye(3)[y[i]]) ** 2),
                }
            )
    return pd.DataFrame(
        result,
        columns=[
            "meeting_date",
            "next_date",
            "market_asof",
            "training_meetings",
            "status",
            "model",
            "outcome",
            "p_cut",
            "p_hold",
            "p_hike",
            "log_loss",
            "brier",
        ],
    )


def study(
    events: pd.DataFrame, cfg: Events, floor: float
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    eligible = events[events.simultaneous]
    subsets = {
        "Joint-release period": eligible,
        "Scheduled": eligible[~eligible.emergency],
        "Pre-2008 decision day (historical check)": events[
            events.meeting_date < pd.Timestamp(cfg.crisis_split)
        ],
        "Post-2008 decision day (includes delayed votes)": events[
            events.meeting_date >= pd.Timestamp(cfg.crisis_split)
        ],
        "Outside floor band": eligible[eligible.bank_rate_after > floor + 1e-12],
    }
    coefficients, scores, forecast_rows = [], [], []
    for name, sample in subsets.items():
        for h in cfg.horizons:
            for features in [
                ["split"],
                ["dissent_hawkish", "dissent_dovish"],
                ["internal_split", "external_split"],
            ]:
                coefficients.extend(
                    dict(sample=name, specification=" + ".join(features), **r)
                    for r in reaction(sample, h, features)
                )
        # Before Aug 2015 we do not assume a vote was public on announcement day.
        predsample = sample[sample.simultaneous]
        if name == "Scheduled":
            predsample = predsample[~predsample.next_emergency]
        p = predictions(predsample, cfg)
        forecast_rows.append(p.assign(sample=name))
        for model in ["OIS alone", "OIS + split"]:
            m = p[p.model == model]
            scores.append(
                {
                    "sample": name,
                    "model": model,
                    "n": int(m.log_loss.notna().sum()),
                    "fit_failures": int(m.log_loss.isna().sum()),
                    "log_loss": m.log_loss.mean(),
                    "brier": m.brier.mean(),
                }
            )
    return pd.DataFrame(coefficients), pd.DataFrame(scores), pd.concat(forecast_rows, ignore_index=True)
