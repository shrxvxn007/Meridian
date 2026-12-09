"""Coordinate model stages. All cross-stage artefacts use the same processed store."""

from time import perf_counter

import numpy as np
import pandas as pd

from meridian.config import Config
from meridian.curves import nss, pca
from meridian.curves.carry import carry_roll
from meridian.data.build import load, save, spots
from meridian.data.schemas import validate
from meridian.events.event_study import event_panel, study
from meridian.macro import policy_path
from meridian.macro.taylor import rolling
from meridian.rv import backtest, signals, structures
from meridian.rv.costs import leg_costs


def taylor(cfg: Config) -> None:
    for c in ["uk", "us"]:
        m = load(cfg, f"macro_{c}_monthly").set_index("date")
        save(cfg, "taylor_" + c, rolling(m, cfg.macro, c).reset_index())


def path(cfg: Config) -> None:
    for c in ["uk", "us"]:
        h = cfg.macro.horizon
        if c == "uk":
            market, spot = policy_path.market_paths(load(cfg, "ois_uk_daily"), h)
        else:
            market, spot = nss.treasury_proxy(load(cfg, "gsw"), h, cfg.curves.gsw_step_months)
        f = policy_path.paths(
            load(cfg, f"macro_{c}_monthly").set_index("date"),
            load(cfg, "taylor_" + c).set_index("date"),
            market,
            spot,
            cfg.macro,
            c,
        )
        f = f[(f.date >= cfg.start) & (f.date <= cfg.end)]
        save(cfg, "path_" + c, f)
        save(cfg, "forecast_reg_" + c, policy_path.diagnostics(f, cfg.macro.report_horizons))


def curves(cfg: Config) -> None:
    times = []
    for c in ["uk", "us"]:
        wide = spots(cfg, c)
        columns = list(cfg.curves.pca_uk if c == "uk" else cfg.curves.pca_us)
        before = perf_counter()
        loadings, stats = pca.rolling_pca(wide.reindex(columns=columns), cfg.curves.pca_window)
        times.append((c, "PCA", perf_counter() - before))
        save(cfg, "pca_load_" + c, loadings.reset_index())
        save(cfg, "pca_stats_" + c, stats.reset_index())
        diff = wide.reindex(columns=columns).diff().dropna()
        share = np.full(3, np.nan)
        if len(diff) >= 2:
            _, share = pca.components(diff.cov().to_numpy(), np.asarray(columns, dtype=float))
        save(
            cfg,
            "pca_ref_" + c,
            pd.DataFrame(
                {
                    "component": [1, 2, 3],
                    "share": share,
                    "cumulative": share.cumsum(),
                    "n": len(diff),
                    "first": diff.index.min(),
                    "last": diff.index.max(),
                }
            ),
        )
        before = perf_counter()
        grid = np.array(cfg.curves.grid, dtype=float)
        if c == "us":
            original = nss.gsw_parameters(load(cfg, "gsw")).set_index("date")
            fitdata = pd.DataFrame(
                nss.published_yields(original, grid), index=original.index, columns=grid
            )
        else:
            fitdata = wide.reindex(columns=grid)
        params = nss.daily_fit(fitdata, cfg.curves)
        times.append((c, "NSS", perf_counter() - before))
        save(cfg, "nss_params_" + c, validate("nss_params_" + c, params))
        if c == "us":
            terms = np.arange(2.0, 31.0)
            benchmark = nss.published_yields(original.loc[params.date], terms)
            err = 100 * np.abs(nss.published_yields(params, terms) - benchmark)
            published = wide.reindex(index=params.date, columns=terms).to_numpy()
            data = pd.DataFrame(
                {
                    "date": params.date,
                    "median_bp": np.nanmedian(err, axis=1),
                    "max_bp": np.nanmax(err, axis=1),
                }
            )
            save(cfg, "gsw_daily_errors", data)
            save(
                cfg,
                "gsw_validation",
                pd.DataFrame(
                    [
                        {
                            "median_bp": np.nanmedian(err),
                            "p99_bp": np.nanquantile(err, 0.99),
                            "published_rounding_median_bp": np.nanmedian(
                                100 * np.abs(published - benchmark)
                            ),
                            "observations": np.isfinite(err).sum(),
                        }
                    ]
                ),
            )
    save(cfg, "curve_times", pd.DataFrame(times, columns=["country", "stage", "seconds"]))


