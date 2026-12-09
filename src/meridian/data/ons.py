"""Read UK monthly/quarterly rows, skipping ONS metadata and annual aggregates."""

import csv
import re
from pathlib import Path

import pandas as pd


def series(path: Path, code: str, quarterly: bool = False) -> pd.Series:
    pattern = r"\d{4} Q[1-4]" if quarterly else r"\d{4} [A-Za-z]{3}"
    observations = {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.reader(stream):
            if len(row) < 2:
                continue
            period, value = (s.strip() for s in row[:2])
            if period == "CDID" and value.upper() != code:
                raise ValueError(f"Expected {code}, got {value}")
            if not re.fullmatch(pattern, period) or value in ("", ":", ".."):
                continue
            date = (
                pd.Period(period.replace(" ", ""), freq="Q").end_time.normalize()
                if quarterly
                else pd.to_datetime(period, format="%Y %b") + pd.offsets.MonthEnd(0)
            )
            observations[date] = float(value)
    if not observations:
        raise ValueError(f"No {code} observations in {path}")
    return pd.Series(observations, name=code).sort_index().rename_axis("date")
