"""Stage public inputs and analysis results as atomic Parquet tables."""

import os
import tempfile
from pathlib import Path

import pandas as pd
import yaml

from meridian.config import Config
from meridian.data import boe, fed_gsw, fred, ons
from meridian.data.cache import fetch, read_manifest
from meridian.data.schemas import validate
from meridian.events.mpc_votes import parse
from meridian.macro.gaps import uk_macro


def save(cfg: Config, name: str, frame: pd.DataFrame) -> None:
    folder = cfg.root / "data/processed"
    folder.mkdir(parents=True, exist_ok=True)
    dest = folder / (name + ".parquet")
    with tempfile.NamedTemporaryFile(dir=folder, delete=False) as f:
        tmp = Path(f.name)
    try:
        frame.to_parquet(tmp, index=False)
        os.replace(tmp, dest)
    finally:
        tmp.unlink(missing_ok=True)


def load(cfg: Config, name: str) -> pd.DataFrame:
    path = cfg.root / "data/processed" / (name + ".parquet")
    if not path.exists():
        raise ValueError(f"Missing {name}; run its prerequisite stage or meridian all")
    return pd.read_parquet(path)


def build(cfg: Config, paths: dict[str, Path] | None = None) -> None:
    paths = paths if paths is not None else fetch(cfg)
    manifest = read_manifest(cfg.root / "data/raw")
    coverage = []

    def record(key: str, frame: pd.DataFrame | pd.Series, name: str | None = None) -> None:
        if isinstance(frame, pd.DataFrame) and "date" in frame:
            dates = frame.date
        else:
            dates = (
                frame.dropna(how="all").index
                if isinstance(frame, pd.DataFrame)
                else frame.dropna().index
            )
        coverage.append(
            {
                "source": name or key,
                "first": min(dates) if len(dates) else pd.NaT,
                "last": max(dates) if len(dates) else pd.NaT,
                "rows": len(dates),
                "retrieved": manifest[key]["retrieved"][:10],
            }
        )

    def output(name: str, frame: pd.DataFrame) -> None:
        save(cfg, name, validate(name, frame))

    uk = boe.rates(paths["uk_rates"])
    for col in uk:
        record("uk_rates", uk[col], col)
    cpi = ons.series(paths["cpi"], "D7G7")
    u = ons.series(paths["unemployment"], "MGSX")
    gdp = ons.series(paths["gdp"], "ABMI", True)
    for key, ser in [("cpi", cpi), ("unemployment", u), ("gdp", gdp)]:
        record(key, ser, ser.name)
    ukm = uk_macro(uk.IUDBEDR, cpi, u, gdp, cfg.macro).loc[: cfg.end]
    output("macro_uk_monthly", ukm.reset_index())
    save(
        cfg, "funding_uk", uk[["IUDSOIA"]].dropna().rename(columns={"IUDSOIA": "funding"}).reset_index()
    )
    current = boe.curve_archive(paths["current"], cfg.start, cfg.end)
    for key, table, family in [("gilt", "curve_uk_daily", "nominal"), ("ois", "ois_uk_daily", "ois")]:
        hist = boe.curve_archive(paths[key], cfg.start, cfg.end)
        record(key, hist)
        tail = current[current.curve.str.startswith(family)]
        record("current", tail, "Current " + family)
        blocks = [(manifest[key]["retrieved"], hist), (manifest["current"]["retrieved"], tail)]
        # Retrieval day resolves revisions, with current-month priority on the same day.
        combined = pd.concat([x[1] for x in sorted(blocks, key=lambda v: v[0][:10])], ignore_index=True)
        combined = combined.drop_duplicates(boe.KEY, keep="last").sort_values(boe.KEY)
        output(table, combined)
    fs = {k: fred.series(paths[k]) for k in ("us_rates", "us_treasuries", "us_monthly", "us_quarterly")}
    for key, wide in fs.items():
        for col in wide:
            record(key, wide[col], col)
    usm = fred.us_macro(fs["us_rates"], fs["us_monthly"], fs["us_quarterly"], cfg.macro).loc[: cfg.end]
    if "shadow" in paths:
        sh = fred.shadow(paths["shadow"])
        usm["shadow"] = sh
        record("shadow", sh)
    output("macro_us_monthly", usm.reset_index())
    save(
        cfg,
        "funding_us",
        fs["us_rates"][["SOFR"]].dropna().rename(columns={"SOFR": "funding"}).reset_index(),
    )
    save(cfg, "treasury_par_us", fs["us_treasuries"].loc[cfg.start : cfg.end].reset_index())
    gs = fed_gsw.read(paths["gsw"]).loc[cfg.start : cfg.end]
    record("gsw", gs)
    output("curve_us_daily", fed_gsw.long_spots(gs))
    save(cfg, "gsw", gs.reset_index())
    membership = yaml.safe_load((cfg.config_dir / "mpc_members.yaml").read_text())["members"]
    votes = parse(paths["votes"], membership)
    votes = votes.loc[votes.meeting_date <= cfg.end].copy()
    votes["iadb_bank_rate"] = votes.meeting_date.map(uk.IUDBEDR)
    votes["rate_discrepancy_bp"] = 100 * (votes.bank_rate_after - votes.iadb_bank_rate)
    record("votes", votes.rename(columns={"meeting_date": "date"}))
    output("mpc_meetings", votes)
    save(cfg, "coverage", pd.DataFrame(coverage))


def spots(cfg: Config, country: str) -> pd.DataFrame:
    f = load(cfg, "curve_" + country + "_daily")
    return (
        f[f.curve == "nominal_spot"]
        .pivot(index="date", columns="maturity_years", values="rate_pct")
        .sort_index()
    )
