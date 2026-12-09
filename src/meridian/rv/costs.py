"""One-way transaction costs in bp per unit absolute traded DV01."""

from collections.abc import Sequence

import numpy as np
from numpy.typing import NDArray


def leg_costs(
    terms: NDArray[np.float64], boundary: float, levels: Sequence[float]
) -> NDArray[np.float64]:
    """Return one-way costs in yield bp using a maturity boundary in years."""
    return np.asarray(np.where(terms <= boundary, levels[0], levels[1]), dtype=float)
