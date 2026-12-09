"""Published GSW parameters in years and continuously compounded yields in percent."""

from pathlib import Path

import pandas as pd


def read(path: Path) -> pd.DataFrame:
    with path.open(encoding="utf-8-sig") as stream:
        header = next(
            (
                i
                for i, line in enumerate(stream)
                if line.lstrip('"').lower().startswith("date") and "BETA0" in line
            ),
            None,
        )
    if header is None:
        raise ValueError("No GSW parameter header found")
    f = pd.read_csv(path, skiprows=header, na_values=["NA", "ND"], index_col=0, parse_dates=[0])
    return f.apply(pd.to_numeric, errors="raise").sort_index().rename_axis("date")


def long_spots(gsw: pd.DataFrame) -> pd.DataFrame:
    cols = [c for c in gsw if c.startswith("SVENY")]
    f = gsw[cols].copy()
    f.columns = pd.Index([float(c[5:]) for c in cols], name="maturity_years")
    return f.stack().dropna().rename("rate_pct").reset_index().assign(curve="nominal_spot")