def backtests(cfg: Config) -> None:
    summary, subperiods, sensitivity, equities = [], [], [], []
    pars = cfg.rv
    terms = np.array([2.0, 5.0, 10.0])
    for c in ["uk", "us"]:
        wide = spots(cfg, c)
        # Retain partial closes: a missing required leg interrupts the trading block.
        leg_yields = wide.reindex(columns=terms)
        loadings = load(cfg, "pca_load_" + c).set_index("date")
        w = structures.fly_weights(loadings).reindex(wide.index)
        funding = load(cfg, "funding_" + c).set_index("date").funding
        # Each overnight fixing is published on the following business day.
        idx = funding.index.searchsorted(wide.index, side="left")
        known = pd.Series(np.r_[np.nan, funding.to_numpy()][idx], index=wide.index)
        carry, roll = carry_roll(wide, known, terms, pars.carry_months / 12, pars.coupon_frequency)
        days = wide.index.to_series().diff().dt.days
        accrual = days / (pars.days_per_year * pars.carry_months / 12)
        moves = 100 * leg_yields.diff()
        cday = carry.shift().mul(accrual, axis=0)
        rday = roll.shift().mul(accrual, axis=0)
        paths = load(cfg, "path_" + c)
        gaps = paths.loc[paths.months == 12].set_index("date").gap_bp
        flat = pd.DataFrame(
            np.tile(structures.fixed_fly(), (len(wide), 1)), index=wide.index, columns=terms
        )
        slope = pd.DataFrame(
            np.tile(structures.steepener(), (len(wide), 1)), index=wide.index, columns=terms
        )
        if pars.steepener_hedge == "pc1":
            slope = structures.pc1_steepener(loadings).reindex(wide.index)
        strategies = []
        for label, weights in [("50-50", flat), ("PCA", w)]:
            level = (weights * leg_yields).sum(axis=1, min_count=3) * 100
            z = signals.zscore(level, pars.z_window)
            expected = (weights * (carry + roll)).sum(axis=1, min_count=3)
            if label == "PCA":
                save(
                    cfg, "fly_level_" + c, pd.DataFrame({"date": wide.index, "level_bp": level, "z": z})
                )
            for filtered in [False, True]:
                strategies.append(
                    (
                        label + (" carry-filtered fly" if filtered else " fly"),
                        weights,
                        z.notna(),
                        z,
                        expected,
                        filtered,
                    )
                )
        signal = signals.policy_signal(wide.index, gaps, pars.gap_entry_bp)
        scheduled = gaps.dropna()
        valid_path = signals.policy_signal(wide.index, pd.Series(1.0, index=scheduled.index), 0.0) != 0
        strategies.append(("Policy steepener/flattener", slope, valid_path, signal, None, False))
        costs = leg_costs(terms, pars.cost_boundary, pars.costs_uk if c == "uk" else pars.costs_us)
        for strategy, weights, valid, predictor, expected, filtered in strategies:
            history = weights.shift()
            ready = (
                valid.cummax().shift(fill_value=False)
                & history.notna().all(axis=1)
                & moves.notna().all(axis=1)
                & cday.notna().all(axis=1)
                & rday.notna().all(axis=1)
            )
            # Missing signals (including months with unidentified rules) force a flat position.
            eligible = ready[ready].index
            for phase, left, right in [
                ("Train", cfg.start, cfg.train_end),
                ("Test", cfg.train_end + pd.Timedelta(days=1), cfg.end),
            ]:
                ix = eligible[(eligible >= left) & (eligible <= right)]
                # A data gap closes the position. Process each contiguous block on its own.
                spans = wide.index.get_indexer(ix)
                blocks = (
                    np.split(np.arange(len(ix)), np.flatnonzero(np.diff(spans) > 1) + 1)
                    if len(ix)
                    else []
                )
                books = []
                always_books = []
                random_inputs = []
                for block_id, block in enumerate(blocks):
                    dates = ix[block]
                    decision_days = wide.index[spans[block] - 1]
                    if expected is None:
                        side = predictor.loc[decision_days].copy()
                    else:
                        side = signals.fly_signal(
                            predictor.loc[decision_days],
                            expected.loc[decision_days],
                            pars.entry_z,
                            pars.exit_z,
                            pars.max_hold,
                            filtered,
                        )
                    side.index = dates
                    args = (
                        history.loc[dates],
                        moves.loc[dates],
                        cday.loc[dates],
                        rday.loc[dates],
                        costs,
                    )
                    book = backtest.strategy_run(side, *args)
                    books.append(book.assign(block=block_id))
                    always_books.append(
                        backtest.strategy_run(pd.Series(1.0, index=dates), *args, always=True).assign(
                            block=block_id
                        )
                    )
                    random_inputs.append((book, args[0], -args[1] + args[2] + args[3]))
                empty = backtest.ledger(
                    history.iloc[:0], moves, cday, rday, costs, pd.Series(dtype=float)
                )
                book = pd.concat(books) if books else empty
                always = pd.concat(always_books) if always_books else empty
                base = {"country": c.upper(), "strategy": strategy, "period": phase}
                # Draw separately within each contiguous trading block, pool daily P&L moments.
                percentile, n = backtest.baseline_blocks(
                    random_inputs, costs, pars.random_draws, cfg.seed, pars.trading_days, book
                )
                for label, led in [("Signal", book), ("Always on", always)]:
                    stats = backtest.metrics(led, pars.trading_days)
                    summary.append(
                        base
                        | {
                            "portfolio": label,
                            **stats,
                            "random_pct": percentile if label == "Signal" else np.nan,
                            "valid_draws": n if label == "Signal" else 0,
                        }
                    )
                if len(book):
                    equities.append(
                        book.assign(date=ix, always=always.pnl).assign(**base).reset_index(drop=True)
                    )
                for mult in pars.cost_multipliers:
                    led = book.assign(pnl=book.pnl + (mult - 1) * book.costs, costs=mult * book.costs)
                    sensitivity.append(
                        base | {"cost_multiple": mult, **backtest.metrics(led, pars.trading_days)}
                    )
                for label, (first, last) in pars.subperiods.items():
                    led = book.loc[
                        pd.Timestamp(first) if first else left : pd.Timestamp(last) if last else right
                    ]
                    subperiods.append(
                        base | {"subperiod": label, **backtest.metrics(led, pars.trading_days)}
                    )
    for name, rows in [
        ("backtest_metrics", summary),
        ("subperiods", subperiods),
        ("cost_sensitivity", sensitivity),
    ]:
        save(cfg, name, pd.DataFrame(rows))
    save(
        cfg,
        "equity",
        pd.concat(equities, ignore_index=True)
        if equities
        else pd.DataFrame(columns=["date", "pnl", "always", "country", "strategy", "period"]),
    )


def events(cfg: Config) -> None:
    p = event_panel(
        load(cfg, "mpc_meetings"),
        load(cfg, "ois_uk_daily"),
        load(cfg, "funding_uk").set_index("date").funding,
        cfg.events,
    )
    save(cfg, "event_panel", p)
    a, b, d = study(p, cfg.events, cfg.macro.floor_uk + cfg.macro.elb_band_bp / 100)
    for name, table in [("event_coefficients", a), ("event_scores", b), ("event_predictions", d)]:
        save(cfg, name, table)
