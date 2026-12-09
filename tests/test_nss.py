from dataclasses import replace

import numpy as np
import pandas as pd
import pytest

from meridian.curves.nss import basis, daily_fit, fit_curve, published_yields, treasury_proxy


def test_recovers_parameters(config):
    terms = np.linspace(0.5, 30, 120)
    decay = np.array([1.6, 9.5])
    clean = basis(terms, decay) @ np.array([3, -2.2, 2.5, -3.5])
    noisy = clean + np.random.default_rng(31).normal(0, 0.005, len(terms))
    fitted = fit_curve(terms, noisy, config.curves)
    np.testing.assert_allclose(fitted.decay, decay, rtol=0.10)
    np.testing.assert_allclose(basis(terms, fitted.decay) @ fitted.beta, clean, atol=0.01)
    assert fitted.rmse_bp < 1
    grid = pd.DataFrame([clean, noisy, noisy, np.full(len(terms), np.nan)], columns=terms)
    fits = daily_fit(grid, replace(config.curves, weights="inverse_duration", flag_rmse_bp=0.2))
    assert len(fits) == 3 and (fits.n_points == len(terms)).all()
    assert fits.flagged.tolist() == [False, True, True]
    np.testing.assert_allclose(published_yields(fits, terms)[1], clean, atol=0.01)


def test_handles_flat_curve(config):
    terms = np.arange(1.0, 12.0)
    fitted = fit_curve(terms, np.full_like(terms, -0.25), config.curves)
    np.testing.assert_allclose(fitted.beta, [-0.25, 0, 0, 0], atol=1e-12)
    assert fitted.rmse_bp == 0
    with pytest.raises(ValueError, match="Six"):
        fit_curve(terms[:5], terms[:5], config.curves)


def test_treasury_proxy_uses_observed_month_end():
    dates = pd.to_datetime(["2024-01-30", "2024-01-31", "2024-02-28", "2024-02-29"])
    frame = pd.DataFrame(
        {
            "date": dates,
            "BETA0": [3.0, 4.0, 5.0, np.nan],
            "BETA1": 0.0,
            "BETA2": 0.0,
            "BETA3": 0.0,
            "TAU1": 2.0,
            "TAU2": 8.0,
        }
    )
    forwards, spots = treasury_proxy(frame, 12, 3)
    for row, level in enumerate([4.0, 5.0]):
        np.testing.assert_allclose(spots.iloc[row], level)
        np.testing.assert_allclose(forwards.iloc[row], level)
    frame.loc[1, "BETA1"] = 1.2
    forwards, spots = treasury_proxy(frame, 12, 3)
    assert forwards.iloc[0, 0] == pytest.approx(spots.iloc[0, 2])
    expected = 2 * spots.iloc[0, 5] - spots.iloc[0, 2]
    np.testing.assert_allclose(forwards.iloc[0, 3:6], expected)
