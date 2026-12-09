"""Frozen run settings. Rate levels are percentage points, maturities are years."""

from collections.abc import Mapping
from dataclasses import dataclass
from importlib.metadata import distribution
from pathlib import Path
from types import MappingProxyType
from typing import Any

import pandas as pd
import yaml


@dataclass(frozen=True)
class Macro:
    window: int
    min_obs: int
    hac_lags: int
    inflation_target: float
    real_neutral: float
    phi_pi: float
    phi_y: float
    balanced_phi_y: float
    okun: float
    uk_gap: str
    hp_monthly: float
    hp_quarterly: float
    elb_handling: str
    floor_uk: float
    floor_us: float
    elb_band_bp: float
    var_lags: int
    horizon: int
    report_horizons: tuple[int, ...]
    uk_cpi_lag: int
    uk_labour_lag: int
    uk_quarterly_lag: int
    us_monthly_lag: int
    quarterly_lag: int

    def floor(self, country: str) -> float:
        return {"uk": self.floor_uk, "us": self.floor_us}[country]


@dataclass(frozen=True)
class Curves:
    grid: tuple[float, ...]
    pca_uk: tuple[float, ...]
    pca_us: tuple[float, ...]
    pca_window: int
    lambda1: tuple[float, float]
    lambda2: tuple[float, float]
    lambda_gap: float
    grid_steps: int
    weights: str
    warm_ratio: float
    flag_rmse_bp: float
    gsw_step_months: int


@dataclass(frozen=True)
class RV:
    z_window: int
    entry_z: float
    exit_z: float
    max_hold: int
    carry_months: float
    coupon_frequency: int
    trading_days: int
    days_per_year: float
    gap_entry_bp: float
    steepener_hedge: str
    costs_uk: tuple[float, float]
    costs_us: tuple[float, float]
    cost_boundary: float
    cost_multipliers: tuple[float, ...]
    random_draws: int
    subperiods: Mapping[str, tuple[str | None, str | None]]


@dataclass(frozen=True)
class Events:
    horizons: tuple[int, ...]
    min_train: int
    probit_ridge: float
    decision_step_bp: float
    simultaneous_from: str
    crisis_split: str
    max_close_age_days: int
    emergencies: tuple[str, ...]


@dataclass(frozen=True)
class Source:
    group: str
    filename: str
    url: str


@dataclass(frozen=True)
class Config:
    root: Path
    source_file: Path
    start: pd.Timestamp
    end: pd.Timestamp
    train_end: pd.Timestamp
    seed: int
    macro: Macro
    curves: Curves
    rv: RV
    events: Events
    sources: Mapping[str, Source]

    @property
    def config_dir(self) -> Path:
        return self.source_file.parent


def _freeze(node: dict[str, Any]) -> dict[str, Any]:
    return {
        k: tuple(v)
        if isinstance(v, list)
        else MappingProxyType(_freeze(v))
        if isinstance(v, dict)
        else v
        for k, v in node.items()
    }


def resource_path(root: Path, relative: str) -> Path:
    """Find project settings or documentation in a checkout, editable install or wheel."""
    local = root / relative
    if local.is_file():
        return local
    source = Path(__file__).resolve().parents[1]
    if source.name == "src" and (source.parent / relative).is_file():
        return source.parent / relative
    package = distribution("meridian-rates")
    for file in package.files or ():
        if file.as_posix().endswith(f"share/meridian/{relative}"):
            return Path(package.locate_file(file))
    raise FileNotFoundError(f"Missing Meridian resource {relative}")


def load_config(path: Path | None = None, root: Path | None = None) -> Config:
    root = (root or Path.cwd()).resolve()
    if path is None:
        path = resource_path(root, "config/default.yaml")
    settings = yaml.safe_load(path.read_text())
    try:
        m = Macro(**_freeze(settings["macro"]))
        c = Curves(**_freeze(settings["curves"]))
        r = RV(**_freeze(settings["rv"]))
        e = Events(**_freeze(settings["events"]))
        sources = MappingProxyType({k: Source(*v) for k, v in settings["sources"].items()})
        cfg = Config(
            root,
            path.resolve(),
            pd.Timestamp(settings["start"]),
            pd.Timestamp(settings["end"] or pd.Timestamp.today().normalize()),
            pd.Timestamp(settings["train_end"]),
            settings["seed"],
            m,
            c,
            r,
            e,
            sources,
        )
    except (TypeError, KeyError) as exc:
        raise ValueError(f"Invalid settings in {path}: {exc}") from exc
    if (
        cfg.start > cfg.end
        or m.uk_gap not in ("okun", "hp_gdp")
        or m.elb_handling not in ("exclude", "shadow")
    ):
        raise ValueError("Invalid dates, UK gap or ELB method")
    if (
        not 4 < m.min_obs <= m.window
        or not 0 <= m.hac_lags < m.window
        or not 0 < m.var_lags < m.window / 3
    ):
        raise ValueError("Invalid macro estimation window or lags")
    if (
        min(m.uk_cpi_lag, m.uk_labour_lag, m.uk_quarterly_lag, m.us_monthly_lag, m.quarterly_lag) < 0
        or min(m.hp_monthly, m.hp_quarterly) <= 0
    ):
        raise ValueError("Invalid release lag or HP smoothing parameter")
    if (
        not m.report_horizons
        or min(m.report_horizons) < 1
        or max(m.report_horizons) > m.horizon
        or m.horizon < 12
    ):
        raise ValueError("Requested horizon outside the policy path")
    if (
        c.weights not in ("equal", "inverse_duration")
        or c.pca_window < 3
        or c.grid_steps < 2
        or c.gsw_step_months <= 0
    ):
        raise ValueError("Invalid curve weighting, estimation window or tenor step")
    if (
        len(set(c.grid)) < 6
        or min(c.grid) <= 0
        or not all({2, 5, 10, 30} <= set(x) for x in (c.pca_uk, c.pca_us))
    ):
        raise ValueError("NSS needs six distinct positive tenors; PCA needs 2, 5, 10 and 30 years")
    if (
        not 0 < c.lambda1[0] < c.lambda1[1]
        or not 0 < c.lambda2[0] < c.lambda2[1]
        or c.lambda1[1] + c.lambda_gap >= c.lambda2[1]
        or c.lambda_gap <= 0
    ):
        raise ValueError("Invalid NSS decay bounds")
    if (
        not 0 <= r.exit_z < r.entry_z
        or r.steepener_hedge not in ("dv01", "pc1")
        or min(
            r.max_hold,
            r.trading_days,
            r.z_window - 1,
            r.random_draws,
            r.coupon_frequency,
            r.days_per_year,
            r.carry_months,
        )
        <= 0
        or min(*r.costs_uk, *r.costs_us, *r.cost_multipliers, r.gap_entry_bp) < 0
    ):
        raise ValueError("Invalid portfolio, signal or cost settings")
    if e.min_train < 3 or e.decision_step_bp <= 0 or e.max_close_age_days < 1 or e.probit_ridge < 0:
        raise ValueError("Invalid MPC forecast settings")
    return cfg
