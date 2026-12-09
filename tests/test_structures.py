import numpy as np
import pandas as pd

from meridian.rv.structures import fixed_fly, fly_weights, steepener


def test_pca_fly_neutral():
    a = np.array([[0.42, 0.49, 0.50], [-0.60, 0.08, 0.41]])
    df = pd.DataFrame(
        [a.ravel(), np.ones(6)], columns=["pc1_2", "pc1_5", "pc1_10", "pc2_2", "pc2_5", "pc2_10"]
    )
    w = fly_weights(df)
    assert w.iloc[0, 1] == 1
    np.testing.assert_allclose(a @ w.iloc[0], 0, atol=1e-10)
    assert w.iloc[1].isna().all()
    assert sum(fixed_fly()) == sum(steepener()) == 0
