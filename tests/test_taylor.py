import numpy as np

from meridian.macro.taylor import design, estimate, recover, rolling


def test_recovers_known_parameters(simulated_macro, config):
    truth = [0.85, 0.5, 0.5, 1.0]
    p = np.array([0.0, 0.85, 0.15 * 1.5, 0.15 * 0.5])
    vals, jac = recover(p, 2.0)
    np.testing.assert_allclose(vals, truth)
    for k in range(4):
        h = np.eye(4)[k] * 1e-6
        np.testing.assert_allclose(
            jac[:, k], (recover(p + h, 2.0)[0] - recover(p - h, 2.0)[0]) / 2e-6, atol=1e-8
        )
    fit = estimate(design(simulated_macro, config.macro, "uk"), 2, 6)
    for name, x in zip(["rho", "phi_pi", "phi_y", "r_star"], truth):
        assert abs(fit[name] - x) < 2 * fit[name + "_se"]


def test_rolling_is_out_of_sample(simulated_macro, config):
    frame = simulated_macro.iloc[:135].copy()
    before = rolling(frame, config.macro, "uk")
    frame.iloc[128:] += 17
    after = rolling(frame, config.macro, "uk")
    assert before.implied.iloc[128] == after.implied.iloc[128]
    assert before.implied.iloc[:120].isna().all()
