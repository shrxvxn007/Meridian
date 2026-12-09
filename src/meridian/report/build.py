"""Render the research report from stored results, retaining adverse and unavailable results."""

from datetime import datetime, timezone
from collections.abc import Iterable
from pathlib import Path
from time import perf_counter
import json
import os
import re
import shutil
import tempfile
import xml.etree.ElementTree as ET

import numpy as np
import pandas as pd
import yaml
from meridian.config import Config, resource_path
from meridian.data.build import load
from meridian.data.cache import read_manifest
from meridian.report.figures import country_figures

METRICS = {
    "days": "Observed days",
    "trades": "Trades",
    "annual_mean": "Annual mean P&L (bp)",
    "vol": "Annual volatility (bp)",
    "sharpe": "Sharpe",
    "hit_rate": "Positive-day fraction while invested",
    "avg_hold": "Mean hold (trading days)",
    "max_dd": "Maximum drawdown (bp)",
    "calmar": "Calmar",
    "turnover": "Turnover (DV01 units)",
    "yield": "Yield-move P&L (bp)",
    "carry": "Carry (bp)",
    "roll": "Roll-down (bp)",
    "costs": "Costs (bp)",
    "random_pct": "Random-entry Sharpe percentile",
    "valid_draws": "Valid random draws",
}
PORTFOLIOS = [("Train", "Signal"), ("Train", "Always on"), ("Test", "Signal"), ("Test", "Always on")]
HEADLINES_BEGIN = "<!-- meridian-headlines:start -->"
HEADLINES_END = "<!-- meridian-headlines:end -->"


def fmt(value: object) -> str:
    if pd.isna(value):
        return "—"
    if isinstance(value, (pd.Timestamp, datetime)):
        return value.strftime("%Y-%m-%d")
    if isinstance(value, (float, np.floating)):
        return format(float(value), ".5g")
    return str(value).replace("|", "&#124;").replace("\n", " ")


def table(df: pd.DataFrame) -> str:
    def line(row: Iterable[object]) -> str:
        return "| " + " | ".join(map(fmt, row)) + " |"

    return "\n".join(
        [
            line(df.columns),
            line(["---"] * len(df.columns)),
            *(line(row) for row in df.itertuples(index=False, name=None)),
        ]
    )


def image(name: str, title: str) -> str:
    return f"![{title}](figures/{name}.png)"


def details(title: str, content: str) -> str:
    return f"<details>\n<summary>{title}</summary>\n\n{content}\n\n</details>"


def publish_headlines(cfg: Config, summary: str) -> None:
    path = cfg.root / "README.md"
    if not path.exists():
        return
    source = path.read_text()
    pattern = re.compile(re.escape(HEADLINES_BEGIN) + ".*?" + re.escape(HEADLINES_END), re.S)
    block = pattern.search(summary)
    if block:
        value = pattern.sub(lambda _: block[0], source, count=1)
        if value != source:
            path.write_text(value)


def validation(cfg: Config) -> tuple[list[dict], str]:
    folder = cfg.root / "data/validation"
    rows = []
    file = folder / "junit.xml"
    if file.exists():
        root = ET.parse(file).getroot()
        suite = root if root.tag == "testsuite" else root.find("testsuite")
        if suite is not None:
            seconds = float(suite.attrib["time"])
            failures = int(suite.attrib["errors"]) + int(suite.attrib["failures"])
            rows.append(
                {
                    "Measure": "Offline tests (s)",
                    "Actual": seconds,
                    "Target": "<60",
                    "Status": "Passed" if not failures and seconds < 60 else "Missed",
                }
            )
            msg = f"{suite.attrib['tests']} tests, {failures} failures or errors."
        else:
            msg = "Test timing unavailable."
    else:
        msg = "A local JUnit test record was unavailable for this run."
    file = folder / "coverage.json"
    if file.exists():
        files = json.loads(file.read_text())["files"]
        for package in ("macro", "curves", "rv", "events"):
            subset = [
                x["summary"] for k, x in files.items() if f"/{package}/" in "/" + k.replace("\\", "/")
            ]
            statements = sum(s["num_statements"] for s in subset)
            if statements:
                pct = 100 * sum(s["covered_lines"] for s in subset) / statements
                rows.append(
                    {
                        "Measure": package + " line coverage (%)",
                        "Actual": pct,
                        "Target": "≥85",
                        "Status": "Passed" if pct >= 85 else "Missed",
                    }
                )
    return rows, msg


