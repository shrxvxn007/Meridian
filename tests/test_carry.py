import numpy as np
import pandas as pd

from meridian.curves.carry import carry_roll, duration


def test_flat_and_linear_curves():
    days = pd.date_range("2024-01-01", periods=3)
    terms = np.array([2.0, 5.0])
    t = np.array([1.0, 2.0, 4.0, 5.0])
    prices = pd.DataFrame([np.full(4, 4.0), 2 + 0.3 * t, np.full(4, np.nan)], index=days, columns=t)
    funding = pd.Series([3.0], index=days[:1])
    years = 1 / 12
    carry, roll = carry_roll(prices, funding, terms, years, 2)
    expected_duration = (1 - (1.02 ** (-2 * terms))) / 0.04
    np.testing.assert_allclose(carry.iloc[0], 100 * years / expected_duration, atol=1e-8)
    np.testing.assert_allclose(roll.iloc[0], 0, atol=1e-8)
    np.testing.assert_allclose(roll.iloc[1], 100 * 0.3 * years, atol=1e-8)
    rates = 2 + 0.3 * terms
    d = (1 - (1 + rates / 200) ** (-2 * terms)) / (rates / 100)
    np.testing.assert_allclose(carry.iloc[1], 100 * (rates - 3) * years / d, atol=1e-8)
    assert carry.iloc[2].isna().all() and roll.iloc[2].isna().all()
    np.testing.assert_allclose(duration(terms, np.zeros(2), 2), terms)
    assert (duration(terms, np.full(2, -0.1), 2) > terms).all()
