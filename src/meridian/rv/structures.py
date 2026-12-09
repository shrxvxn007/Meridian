"""Signed receive DV01 weights. Positive belly DV01 receives five years."""

import numpy as np
import pandas as pd
from numpy.typing import NDArray


def fly_weights(loadings: pd.DataFrame) -> pd.DataFrame:
    """Solve level and slope neutrality with unit DV01 at 5y. Missing if singular."""
    matrix = loadings[["pc1_2", "pc1_10", "pc2_2", "pc2_10"]].to_numpy().reshape(-1, 2, 2)
    rhs = -loadings[["pc1_5", "pc2_5"]].to_numpy()
    weights = np.full((len(loadings), 3), np.nan)
    valid = np.isfinite(matrix).all(axis=(1, 2)) & (abs(np.linalg.det(matrix)) > 1e-10)
    weights[valid, 1] = 1.0
    wings = np.linalg.solve(matrix[valid], rhs[valid, :, None]).reshape(-1, 2)
    weights[np.ix_(valid, [0, 2])] = wings
    return pd.DataFrame(weights, index=loadings.index, columns=[2.0, 5.0, 10.0])


def fixed_fly() -> NDArray[np.float64]:
    """Receive the five-year belly against equal two- and ten-year wing DV01s."""
    return np.array([-0.5, 1.0, -0.5])


def steepener() -> NDArray[np.float64]:
    """Return two-, five- and ten-year receive DV01 weights for a unit steepener."""
    return np.array([1.0, 0.0, -1.0])


def pc1_steepener(loadings: pd.DataFrame) -> pd.DataFrame:
    """Receive one unit of two-year DV01, hedge the rolling first principal component."""
    long_end = -loadings.pc1_2 / loadings.pc1_10.where(loadings.pc1_10.abs() > 1e-10)
    return pd.DataFrame({2.0: 1.0, 5.0: 0.0, 10.0: long_end}, index=loadings.index)