def report(
    cfg: Config, stage_times: dict[str, float] | None = None, started: float | None = None
) -> Path:
    start_report = perf_counter()
    stamp = datetime.now(timezone.utc).date().isoformat()
    base = cfg.root / "reports"
    base.mkdir(exist_ok=True)
    destination = base / stamp
    cache = read_manifest(cfg.root / "data/raw")
    with tempfile.TemporaryDirectory(dir=base) as staging:
        out = Path(staging)
        figs = out / "figures"
        tables = out / "tables"
        figs.mkdir()
        tables.mkdir()

        def export(key: str) -> pd.DataFrame:
            df = load(cfg, key)
            df.to_csv(tables / (key + ".csv"), index=False, float_format="%.17g")
            return df

        def csv_link(key: str, title: str) -> str:
            return f"[{title}](tables/{key}.csv)"

        for c in ["uk", "us"]:
            country_figures(cfg, c, figs)
        votes = load(cfg, "mpc_meetings")
        compared = votes.rate_discrepancy_bp.dropna()
        chunks = [
            f"# Meridian rates research · {stamp}",
            "## 1. Data coverage",
            "Dates below refer to observations included by each loader. CBO potential output and natural-rate series include projections. Macro inputs use only dates available under the release-lag convention.",
            table(
                export("coverage").rename(
                    columns={
                        "source": "Source or series",
                        "first": "First",
                        "last": "Last",
                        "rows": "Rows",
                        "retrieved": "Retrieved",
                    }
                )
            ),
            f"The daily IADB Bank Rate matched the adopted rate on {int(compared.abs().lt(1e-6).sum())} of {len(compared)} comparable decision dates. The voting file contains {len(votes)} meetings through {votes.meeting_date.max():%Y-%m-%d}.",
            "## 2. Policy rules",
            "Each estimate uses a trailing calendar window. The one-month implied rate uses the previous window’s coefficients and macro inputs. Shading marks the configured effective-lower-bound band.",
        ]
        latest = []
        origin_count = {}
        for c in ["uk", "us"]:
            f = export("taylor_" + c).set_index("date").loc[cfg.start : cfg.end]
            origin_count[c] = len(f)
            estimate = f.dropna(subset=["rho"])
            if len(estimate):
                r = estimate.iloc[-1]
                latest.append(
                    {
                        "Country": c.upper(),
                        "Window end": r.name,
                        "n": r.n,
                        **{
                            k: f"{fmt(r[k])} ({fmt(r[k + '_se'])})"
                            for k in ("rho", "phi_pi", "phi_y", "r_star")
                        },
                    }
                )
            if len(f):
                r = f.iloc[-1]
                chunks.append(
                    f"**{c.upper()} · {r.name.date()}.** Actual {fmt(r.actual)}%, one-month implied {fmt(r.implied)}%, actual minus implied {fmt(r.rule_gap_bp)} bp. Fixed Taylor and balanced-approach benchmarks are {fmt(r.taylor)}% and {fmt(r.balanced)}%."
                )
            chunks += [
                image("rules_" + c, c.upper() + " policy rates"),
                image("coefficients_" + c, c.upper() + " rolling rule coefficients"),
            ]
        chunks += [
            "Latest structural estimates with HAC delta-method standard errors in parentheses.",
            table(pd.DataFrame(latest)) if latest else "No estimable windows.",
        ]
        chunks += [
            "## 3. Policy path and market pricing",
            "The gap is market minus rule in basis points. UK estimates use SONIA forwards. The US GSW Treasury-forward proxy includes a term premium. Forecast regressions use a subsequent change in the same-tenor spot rate with overlapping-horizon HAC errors. VAR and random-walk RMSE columns are in percentage points.",
        ]
        gap_head = []
        for c in ["uk", "us"]:
            path = export("path_" + c)
            d = path[(path.months == 12) & path.gap_bp.notna()]
            if len(d):
                r = d.iloc[-1]
                gap_head.append(f"{c.upper()} {r.gap_bp:+.1f} bp ({r.date:%Y-%m-%d})")
            chunks += [
                f"### {c.upper()}",
                f"Of {origin_count[c]} completed policy months, {int(path.months.eq(12).sum())} produced a twelve-month rule forecast and {len(d)} also had a market quote.",
                image("gap_" + c, "Twelve-month market minus rule"),
                table(export("forecast_reg_" + c)),
                csv_link("path_" + c, "All monthly forecasts and realised forecast errors"),
            ]
        chunks += [
            "## 4. Daily curve fits",
            "RMSE is cross-sectional and measured in basis points. Each UK fit uses the observed maturities on the configured grid. The published gilt workbooks through 2015 end at 25 years.",
        ]
        fit_summary = []
        flagged = []
        for c in ["uk", "us"]:
            p = export("nss_params_" + c)
            n = int((p.rmse_bp > cfg.curves.flag_rmse_bp).sum())
            flagged.append(f"{c.upper()} {n} of {len(p):,}")
            fit_summary.append(
                {
                    "Country": c.upper(),
                    "Days": len(p),
                    "Median RMSE (bp)": p.rmse_bp.median(),
                    "95th percentile (bp)": p.rmse_bp.quantile(0.95),
                    "Maximum (bp)": p.rmse_bp.max(),
                    "Flagged days": n,
                }
            )
            chunks += [
                image("nss_" + c, c.upper() + " curve fit errors"),
                csv_link("nss_params_" + c, f"{c.upper()} daily parameters, fit errors and flags"),
            ]
            if c == "uk":
                chunks += [
                    details(
                        "Ten largest UK daily fit errors",
                        table(
                            p.nlargest(10, "rmse_bp")[
                                ["date", "rmse_bp", "n_points", "lambda1", "lambda2"]
                            ]
                        ),
                    )
                ]
        chunks.append(table(pd.DataFrame(fit_summary)))
        gsw = export("gsw_validation").iloc[0]
        chunks += [
            f"Across {int(gsw.observations):,} US date–tenor pairs at 2–30 years, the absolute error against the published GSW parameter curve has median **{fmt(gsw.median_bp)} bp** and 99th percentile **{fmt(gsw.p99_bp)} bp**. Re-evaluating the published parameters against the Fed’s rounded yield columns gives median absolute difference {fmt(gsw.published_rounding_median_bp)} bp."
        ]
        chunks += [
            "## 5. Principal components",
            "The reference table uses the full complete-case sample and is in-sample. Rolling portfolios use loadings estimated through the previous close. Loadings have unit Euclidean norm.",
        ]
        for c in ["uk", "us"]:
            chunks += [
                f"### {c.upper()}",
                table(export("pca_ref_" + c)),
                image("pca_" + c, "Latest factor loadings"),
                image("fly_" + c, "PCA-hedged butterfly level"),
            ]
        chunks += [
            "## 6. Relative-value backtests",
            f"The test period starts on {(cfg.train_end + pd.Timedelta(days=1)).date()}. An em dash marks an unavailable estimate. P&L is in bp per unit of receive DV01. Costs include entries, exits and liquidation. Positive-day fractions condition on an open position. The random percentile compares net Sharpe with {cfg.rv.random_draws:,} matched-entry draws.",
            "The specified fly buys belly DV01 at a low weighted yield level. For fixed weights its yield-move P&L is minus the change in that level, so a rebound after this entry loses money.",
        ]
        bt = export("backtest_metrics")
        headline_bt = bt[(bt.portfolio == "Signal") & (bt.period == "Test")][
            ["country", "strategy", "days", "trades", "annual_mean", "sharpe", "random_pct"]
        ]
        chunks += ["### Test-period results", table(headline_bt)]
        export("equity")
        chunks.append(
            csv_link("equity", "Daily held DV01 by tenor, P&L attribution and always-on returns")
        )
        for c in ["uk", "us"]:
            chunks += [image("equity_" + c, c.upper() + " out-of-sample cumulative P&L")]
            for strat, g in bt[bt.country == c.upper()].groupby("strategy", sort=False):
                records = []
                indexed = g.set_index(["period", "portfolio"])
                for k, label in METRICS.items():
                    records.append(
                        {
                            "Metric": label,
                            **{
                                f"{phase} · {pf}": indexed.loc[(phase, pf), k]
                                for phase, pf in PORTFOLIOS
                            },
                        }
                    )
                chunks += [details(c.upper() + " · " + strat, table(pd.DataFrame(records)))]
        for key, title, dimension in [
            ("cost_sensitivity", "Transaction costs", "cost_multiple"),
            ("subperiods", "Calendar subperiods", "subperiod"),
        ]:
            t = export(key)
            chunks += [
                details(
                    title,
                    table(
                        t[
                            [
                                "country",
                                "strategy",
                                "period",
                                dimension,
                                "days",
                                "trades",
                                "annual_mean",
                                "vol",
                                "sharpe",
                                "max_dd",
                                "costs",
                            ]
                        ]
                    ),
                ),
                csv_link(key, title + " with all metrics and P&L components"),
            ]
        chunks += [
            "## 7. MPC vote splits",
            "The signed split counts members preferring a higher policy rate minus members preferring a lower one. A positive coefficient measures a higher same-day SONIA move per additional net hawkish vote, conditional on the 1-month OIS move. Daily closes also reflect the statement, forecasts and other news. The joint-release sample starts on 6 August 2015.",
        ]
        coefficients = export("event_coefficients")
        main = coefficients[
            (coefficients["sample"] == "Joint-release period")
            & (coefficients.specification == "split")
            & (coefficients.term == "split")
        ]
        chunks += [
            table(
                main[["months", "n", "coefficient", "se", "p"]].rename(
                    columns={
                        "months": "Tenor (months)",
                        "n": "Meetings",
                        "coefficient": "bp per net vote",
                        "se": "HC1 SE (bp)",
                        "p": "Two-sided p",
                    }
                )
            ),
            details(
                "All reaction coefficients, member splits and robustness samples", table(coefficients)
            ),
            "### Next meeting",
            "Both ordered-probit models are calibrated on an expanding window and scored on exactly the same subsequent decisions. The market predictor uses the last OIS close before the next announcement. This is a forecast at that later close. The unadjusted quote provides only an expected move, so the signed probability proxy assumes a 25 bp cut or hike versus a hold. Log loss and the three-class Brier score favour lower values.",
        ]
        scores = export("event_scores")
        chunks += [
            table(scores),
            csv_link("event_predictions", "Paired meeting-level probabilities and losses"),
            csv_link(
                "event_panel", "Meeting dates, individual votes, curve moves and market predictors"
            ),
        ]
        export("event_predictions")
        export("event_panel")
        event_12 = main.loc[main.months == 12].iloc[0] if (main.months == 12).any() else None
        pair = scores[scores["sample"] == "Joint-release period"].set_index("model")
        headlines = []
        if event_12 is not None and pd.notna(event_12.coefficient):
            headlines.append(
                f"Across {int(event_12.n)} joint-release MPC meetings, one additional net hawkish vote was associated with **{event_12.coefficient:+.2f} bp** in the one-year SONIA yield after controlling for the one-month move (HC1 SE {event_12.se:.2f} bp)."
            )
        if len(pair) and pair.n.min() > 0:
            headlines.append(
                f"Across {int(pair.n.min())} paired next-meeting forecasts, mean log loss was **{pair.loc['OIS alone', 'log_loss']:.3f}** with OIS alone and **{pair.loc['OIS + split', 'log_loss']:.3f}** with OIS plus the split. Corresponding Brier scores were {pair.loc['OIS alone', 'brier']:.3f} and {pair.loc['OIS + split', 'brier']:.3f}."
            )
        if gap_head:
            headlines.append(
                "Latest 12-month market-minus-rule gaps were "
                + ", ".join(gap_head)
                + ". The US figure uses the Treasury-forward proxy."
            )
        primary = headline_bt[headline_bt.country == "UK"].set_index("strategy").sharpe
        fly = primary.get("50-50 fly", np.nan)
        slope = primary.get("Policy steepener/flattener", np.nan)
        if np.isfinite(fly) and np.isfinite(slope):
            headlines.append(
                f"In the UK test period, net Sharpe was **{fly:.2f}** for the fixed 2s5s10s butterfly and **{slope:.2f}** for the policy-gap steepener/flattener."
            )
        chunks += [
            "## 8. Limitations and checks",
            "- The macro series and fitted curves come from revised data. Release lags approximate what was available at each month end. Historical data vintages and executable bid–ask quotes would be needed to demonstrate real-time performance.",
            "- Constant-maturity legs approximate par-bond carry using zero yields. BoE curve publication follows the market close. GSW is a staff research product with its own publication delay. The market-close convention abstracts from those delays.",
            "- Treasury forward rates contain a term premium. The sub-year US inputs extrapolate the published GSW parameter curve. UK SONIA can also differ from Bank Rate and embody risk premia.",
            "- UK archive maturities reach 25 years through 2015. SOFR starts in April 2018. Each portfolio’s day count shows its available history. A zero-day training period yields no performance estimate.",
            "- Simultaneous announcements prevent causal attribution to votes alone. Before August 2015, votes were typically published later. Decision-day regressions covering that period are historical checks. The OIS archive starts in 2009 and has zero pre-2008 meeting observations.",
            "- A one-month OIS quote cannot identify three decision probabilities on its own. The forecast uses a fixed move-size assumption and ordered-probit calibration. Emergency meeting dates may have been unknown at the preceding close. The scheduled-only row excludes them.",
            "- Structural Taylor coefficients become poorly identified when rate smoothing approaches one. Unconstrained parameters and negative or unusually large rule forecasts remain in the results.",
            f"- Daily fit RMSE exceeded {cfg.curves.flag_rmse_bp:g} bp on "
            + ", ".join(flagged)
            + " dates.",
            "### Acceptance benchmarks",
        ]
        timing = load(cfg, "curve_times")
        uk_times = timing[timing.country == "uk"].set_index("stage").seconds

        def check(label: str, value: float, bound: float) -> dict[str, object]:
            return {
                "Measure": label,
                "Actual": value,
                "Target": "<" + str(bound),
                "Status": "Passed" if value < bound else "Missed",
            }

        checks = [
            check("UK NSS (s)", uk_times.NSS, 60),
            check("UK rolling PCA (s)", uk_times.PCA, 30),
            check("UK median fit RMSE (bp)", fit_summary[0]["Median RMSE (bp)"], 3),
            check("US median absolute error (bp)", gsw.median_bp, 1),
            check("US 99th-percentile error (bp)", gsw.p99_bp, 3),
        ]
        verified, msg = validation(cfg)
        checks += verified
        timing_file = cfg.root / "data/processed/run_times.json"
        times = stage_times.copy() if stage_times is not None else {}
        if started is not None:
            times["report"] = perf_counter() - start_report
            times["all"] = perf_counter() - started
            timing_file.write_text(json.dumps(times, indent=2) + "\n")
        elif timing_file.exists():
            times = json.loads(timing_file.read_text())
        if "all" in times:
            checks.append(check("Cached pipeline (s)", times["all"], 600))
        chunks += [
            table(pd.DataFrame(checks)),
            msg,
            table(pd.DataFrame([{"Stage": k, "Seconds": v} for k, v in times.items()]))
            if times
            else "A complete pipeline timing is unavailable.",
            "Full-precision machine-readable tables accompany this report. The input manifest records retrieval times, source URLs and SHA-256 hashes.",
            "[Run settings](default.yaml) · [Source manifest](manifest.json) · [Model definitions](METHODS.md) · [Source notes](DATA_NOTES.md)",
        ]
        chunks[1:1] = [HEADLINES_BEGIN, *headlines, HEADLINES_END]
        summary = "\n\n".join(chunks) + "\n"
        (out / "summary.md").write_text(summary)
        (out / "manifest.json").write_text(json.dumps(cache, indent=2) + "\n")
        settings = yaml.safe_load(cfg.source_file.read_text())
        settings["end"] = cfg.end.date().isoformat()
        (out / "default.yaml").write_text(yaml.safe_dump(settings, sort_keys=False, allow_unicode=True))
        shutil.copyfile(cfg.config_dir / "mpc_members.yaml", out / "mpc_members.yaml")
        for name in ["METHODS.md", "DATA_NOTES.md"]:
            doc = resource_path(cfg.root, f"docs/{name}")
            shutil.copyfile(doc, out / name)
        # Publish the summary last, after every file it names is available.
        destination.mkdir(exist_ok=True)
        for p in sorted(out.rglob("*"), key=lambda q: q.name == "summary.md"):
            if p.is_file():
                dest = destination / p.relative_to(out)
                dest.parent.mkdir(parents=True, exist_ok=True)
                os.replace(p, dest)
        latest = base / "latest"
        latest.mkdir(exist_ok=True)
        linked = re.sub(r"\]\((?!https?://)([^)]+)\)", lambda m: f"](../{stamp}/{m[1]})", summary)
        temp = latest / "summary.tmp"
        temp.write_text(linked)
        os.replace(temp, latest / "summary.md")
        publish_headlines(cfg, summary)
    return destination / "summary.md"
