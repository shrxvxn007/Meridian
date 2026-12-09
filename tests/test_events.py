from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml

from meridian.events import event_study as es
from meridian.events.mpc_votes import parse


def test_dissent_counting(config):
    members = yaml.safe_load((config.config_dir / "mpc_members.yaml").read_text())["members"]
    path = Path(__file__).parent / "fixtures/votes.xlsx"
    d = parse(path, members).set_index("meeting_date")
    cut = d.loc["2025-12-18"]
    assert (cut.decision_bp, cut.votes_for_cut, cut.votes_for_hold, cut.split) == (-25, 5, 4, 4)
    assert cut.internal_split == cut.external_split == 2
    unanimous = d.loc["2026-03-19"]
    assert unanimous.n_members == unanimous.votes_for_hold == 9 and unanimous.split == 0
    hike = d.loc["2026-11-05"]
    assert hike.votes_for_hike == 9 and hike.dissent_hawkish == 1
    three_way = d.loc["2025-05-08"]
    assert three_way.dissent_dovish == three_way.dissent_hawkish == 2
    assert (d.internal_split + d.external_split).equals(d.split)
    assert parse(path).internal_split.isna().all()


def test_planted_effect():
    rng = np.random.default_rng(39)
    n = 320
    split = rng.integers(-4, 5, n)
    surprise = rng.normal(0, 4, n)
    data = pd.DataFrame(
        {
            "split": split,
            "surprise": surprise,
            "move_12": 0.8 * surprise + 1.7 * split + rng.normal(0, 0.45, n),
        }
    )
    fit = pd.DataFrame(es.reaction(data, 12, ["split"])).set_index("term")
    assert abs(fit.loc["split", "coefficient"] - 1.7) < 2.5 * fit.loc["split", "se"]
    assert fit.loc["split", "n"] == n and fit.loc["split", "p"] < 0.001
    insufficient = es.reaction(data.assign(split=0), 12, ["split"])
    assert all(np.isnan(row["coefficient"]) for row in insufficient)


def test_event_window_and_probability_date(config):
    dates = pd.bdate_range("2024-04-01", periods=22)
    terms = np.array([1, 6, 12, 24]) / 12
    rates = pd.DataFrame(
        4.0 + np.arange(len(dates))[:, None] * 0.01 + np.zeros((len(dates), 4)),
        index=dates,
        columns=terms,
    )
    spot = (
        rates.rename_axis(index="date", columns="maturity_years")
        .stack()
        .rename("rate_pct")
        .reset_index()
        .assign(curve="ois_spot")
    )
    votes = pd.DataFrame(
        {"meeting_date": dates[[0, 5, 12, 18]], "decision_bp": [0, -25, 0, 25], "split": [0, -2, 0, 1]}
    )
    fund = pd.Series(4.0, index=dates)
    p = es.event_panel(votes, spot, fund, config.events)
    assert np.isnan(p.surprise.iloc[0]) and p.surprise.iloc[1] == pytest.approx(1.0)
    assert p.next_class.iloc[:3].tolist() == [0, 1, 2]
    assert p.market_asof.iloc[0] == dates[4] and p.next_date.iloc[0] == dates[5]
    assert p.iloc[0][["proxy_cut", "proxy_hold", "proxy_hike"]].sum() == pytest.approx(1.0)
    quote = dates[4]
    end = quote + pd.DateOffset(months=1)
    yearfrac = (end - quote).days / 365
    exp = (
        (100 * np.expm1(0.0404 * yearfrac) / yearfrac - 4)
        * 100
        * (end - quote).days
        / (end - dates[5]).days
        / 25
    )
    assert p.market.iloc[0] == pytest.approx(exp)
    fund.loc[quote:] += 10
    assert es.event_panel(votes, spot, fund, config.events).market.iloc[0] == p.market.iloc[0]
    assert pd.isna(p.market.iloc[-1])
    stale = spot.loc[~spot.date.isin(dates[1:12])]
    assert pd.isna(es.event_panel(votes, stale, fund, config.events).surprise.iloc[2])


def test_paired_expanding_forecasts(config):
    rng = np.random.default_rng(710)
    n = 55
    dates = pd.date_range("2016-01-01", periods=n + 1, freq="28D")
    split = rng.integers(-3, 4, n)
    market = rng.uniform(-1, 1, n)
    outcome = np.digitize(market + 0.15 * split + rng.normal(0, 0.5, n), [-0.35, 0.35])
    events = pd.DataFrame(
        {
            "meeting_date": dates[:-1],
            "next_date": dates[1:],
            "market_asof": dates[1:] - pd.Timedelta(days=1),
            "market": market,
            "split": split,
            "next_class": outcome,
            "bank_rate_after": 2.0,
            "emergency": False,
            "next_emergency": False,
            "simultaneous": True,
            "surprise": rng.normal(size=n),
            "dissent_hawkish": np.maximum(split, 0),
            "dissent_dovish": np.maximum(-split, 0),
            "internal_split": split,
            "external_split": 0,
        }
    )
    for h in config.events.horizons:
        events[f"move_{h}"] = rng.normal(size=n)
    cfg = replace(config.events, min_train=15)
    pred = es.predictions(events, cfg)
    assert len(pred) > 40 and pred.status.eq("scored").all()
    np.testing.assert_allclose(pred[["p_cut", "p_hold", "p_hike"]].sum(axis=1), 1.0, atol=1e-12)
    assert pred.groupby("meeting_date").size().eq(2).all()
    altered = events.copy()
    altered.loc[30:, "next_class"] = (altered.loc[30:, "next_class"] + 1) % 3
    before = pred.meeting_date <= dates[30]
    cols = ["training_meetings", "model", "p_cut", "p_hold", "p_hike"]
    pd.testing.assert_frame_equal(pred.loc[before, cols], es.predictions(altered, cfg).loc[before, cols])
    # At a deliberately earlier quote time, later training outcomes are still unknown.
    early = events.copy()
    early.loc[30, "market_asof"] = dates[24]
    p = es.predictions(early, cfg)
    assert p.loc[p.meeting_date == dates[30], "training_meetings"].tolist() == [24, 24]
    coefficients, scores, forecasts = es.study(events, cfg, 0.35)
    s = scores.loc[scores["sample"] == "Joint-release period"].set_index("model")
    assert s.n.nunique() == 1 and s.n.iloc[0] == len(pred) // 2
    assert scores.loc[scores["sample"].str.startswith("Pre-2008"), "n"].eq(0).all()
    assert len(coefficients) > 0 and len(forecasts) >= len(pred)
