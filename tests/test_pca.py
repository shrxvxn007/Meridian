import numpy as np
import pandas as pd

from meridian.curves.pca import components, rolling_pca


def test_sign_convention():
    rng = np.random.default_rng(164)
    terms = np.array([2.0, 5.0, 10.0, 30.0])
    x = rng.normal(size=(200, 4)) * rng.choice([-1, 1], size=4)
    loads, v = components(np.cov(x.T), terms)
    assert loads[2, 0] >= 0 and loads[-1, 1] >= loads[0, 1] and loads[1, 2] >= 0
    assert 0 < v.sum() <= 1
    yields = pd.DataFrame(x, columns=terms)
    loads1, stats = rolling_pca(yields, 40)
    yields.iloc[41:] += 1000
    loads2, _ = rolling_pca(yields, 40)
    assert loads1.iloc[0].equals(loads2.iloc[0])
    assert len(stats) == 159
