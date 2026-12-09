import numpy as np
import pandas as pd
import pytest

from meridian.rv.backtest import baseline_blocks, ledger, metrics, strategy_run
from meridian.rv.costs import leg_costs
from meridian.rv.signals import fly_signal, hold_weights, policy_signal, zscore
from meridian.rv.structures import pc1_steepener


@pytest.fixture
def trade():
    d = pd.bdate_range("2024-01-01", periods=5)
    side = pd.Series([0.0, 1.0, 1.0, 0.0, -1.0], index=d)
    ratios = pd.DataFrame({2.0: 1.0, 10.0: -1.0}, index=d)
    moves = pd.DataFrame({2.0: [9.0, 1.0, -2.0, 9.0, 3.0], 10.0: [9.0, 3.0, 1.0, 9.0, 1.0]}, index=d)
    carry = pd.DataFrame({2.0: 0.2, 10.0: 0.1}, index=d)
    roll = pd.DataFrame({2.0: 0.0, 10.0: 0.2}, index=d)
    return side, ratios, moves, carry, roll


def test_deterministic_pnl(trade):
    side, ratios, moves, carry, roll = trade
    book = strategy_run(side, ratios, moves, carry, roll, np.array([0.1, 0.2]))
    np.testing.assert_allclose(book["yield"], [0, 2, 3, 0, 2])
    np.testing.assert_allclose(book.carry, [0, 0.1, 0.1, 0, -0.1])
    np.testing.assert_allclose(book.roll, [0, -0.2, -0.2, 0, 0.2])
    np.testing.assert_allclose(book.costs, [0, -0.3, 0, -0.3, -0.6])
    np.testing.assert_allclose(book.pnl, [0, 1.6, 2.9, -0.3, 1.5])
    result = metrics(book, 252)
    assert result["trades"] == 2 and result["avg_hold"] == 1.5
    assert result["turnover"] == 8 and result["max_dd"] == pytest.approx(0.3)
    assert metrics(book.iloc[:0], 252)["days"] == 0
    always = strategy_run(
        pd.Series(1.0, index=side.index), ratios, moves, carry, roll, np.zeros(2), always=True
    )
    assert always.dv01_2.eq(1).all()
    with pytest.raises(ValueError, match="Missing yield"):
        ledger(hold_weights(side, ratios), moves * float("nan"), carry, roll, np.zeros(2), side)
    with pytest.raises(ValueError, match="Nonfinite"):
        ledger(ratios * float("nan"), moves, carry, roll, np.zeros(2), side)


def test_costs_reduce_pnl_monotonically(trade):
    side, ratios, moves, carry, roll = trade
    totals = [
        strategy_run(side, ratios, moves, carry, roll, np.array([0.1, 0.2]) * m).pnl.sum()
        for m in [0, 1, 2, 4]
    ]
    assert np.all(np.diff(totals) < 0)
    np.testing.assert_allclose(leg_costs(np.array([2.0, 10.0, 30.0]), 10, [0.2, 0.4]), [0.2, 0.2, 0.4])
    cost = np.array([0.1, 0.2])
    book = strategy_run(side, ratios, moves, carry, roll, cost)
    args = ([(book, ratios, -moves + carry + roll)], cost, 60, 22, 252, book)
    p, n = baseline_blocks(*args)
    assert 0 <= p <= 100 and n == 60 and baseline_blocks(*args) == (p, n)


def test_signal_timing_and_hedges():
    z = pd.Series([0.0, -2.0, -2.2, -2.4, 0.0, 2.0, 2.1, 0.1])
    expected = pd.Series(1.0, index=z.index)
    assert fly_signal(z, expected, 2, 0.5, 2, False).tolist() == [0, 1, 1, 0, 0, -1, -1, 0]
    assert fly_signal(z, expected, 2, 0.5, 2, True).tolist() == [0, 1, 1, 0, 0, 0, 0, 0]
    history = pd.Series([1.0, 2.0, 3.0, 10.0])
    assert zscore(history, 3).iloc[-1] == 8.0
    dates = pd.to_datetime(["2024-05-31", "2024-06-28", "2024-07-01", "2024-07-31"])
    gaps = pd.Series(
        [26.0, -26.0, 25.0], index=pd.to_datetime(["2024-05-31", "2024-06-30", "2024-07-31"])
    )
    assert policy_signal(dates, gaps, 25.0).tolist() == [1, 1, -1, 0]
    loads = pd.DataFrame({"pc1_2": [0.4, 0.4], "pc1_10": [0.5, 0.0]})
    weights = pc1_steepener(loads)
    assert weights.iloc[0].tolist() == [1, 0, -0.8] and np.isnan(weights.iloc[1, 2])
    ratios = pd.DataFrame({2.0: [1.0, 2.0, 3.0, 4.0], 10.0: [-1.0, -2.0, -3.0, -4.0]})
    held = hold_weights(pd.Series([0.0, 1.0, 1.0, -1.0]), ratios)
    np.testing.assert_allclose(held[2.0], [0, 2, 2, -4])
