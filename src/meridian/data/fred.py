"""Read FRED graph downloads. Mixed-frequency exports contain one CSV per frequency."""

from pathlib import Path
from typing import BinaryIO
from zipfile import ZipFile, is_zipfile

import pandas as pd

from meridian.config import Macro
from meridian.macro.gaps import available


def series(path: Path) -> pd.DataFrame:
    def parse(stream: Path | BinaryIO) -> pd.DataFrame:
        f = pd.read_csv(stream, na_values=["."], index_col=0, parse_dates=[0])
        if not isinstance(f.index, pd.DatetimeIndex) or f.index.has_duplicates:
            raise ValueError(f"Invalid FRED dates in {path}")
        return f.apply(pd.to_numeric, errors="raise").sort_index().rename_axis("date")

    if not is_zipfile(path):
        return parse(path)
    with ZipFile(path) as z:
        return pd.concat(
            [parse(z.open(n)) for n in z.namelist() if n.lower().endswith(".csv")], axis=1, sort=True
        ).sort_index()


def us_macro(rates: pd.DataFrame, m: pd.DataFrame, q: pd.DataFrame, cfg: Macro) -> pd.DataFrame:
    policy = (
        ((rates.DFEDTARU + rates.DFEDTARL) / 2)
        .combine_first(rates.DFEDTAR)
        .resample("ME")
        .last()
        .dropna()
    )
    d = policy.index
    q = q.copy()
    q.index = q.index.to_period("Q").to_timestamp("Q")
    monthly_lag = cfg.us_monthly_lag
    star = available(q.NROU, d, cfg.quarterly_lag)
    u = available(m.UNRATE, d, monthly_lag)
    return pd.DataFrame(
        {
            "policy_rate": policy,
            "unemployment": u,
            "u_star": star,
            "unemployment_gap": u - star,
            "inflation": available(100 * m.CPIAUCSL.pct_change(12, fill_method=None), d, monthly_lag),
            "core_inflation": available(
                100 * m.PCEPILFE.pct_change(12, fill_method=None), d, monthly_lag
            ),
            "gap": available(100 * (q.GDPC1 - q.GDPPOT) / q.GDPPOT, d, cfg.quarterly_lag),
        }
    ).rename_axis("date")


def shadow(path: Path) -> pd.Series:
    f = pd.read_excel(path, sheet_name="Data", usecols=[0, 2]).dropna()
    f.columns = ["date", "shadow"]
    f["date"] = pd.to_datetime(f.date).dt.to_period("M").dt.to_timestamp("M")
    return f.set_index("date").shadow.astype(float)
