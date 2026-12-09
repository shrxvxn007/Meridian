from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import requests

from meridian.config import load_config


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    def unexpected_request(*args, **kwargs):
        pytest.fail("An offline test attempted an HTTP request")

    monkeypatch.setattr(requests.sessions.Session, "request", unexpected_request)


@pytest.fixture
def fixtures():
    return Path(__file__).resolve().parent / "fixtures"


@pytest.fixture
def config():
    return load_config(Path(__file__).resolve().parents[1] / "config/default.yaml")


@pytest.fixture
def simulated_macro():
    rng = np.random.default_rng(14)
    pi = rng.normal(2, 0.9, 600)
    gap = rng.normal(0, 1.6, 600)
    r = np.full(600, 3.0)
    for i in range(1, 600):
        r[i] = (
            0.85 * r[i - 1] + 0.15 * (1 + pi[i] + 0.5 * (pi[i] - 2) + 0.5 * gap[i]) + rng.normal(0, 0.1)
        )
    return pd.DataFrame(
        {"policy_rate": r, "inflation": pi, "gap": gap},
        index=pd.date_range("1970-01-31", periods=600, freq="ME", name="date"),
    )
