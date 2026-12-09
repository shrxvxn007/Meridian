"""Reject invalid units, duplicate economic keys and mismatched vote totals."""

import numpy as np
import pandas as pd


def validate(name: str, df: pd.DataFrame) -> pd.DataFrame:
    if df.empty and name != "ois_uk_daily":
        raise ValueError(f"{name}: empty input")
    if name.startswith(("curve_", "ois_")):
        keys = ["date", "maturity_years", "curve"]
        required = [*keys, "rate_pct"]
    elif name.startswith("macro_"):
        keys = ["date"]
        required = [*keys, "policy_rate", "inflation", "unemployment", "u_star", "gap"]
        if name == "macro_us_monthly":
            required += ["core_inflation"]
    elif name.startswith("nss_params_"):
        keys = ["date"]
        required = [*keys, *[f"beta{i}" for i in range(4)], "lambda1", "lambda2", "rmse_bp", "n_points"]
    elif name == "mpc_meetings":
        keys = ["meeting_date"]
        required = [
            *keys,
            "decision_bp",
            "bank_rate_after",
            "votes_for_hold",
            "votes_for_cut",
            "votes_for_hike",
            "n_members",
            "split",
            "dissent_dovish",
            "dissent_hawkish",
        ]
    else:
        raise ValueError(f"Unknown schema {name}")
    if set(required) - set(df):
        raise ValueError(f"{name}: missing {set(required) - set(df)}")
    if (
        df[keys].isna().any().any()
        or df.duplicated(keys).any()
        or not pd.api.types.is_datetime64_any_dtype(df[keys[0]])
    ):
        raise ValueError(f"{name}: missing, duplicate or invalid date/key")
    numeric = df[[k for k in required if k not in keys or k == "maturity_years"]]
    if (
        not all(pd.api.types.is_numeric_dtype(t) for t in numeric.dtypes)
        or np.isinf(numeric.to_numpy(dtype=float)).any()
    ):
        raise ValueError(f"{name}: expected finite numeric observations or missing values")
    if name.startswith(("curve_", "ois_")):
        types = {"ois_spot", "ois_fwd"} if name == "ois_uk_daily" else {"nominal_spot", "nominal_fwd"}
        ok = (
            df.curve.isin(types)
            & df.rate_pct.between(-2, 20)
            & df.maturity_years.between(0, 40, inclusive="right")
        ).all()
    elif name.startswith("macro_"):
        ok = (
            df.date.dt.is_month_end.all()
            and df.policy_rate.between(-2, 30).all()
            and df.unemployment.dropna().between(0, 100).all()
        )
    elif name == "mpc_meetings":
        totals = df.votes_for_cut + df.votes_for_hold + df.votes_for_hike
        counts = df[
            ["votes_for_cut", "votes_for_hold", "votes_for_hike", "dissent_dovish", "dissent_hawkish"]
        ]
        members = df.filter(regex=r"^vote_")
        ok = (
            totals.eq(df.n_members)
            & df.n_members.between(1, 9)
            & df.split.eq(df.dissent_hawkish - df.dissent_dovish)
            & counts.ge(0).all(axis=1)
            & counts.mod(1).eq(0).all(axis=1)
            & df.bank_rate_after.between(-2, 30)
            & df.decision_bp.notna()
            & members.count(axis=1).eq(df.n_members)
            & members.gt(df.bank_rate_after.round(6), axis=0).sum(axis=1).eq(df.dissent_hawkish)
            & members.lt(df.bank_rate_after.round(6), axis=0).sum(axis=1).eq(df.dissent_dovish)
        ).all()
    else:
        ok = (
            numeric.notna().all().all()
            and (
                df.lambda1.gt(0) & df.lambda2.gt(df.lambda1) & df.rmse_bp.ge(0) & df.n_points.ge(6)
            ).all()
        )
    if not ok:
        raise ValueError(f"{name}: units, bounds or totals failed validation")
    return df
