import shutil
from dataclasses import replace

import pandas as pd
import pytest

from meridian.data import boe
from meridian.data.build import build, load
from meridian.data.cache import fetch
from meridian.data.schemas import validate


def test_processed_tables_from_frozen_sources(config, fixtures, tmp_path):
    cfg = replace(config, root=tmp_path)
    files = {
        "uk_rates": "uk_rates.csv",
        "gilt": "curves.zip",
        "ois": "curves.zip",
        "current": "curves.zip",
        "votes": "votes.xlsx",
        "cpi": "D7G7.csv",
        "unemployment": "MGSX.csv",
        "gdp": "ABMI.csv",
        "gsw": "gsw.csv",
        "us_rates": "us_rates.zip",
        "us_treasuries": "us_treasuries.csv",
        "us_monthly": "us_monthly.csv",
        "us_quarterly": "us_quarterly.csv",
    }
    for key, fixture in files.items():
        source = cfg.sources[key]
        dest = cfg.root / "data/raw" / source.group / source.filename
        dest.parent.mkdir(parents=True, exist_ok=True)
        if key in ("gilt", "ois"):
            # The two historical archives each contain exactly one curve family.
            from zipfile import ZipFile

            with ZipFile(fixtures / fixture) as full, ZipFile(dest, "w") as single:
                for n in full.namelist():
                    if ("OIS" if key == "ois" else "Nominal") in n:
                        single.writestr(n, full.read(n))
        else:
            shutil.copyfile(fixtures / fixture, dest)
    build(cfg, fetch(cfg))
    names = [
        "curve_uk_daily",
        "ois_uk_daily",
        "curve_us_daily",
        "macro_us_monthly",
        "macro_uk_monthly",
        "mpc_meetings",
    ]
    for name in names:
        df = load(cfg, name)
        assert not validate(name, df).empty
        with pytest.raises(ValueError, match="duplicate"):
            validate(name, pd.concat([df, df.iloc[:1]]))
    for c in ["uk", "us"]:
        df = pd.DataFrame(
            {
                "date": [pd.Timestamp("2024-02-14")],
                "beta0": [2.0],
                "beta1": [1.0],
                "beta2": [-1.0],
                "beta3": [0.0],
                "lambda1": [2.0],
                "lambda2": [9.0],
                "rmse_bp": [0.1],
                "n_points": [10],
            }
        )
        assert validate("nss_params_" + c, df) is df
        with pytest.raises(ValueError, match="bounds"):
            validate("nss_params_" + c, df.assign(lambda2=-1.0))
    votes = load(cfg, "mpc_meetings")
    with pytest.raises(ValueError, match="totals"):
        validate("mpc_meetings", votes.assign(n_members=8))
    macro = load(cfg, "macro_uk_monthly")
    with pytest.raises(ValueError, match="bounds"):
        validate("macro_uk_monthly", macro.assign(date=macro.date - pd.Timedelta(days=1)))
    curve = load(cfg, "curve_us_daily")
    with pytest.raises(ValueError, match="bounds"):
        validate("curve_us_daily", curve.assign(rate_pct=350))
    with pytest.raises(ValueError, match="numeric"):
        validate("curve_us_daily", curve.assign(rate_pct="3"))
    with pytest.raises(ValueError, match="missing"):
        validate("curve_us_daily", curve.drop(columns="date"))
    with pytest.raises(ValueError, match="Unknown"):
        validate("unregistered", curve)
    empty = boe.curve_archive(
        fixtures / "curves.zip", pd.Timestamp("2003-01-01"), pd.Timestamp("2004-01-01")
    )
    assert validate("ois_uk_daily", empty).empty
