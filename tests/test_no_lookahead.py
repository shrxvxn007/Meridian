from dataclasses import replace

import numpy as np
import pandas as pd
import pytest
from statsmodels.tsa.filters.hp_filter import hpfilter

from meridian.curves.pca import rolling_pca
from meridian.data.analysis import backtests
from meridian.data.build import load, save
from meridian.macro.gaps import one_sided_hp, uk_macro
from meridian.macro.policy_path import paths
from meridian.macro.taylor import rolling


def test_endpoint_hp_matches_prefixes(config):
    rng = np.random.default_rng(208)
    d = pd.date_range("2000-01-31", periods=120, freq="ME")
    u = pd.Series(5 + rng.normal(size=len(d)).cumsum() / 8, index=d)
    emitted = one_sided_hp(u, config.macro.hp_monthly)
    for length in (4, 12, 47, 79, 120):
        _, reference = hpfilter(u.iloc[:length], lamb=config.macro.hp_monthly)
        assert emitted.iloc[length - 1] == pytest.approx(reference.iloc[-1], abs=1e-8)
    assert not np.isclose(hpfilter(u, lamb=config.macro.hp_monthly)[1].iloc[40], emitted.iloc[40])
    after = u.copy()
    after.iloc[70:] += 50
    pd.testing.assert_series_equal(
        one_sided_hp(after, config.macro.hp_monthly).iloc[:70], emitted.iloc[:70]
    )
    gdp = pd.Series(200 * np.exp(np.arange(40) * 0.007 + rng.normal(0, 0.03, 40)), index=d[2::3])
    for method in ["okun", "hp_gdp"]:
        cfg = replace(config.macro, uk_gap=method)
        obs = uk_macro(u, u, u, gdp, cfg)
        later = gdp.copy()
        later.loc[later.index > d[60]] *= 2
        diff = uk_macro(after, after, after, later, cfg)
        pd.testing.assert_frame_equal(obs.loc[: d[60]], diff.loc[: d[60]])
        if method == "okun":
            pd.testing.assert_series_equal(
                obs.gap, -cfg.okun * (obs.unemployment - obs.u_star), check_names=False
            )
            assert obs.unemployment.iloc[6] == u.iloc[6 - cfg.uk_labour_lag]


@pytest.mark.parametrize("country", ["uk", "us"])
def test_policy_gap_uses_only_origin_and_earlier(simulated_macro, config, country):
    data = simulated_macro.iloc[:100].copy()
    data["core_inflation"] = data.inflation * 0.95
    cfg = replace(config.macro, window=30, min_obs=22, horizon=12)
    m = pd.DataFrame(
        np.random.default_rng(3).normal(3, 0.2, (len(data), 12)), index=data.index, columns=range(1, 13)
    )
    cutoff = data.index[65]

    def run(frame, prices):
        estimates = rolling(frame, cfg, country)
        panel = paths(frame, estimates, prices, prices, cfg, country)
        return panel.loc[panel.date <= cutoff, ["date", "months", "market", "rule", "rule_rw", "gap_bp"]]

    formed = run(data, m)
    data.loc[data.index > cutoff] += 20
    m.loc[m.index > cutoff] -= 8
    assert formed.gap_bp.notna().all() and formed.date.max() == cutoff
    pd.testing.assert_frame_equal(formed, run(data, m))


def test_every_strategy_ignores_future_observations(config, tmp_path):
    dates = pd.bdate_range("2014-07-01", periods=330, name="date")
    terms = np.array([0.5, 1, 2, 3, 5, 7, 10, 15, 20, 30])
    rng = np.random.default_rng(2586)
    levels = np.cumsum(rng.normal(0, 0.025, (len(dates), len(terms))), axis=0)
    prices = pd.DataFrame(3 + 0.025 * terms + levels, index=dates, columns=terms)
    funding = pd.Series(2.8 + 0.1 * np.sin(np.arange(len(dates)) / 8), index=dates, name="funding")
    months = pd.date_range("2014-06-30", dates[-1], freq="ME", name="date")
    gaps = pd.Series(55 * np.where(np.arange(len(months)) % 2, 1.0, -1.0), index=months, name="gap_bp")
    cfg = replace(
        config,
        root=tmp_path,
        start=dates[0],
        end=dates[-1],
        train_end=pd.Timestamp("2014-12-31"),
        rv=replace(config.rv, z_window=15, entry_z=1.0, exit_z=0.3, max_hold=5, random_draws=4),
    )
    cutoff = dates[230]

    def run(wide, fund, gap):
        long = (
            wide.rename_axis(columns="maturity_years")
            .stack()
            .rename("rate_pct")
            .reset_index()
            .assign(curve="nominal_spot")
        )
        loads, _ = rolling_pca(wide[[1.0, 2.0, 3.0, 5.0, 7.0, 10.0, 20.0, 30.0]], 30)
        for c in ["uk", "us"]:
            save(cfg, "curve_" + c + "_daily", long)
            save(cfg, "funding_" + c, fund.reset_index())
            save(cfg, "pca_load_" + c, loads.reset_index())
            save(cfg, "path_" + c, gap.reset_index().assign(months=12))
        backtests(cfg)
        ledger = load(cfg, "equity")
        z = load(cfg, "fly_level_uk")
        return ledger.loc[ledger.date <= cutoff].reset_index(drop=True), z.loc[
            z.date <= cutoff
        ].reset_index(drop=True)

    original, z = run(prices, funding, gaps)
    groups = original.groupby(["country", "strategy"])
    assert groups.ngroups == 10 and groups.side.apply(lambda s: s.ne(0).any()).all()
    future = prices.index > cutoff
    prices.loc[future] += rng.normal(4, 1, (sum(future), len(terms)))
    funding.loc[future] -= 7
    gaps.loc[gaps.index > cutoff] *= -4
    perturbed, new_z = run(prices, funding, gaps)
    pd.testing.assert_frame_equal(original, perturbed)
    pd.testing.assert_frame_equal(z, new_z)
