from dataclasses import replace

import numpy as np
import pandas as pd
import pytest

from meridian.macro import policy_path
from meridian.macro.taylor import rolling


def test_forward_bootstrap():
    left = np.arange(24) / 12
    right = left + 1 / 12
    a, b = 3.0, 0.4
    np.testing.assert_allclose(
        policy_path.forward(left, right, a + b * left, a + b * right),
        a + b * (left + right),
        atol=1e-10,
        rtol=0,
    )
    with pytest.raises(ValueError, match="positive length"):
        policy_path.forward(1, 1, 3, 3)
    # An older forward observation in this month must never be mixed into the closing curve.
    frame = pd.DataFrame(
        {
            "date": pd.Timestamp("2024-01-31"),
            "curve": "ois_spot",
            "maturity_years": right,
            "rate_pct": a + b * right,
        }
    )
    old = frame.assign(date=pd.Timestamp("2024-01-30"), curve="ois_fwd", rate_pct=9.0)
    next_month = frame.assign(date=pd.Timestamp("2024-02-29"))
    quote = next_month.iloc[[5]].assign(curve="ois_fwd", rate_pct=3.75)
    fwd, spot = policy_path.market_paths(pd.concat([old, frame, next_month, quote]), 24)
    np.testing.assert_allclose(fwd.iloc[0], a + b * (left + right), atol=1e-10, rtol=0)
    assert fwd.iloc[1, 5] == 3.75 and spot.iloc[1, 5] == a + b * right[5]
    assert policy_path.market_paths(frame.iloc[:0], 24)[0].empty
    forward_only, no_spot = policy_path.market_paths(quote, 24)
    assert forward_only.iloc[0, 5] == 3.75 and no_spot.isna().all().all()


def test_path_recursion_and_partial_month(simulated_macro, config):
    data = simulated_macro.iloc[:78]
    cfg = replace(config.macro, window=36, min_obs=22, horizon=6)
    fits = rolling(data, cfg, "uk")
    extra = data.index[-1] + pd.offsets.MonthEnd()
    market = pd.DataFrame(3.5, index=data.index.append(pd.DatetimeIndex([extra])), columns=range(1, 7))
    market = market.add(0.1 * np.sin(np.arange(len(market))), axis=0)
    panel = policy_path.paths(data, fits, market, market, cfg, "uk")
    s = fits.loc[data.index[-1]]
    pi, y = data.iloc[-1][["inflation", "gap"]]
    goal = s.r_star + pi + s.phi_pi * (pi - cfg.inflation_target) + s.phi_y * y
    tail = panel.loc[panel.date == data.index[-1]].set_index("months")
    for h in tail.index:
        assert tail.at[h, "rule_rw"] == pytest.approx(s.rho**h * s.actual + (1 - s.rho**h) * goal)
    assert tail.future_change_bp.isna().all()
    np.testing.assert_allclose(panel.gap_bp, 100 * (panel.market - panel.rule))
    results = policy_path.diagnostics(panel, [1, 3, 24]).set_index("months")
    assert results.at[1, "n"] > results.at[3, "n"] > 0 and results.at[24, "n"] == 0
    assert results.at[3, "rw_pi_rmse"] > 0
