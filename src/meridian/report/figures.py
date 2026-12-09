"""Publication figures for the same tables used by the Markdown report."""

from collections.abc import Callable
from pathlib import Path
from textwrap import fill
from typing import Any

import matplotlib
from numpy.typing import NDArray

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from meridian.config import Config
from meridian.data.build import load

UK_SOURCE = "Bank of England and ONS. Meridian calculations."
US_SOURCE = "Federal Reserve Board and FRED. Meridian calculations."
US_NOTE = "US market paths use Treasury forwards, which include a term premium."
COLORS = ["#184e62", "#be5b26", "#438b78", "#75558b", "#65788b"]


def figure(
    folder: Path,
    name: str,
    title: str,
    source: str,
    draw: Callable[[NDArray[Any]], None],
    rows: int = 1,
    columns: int = 1,
) -> None:
    """Write a labelled 150 dpi PNG with enough space for its source and caption."""
    with plt.rc_context(
        {
            "axes.prop_cycle": matplotlib.cycler(color=COLORS),
            "font.size": 9,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.labelcolor": "#233840",
            "axes.edgecolor": "#83939a",
        }
    ):
        fig, axes = plt.subplots(rows, columns, figsize=(8.8, 2.75 * rows + 1.3), squeeze=False)
        try:
            draw(axes)
            for ax in axes.flat:
                ax.grid(axis="y", alpha=0.17)
                handles, labels = ax.get_legend_handles_labels()
                if handles:
                    ax.legend(handles, labels, loc="best", fontsize=8, frameon=False, ncol=2)
            fig.suptitle(title, x=0.08, ha="left", fontsize=13, fontweight="bold")
            fig.text(0.08, 0.014, fill("Source: " + source, 120), fontsize=7.5, color="#45545a")
            fig.tight_layout(rect=(0, 0.105, 1, 0.94))
            fig.savefig(folder / (name + ".png"), dpi=150)
        finally:
            plt.close(fig)


def country_figures(cfg: Config, country: str, folder: Path) -> None:
    cc = country.upper()
    source = UK_SOURCE if country == "uk" else US_SOURCE + " " + US_NOTE
    fits = load(cfg, "taylor_" + country).set_index("date").loc[cfg.start : cfg.end]
    paths = load(cfg, "path_" + country).query("months==12").set_index("date")
    params = load(cfg, "nss_params_" + country)
    loadings = load(cfg, "pca_load_" + country).set_index("date")
    fly = load(cfg, "fly_level_" + country).set_index("date")
    eq = load(cfg, "equity")
    eq = eq[(eq.country == cc) & (eq.period == "Test")]

    def rules(axes: NDArray[Any]) -> None:
        ax = axes[0, 0]
        for k, label in [
            ("actual", "Actual policy rate"),
            ("implied", "Rolling estimate"),
            ("taylor", "Taylor benchmark"),
            ("balanced", "Balanced approach"),
        ]:
            ax.plot(fits.index, fits[k], label=label, lw=1.35 if k in ("actual", "implied") else 0.85)
        ax.fill_between(
            fits.index,
            0,
            1,
            where=fits.elb.to_numpy(),
            transform=ax.get_xaxis_transform(),
            color="#79878c",
            alpha=0.16,
            label="Configured floor band",
        )
        ax.set(xlabel="Month end", ylabel="Policy rate (%)")

    figure(folder, "rules_" + country, cc + " policy rate and reaction functions", source, rules)

    def coefficients(axes: NDArray[Any]) -> None:
        for ax, k, label in zip(
            axes.flat,
            ["rho", "phi_pi", "phi_y", "r_star"],
            [
                "Rate smoothing (ρ)",
                "Inflation response (φπ)",
                "Output response (φy)",
                "Neutral real rate (%)",
            ],
            strict=True,
        ):
            ax.plot(fits.index, fits[k], lw=0.95)
            ax.set(ylabel=label, xlabel="Estimation window end")
            if fits[k].abs().max() > 20:
                ax.set_yscale("symlog", linthresh=1)
                ax.set_ylabel(label + " · symlog")

    figure(
        folder,
        "coefficients_" + country,
        cc + " rolling policy-rule estimates",
        source,
        coefficients,
        2,
        2,
    )

    def gap(axes: NDArray[Any]) -> None:
        ax = axes[0, 0]
        ax.axhline(0, color="#79878c", lw=0.7)
        # Reindex to calendar months to leave actual gaps in the line.
        series = paths.gap_bp.reindex(fits.index)
        ax.plot(series.index, series, lw=1.15)
        ax.set(xlabel="Forecast origin (month end)", ylabel="Market minus rule (bp)")

    figure(folder, "gap_" + country, cc + " twelve-month policy gap", source, gap)

    def rmse(axes: NDArray[Any]) -> None:
        ax = axes[0, 0]
        ax.hist(params.rmse_bp, bins=50, color=COLORS[0])
        ax.axvline(cfg.curves.flag_rmse_bp, color=COLORS[1], label="Flag threshold")
        ax.set(xlabel="Cross-sectional fit RMSE (bp)", ylabel="Trading days")

    figure(folder, "nss_" + country, cc + " daily Nelson–Siegel–Svensson fit error", source, rmse)

    def factors(axes: NDArray[Any]) -> None:
        ax = axes[0, 0]
        if not loadings.empty:
            row = loadings.iloc[-1]
            terms = cfg.curves.pca_uk if country == "uk" else cfg.curves.pca_us
            for k in [1, 2, 3]:
                ax.plot(terms, [row[f"pc{k}_{t:g}"] for t in terms], marker="o", ms=3, label=f"PC{k}")
            ax.set_title(str(row.name.date()), loc="left", fontsize=9)
        ax.set(xlabel="Maturity (years)", ylabel="Unit-length loading")

    figure(folder, "pca_" + country, cc + " rolling principal-component loadings", source, factors)

    def level(axes: NDArray[Any]) -> None:
        ax = axes[0, 0]
        ax.plot(fly.index, fly.level_bp, lw=0.85)
        ax.axhline(0, color="#79878c", lw=0.7)
        ax.set(xlabel="Curve close", ylabel="Weighted fly level (bp)")

    figure(folder, "fly_" + country, cc + " PCA-hedged 2s5s10s butterfly", source, level)

    def equity(axes: NDArray[Any]) -> None:
        for ax, strategies in zip(
            axes.flat,
            [
                ["50-50 fly", "50-50 carry-filtered fly", "PCA fly", "PCA carry-filtered fly"],
                ["Policy steepener/flattener"],
            ],
            strict=True,
        ):
            for strategy in strategies:
                data = eq[eq.strategy == strategy].sort_values("date")
                if len(data):
                    ax.plot(data.date, data.pnl.cumsum(), label=strategy, lw=1.15)
            ax.axhline(0, color="#79878c", lw=0.7)
            ax.set(xlabel="Holding-period end", ylabel="Cumulative net P&L (bp)")

    figure(folder, "equity_" + country, cc + " out-of-sample strategy P&L", source, equity, 2, 1)
