"""Covariance PCA of daily percentage-point yield changes; scores are in bp."""

import numpy as np
import pandas as pd
from numpy.typing import NDArray

Array = NDArray[np.float64]


def components(covariance: Array, tenors: Array) -> tuple[Array, Array]:
    """Return the first three sign-normalised loading vectors and fractions of total variance."""
    eigenvalues, vectors = np.linalg.eigh(covariance)
    order = np.argsort(eigenvalues)[::-1]
    loadings = vectors[:, order[:3]]
    i2, i5, i10, i30 = [int(np.flatnonzero(tenors == t)[0]) for t in (2, 5, 10, 30)]
    signs = np.sign([loadings[i10, 0], loadings[i30, 1] - loadings[i2, 1], loadings[i5, 2]])
    total = eigenvalues.sum()
    shares = eigenvalues[order[:3]] / total if total > 0 else np.full(3, np.nan)
    return loadings * np.where(signs == 0, 1, signs), shares


def rolling_pca(yields: pd.DataFrame, window: int) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Fit on daily changes through the previous close and score the current change in bp."""
    changes = yields.diff() * 100
    values = changes.to_numpy(dtype=float)
    terms = np.asarray(yields.columns, dtype=float)
    records, stats, dates = [], [], []
    complete = np.r_[0, np.cumsum(np.isfinite(values).all(axis=1))]
    for i in range(window, len(changes)):
        if complete[i] - complete[i - window] != window:
            continue
        dates.append(changes.index[i])
        history = values[i - window : i]
        loads, shares = components(np.cov(history, rowvar=False), terms)
        scores = (values[i] - history.mean(axis=0)) @ loads
        records.append(loads.T.ravel())
        stats.append(np.r_[shares, scores])
    index = pd.Index(dates, dtype=changes.index.dtype, name=yields.index.name)
    cols = [f"pc{k}_{t:g}" for k in (1, 2, 3) for t in terms]
    return (
        pd.DataFrame(records, index=index, columns=cols),
        pd.DataFrame(stats, index=index, columns=["var1", "var2", "var3", "score1", "score2", "score3"]),
    )
