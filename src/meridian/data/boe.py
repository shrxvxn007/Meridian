"""BoE IADB fixings and archived or current daily yield-curve workbooks."""

import re
from datetime import date
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import pandas as pd
from openpyxl import load_workbook

KEY = ["date", "maturity_years", "curve"]


def rates(path: Path) -> pd.DataFrame:
    data = pd.read_csv(path, encoding="utf-8-sig", na_values=["n/a", ".."])
    columns = {str(c): str(c).strip() for c in data}
    for c in data:
        for code in ("IUDBEDR", "IUDSOIA"):
            if code in c.upper():
                columns[c] = code
    data = data.rename(columns=columns)
    dates = pd.to_datetime(data.iloc[:, 0], format="mixed", dayfirst=True, errors="coerce")
    result = data.set_index(dates)[["IUDBEDR", "IUDSOIA"]].apply(pd.to_numeric, errors="coerce")
    return result.loc[result.index.notna()].sort_index().rename_axis("date")


def parse_book(
    content: bytes, family: str, start: pd.Timestamp, end: pd.Timestamp
) -> list[pd.DataFrame]:
    book = load_workbook(BytesIO(content), read_only=True, data_only=True)
    frames = []
    try:
        for sheet in book:
            name = sheet.title.lower()
            part = "spot" if "spot" in name else "fwd" if "fwd" in name or "forward" in name else None
            if part is None:
                continue
            dates, values, headers = [], [], {}
            for row in sheet.values:
                if not row:
                    continue
                label = str(row[0]).lower().strip(": ")
                if label in ("years", "months"):
                    headers[label] = row[1:]
                    continue
                if not isinstance(row[0], date) or not start <= pd.Timestamp(row[0]) <= end:
                    continue
                dates.append(row[0])
                values.append(row[1:])
            if not dates:
                continue
            if not headers:
                raise ValueError(f"No maturity header in {sheet.title}")
            unit = "months" if "months" in headers else "years"
            cols = pd.to_numeric(pd.Series(headers[unit]), errors="coerce")
            cols = cols.round().div(12) if unit == "months" else cols
            wide = pd.DataFrame(values, index=pd.DatetimeIndex(dates, name="date"))
            wide = wide.reindex(columns=range(len(cols)))
            wide.columns = pd.Index(cols, name="maturity_years")
            wide = wide.loc[:, wide.columns.notna()].apply(pd.to_numeric, errors="coerce")
            long = wide.stack().dropna().rename("rate_pct").reset_index()
            frames.append(long.assign(curve=family + "_" + part))
    finally:
        book.close()
    return frames


def curve_archive(path: Path, start: pd.Timestamp, end: pd.Timestamp) -> pd.DataFrame:
    frames = []
    with ZipFile(path) as archive:
        for name in sorted(archive.namelist()):
            family = "ois" if "ois" in name.lower() else "nominal" if "nominal" in name.lower() else None
            if not family or not name.lower().endswith(".xlsx") or "/__MACOSX/" in "/" + name:
                continue
            years = re.search(r"(\d{4}) to (\d{4}|present)", name, re.IGNORECASE)
            if years and (int(years[1]) > end.year or years[2].isdigit() and int(years[2]) < start.year):
                continue
            frames.extend(parse_book(archive.read(name), family, start, end))
    if not frames:
        return pd.DataFrame(
            {
                "date": pd.Series(dtype="datetime64[ns]"),
                "maturity_years": pd.Series(dtype=float),
                "curve": pd.Series(dtype="string"),
                "rate_pct": pd.Series(dtype=float),
            }
        )
    return pd.concat(frames, ignore_index=True).drop_duplicates(KEY, keep="last")
