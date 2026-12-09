from dataclasses import replace

import numpy as np
import pandas as pd
import pytest
import requests

from meridian.curves.nss import gsw_parameters, published_yields
from meridian.data import boe, cache, fed_gsw, fred, ons
from meridian.macro.taylor import design, estimate, recover, rolling


def test_source_parsers(fixtures):
    c = boe.curve_archive(
        fixtures / "curves.zip", pd.Timestamp("2026-11-02"), pd.Timestamp("2026-11-04")
    )
    assert (
        set(c.curve) == {"nominal_fwd", "nominal_spot", "ois_spot", "ois_fwd"}
        and not c.duplicated(boe.KEY).any()
    )
    day = c[(c.date == pd.Timestamp("2026-11-02")) & (c.curve == "ois_spot")].set_index("maturity_years")
    assert day.at[1 / 12, "rate_pct"] == pytest.approx(3.946754221271693)
    assert day.at[0.5, "rate_pct"] == pytest.approx(4.16522517586163)
    assert boe.rates(fixtures / "uk_rates.csv").loc["2026-11-18", "IUDSOIA"] == 3.984
    assert np.isnan(boe.rates(fixtures / "uk_rates.csv").loc["2026-11-19", "IUDSOIA"])
    assert ons.series(fixtures / "D7G7.csv", "D7G7").loc["2026-10-31"] == 3.6
    assert ons.series(fixtures / "MGSX.csv", "MGSX").loc["2026-08-31"] == 4.6
    assert ons.series(fixtures / "ABMI.csv", "ABMI", True).loc["2026-06-30"] == 744453
    with pytest.raises(ValueError, match="Expected"):
        ons.series(fixtures / "MGSX.csv", "ABMI")
    us = fred.series(fixtures / "us_rates.zip")
    assert us.loc["2026-11-18", "SOFR"] == 3.90 and us.loc["2026-11-19", "DFEDTARU"] == 4
    assert fred.series(fixtures / "us_treasuries.csv").columns.size == 10
    assert fred.shadow(fixtures / "shadow.xlsx").loc["2015-01-31"] == pytest.approx(-2.268755008152266)
    gsw = fed_gsw.read(fixtures / "gsw.csv").dropna(subset=["BETA0"])
    z = published_yields(gsw_parameters(gsw), np.arange(1.0, 31.0))
    np.testing.assert_allclose(z, gsw[[f"SVENY{i:02}" for i in range(1, 31)]], atol=0.00006)


def test_macro_publication_lags(fixtures, config):
    rates = fred.series(fixtures / "us_rates.zip")
    m = fred.series(fixtures / "us_monthly.csv")
    q = fred.series(fixtures / "us_quarterly.csv")
    f = fred.us_macro(rates, m, q, config.macro)
    # June US policy uses the May CPI publication convention and the March-ending quarter.
    assert f.loc["2024-06-30", "u_star"] == q.loc["2024-01-01", "NROU"]
    assert f.loc["2024-06-30", "unemployment"] == m.loc["2024-05-01", "UNRATE"]
    a = q.loc["2024-01-01"]
    assert f.loc["2024-06-30", "gap"] == pytest.approx(100 * (a.GDPC1 / a.GDPPOT - 1))
    assert f.loc["2007-12-31", "policy_rate"] == rates.loc["2007-12-31", "DFEDTAR"]
    assert (
        f.loc["2026-10-31", "policy_rate"]
        == (rates.loc["2026-10-30", "DFEDTARU"] + rates.loc["2026-10-30", "DFEDTARL"]) / 2
    )


def test_floor_exclusion_shadow_and_unclipped_targets(simulated_macro, config):
    m = simulated_macro.iloc[:70].copy()
    m["core_inflation"] = m.inflation
    m["shadow"] = -1.5
    m.iloc[10:18, m.columns.get_loc("policy_rate")] = 0.1
    cfg = replace(config.macro, window=30, min_obs=20)
    exclusion = design(m, cfg, "us")
    sh = design(m, replace(cfg, elb_handling="shadow"), "us")
    assert exclusion.y.iloc[10:18].isna().all() and exclusion.lag.iloc[18] == 0.1
    assert sh.y.iloc[10:18].eq(-1.5).all() and sh.lag.iloc[18] == -1.5
    assert design(m, replace(cfg, elb_handling="shadow"), "uk").y.iloc[11:15].isna().all()
    m.iloc[48, m.columns.get_loc("inflation")] = -20.0
    assert rolling(m, cfg, "uk").taylor.iloc[48] < 0
    with pytest.raises(ValueError, match="unidentified"):
        recover(np.array([1.0, 1.0, 0.2, 0.1]), 2.0)
    with pytest.raises(ValueError, match="independent"):
        estimate(exclusion.iloc[:3], 2.0, 6)


def test_cache_revisions_integrity_and_failure(tmp_path, config, monkeypatch):
    src = config.sources["cpi"]
    manual = tmp_path / src.group / src.filename
    manual.parent.mkdir()
    manual.write_text("date,value\n2020-01-01,2\n")
    first = cache.get(tmp_path, "cpi", src)
    original = first.read_bytes()
    assert first == cache.get(tmp_path, "cpi", src)
    manual.write_text("date,value\n2020-01-01,3\n")
    newer = cache.get(tmp_path, "cpi", src)
    assert first != newer and first.read_bytes() == original
    manifest = cache.read_manifest(tmp_path)
    assert manifest["cpi"]["sha256"] == cache.digest(newer)

    def unavailable(*args, **kwargs):
        raise requests.ConnectionError("offline fixture")

    monkeypatch.setattr(requests, "get", unavailable)
    with pytest.raises(OSError) as err:
        cache.get(tmp_path, "cpi", src, refresh=True)
    assert src.url in str(err.value) and str(manual) in str(err.value)
    assert cache.read_manifest(tmp_path) == manifest
    manual.unlink()
    newer.write_text("damaged")
    with pytest.raises(ValueError, match="Checksum mismatch"):
        cache.get(tmp_path, "cpi", src)
    manual.write_text("<!doctype html><title>error</title>")
    with pytest.raises(ValueError, match="Invalid payload"):
        cache.get(tmp_path, "cpi", src)


def test_http_transport_with_frozen_bytes(config, tmp_path, fixtures, monkeypatch):
    # Exercise streaming and short-circuiting a repeat without opening a socket.
    payload = (fixtures / "us_rates.zip").read_bytes()

    class Response:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        def raise_for_status(self):
            pass

        def iter_content(self, size):
            yield payload[:23]
            yield payload[23:]

    seen = []

    def transport(url, **kwargs):
        seen.append(url)
        return Response()

    monkeypatch.setattr(requests, "get", transport)
    src = config.sources["us_rates"]
    p = cache.get(tmp_path, "us_rates", src)
    assert p.read_bytes() == payload and cache.read_manifest(tmp_path)["us_rates"]["method"] == "http"
    assert cache.get(tmp_path, "us_rates", src) == p and seen == [src.url]
    alt = tmp_path / "manual"
    file = alt / src.group / "us_rates.csv"
    file.parent.mkdir(parents=True)
    file.write_text("observation_date,DFF,SOFR\n2020-01-03,1.55,1.55\n")
    assert cache.get(alt, "us_rates", src).suffix == ".csv"
