# Meridian — Monetary Policy & Rates Relative-Value Engine

Implementation spec for Codex. Build exactly what is described here; where this spec says "verify", check against the live source and record what you found in `docs/DATA_NOTES.md` rather than guessing.

---

## 0. Objective

Meridian is a Python research engine that links **central-bank policy** to **tradeable rates views**, for the UK (primary) and the US (secondary). It answers four questions, each a module:

1. **Policy rule (macro/):** What policy rate do estimated reaction functions (Taylor rules with interest-rate smoothing) imply for the Bank of England and the Fed, and how far is the actual policy rate from that?
2. **Policy path vs market (macro/policy_path):** How does the rule-implied path over the next 1–24 months compare with the path priced in the OIS curve (SONIA for the UK; a documented proxy for the US)? The difference is the **policy gap**.
3. **Curve RV (curves/, rv/):** Fit daily Nelson–Siegel–Svensson curves, extract PCA factors, and backtest PCA-hedged butterflies (2s5s10s) and policy-gap-conditioned steepeners/flatteners, with carry, roll-down and transaction costs.
4. **MPC vote-split event study (events/):** Do dissents in Bank of England MPC votes move the SONIA curve beyond the decision itself, and do they predict the next decision better than market pricing?

Non-goals: no live trading, no paid data, no web UI, no deep learning. Everything must run end-to-end from public data on a laptop.

**Honesty rule (hard requirement):** every result reported by the pipeline — including null and negative results — goes into the generated report unchanged. Never tune parameters on the full sample and then report the full-sample result as out-of-sample.

---

## 1. Tech stack

- Python 3.11+
- Core: `numpy`, `pandas`, `scipy`, `statsmodels`, `matplotlib`, `requests`, `openpyxl`, `pyarrow` (Parquet cache), `pyyaml`
- Dev: `pytest`, `pytest-cov`, `ruff`, `mypy` (strict on `src/meridian/curves` and `src/meridian/rv`)
- Packaging: `pyproject.toml` (hatchling or setuptools), installable with `pip install -e .[dev]`
- CLI: `argparse` (no Typer/Click — keep dependencies small)
- No notebooks in the core pipeline. One optional `notebooks/explore.ipynb` may exist but nothing depends on it.

---

## 2. Repository layout

```
meridian/
├── pyproject.toml
├── README.md                 # what it does, how to run, headline results (auto-inserted from report)
├── SPEC.md                   # this file
├── config/
│   └── default.yaml          # all parameters: dates, windows, thresholds, costs, URLs
├── docs/
│   ├── DATA_NOTES.md         # every source, URL, series code, quirks found, verification date
│   └── METHODS.md            # the maths below, kept in sync with code
├── data/                     # gitignored
│   ├── raw/                  # untouched downloads
│   └── processed/            # cleaned Parquet
├── reports/                  # gitignored except reports/latest/summary.md
├── src/meridian/
│   ├── __init__.py
│   ├── config.py             # load + validate YAML into frozen dataclasses
│   ├── cli.py                # `meridian fetch|build|taylor|path|curves|backtest|events|report|all`
│   ├── data/
│   │   ├── cache.py          # download-once cache with checksum + timestamp
│   │   ├── boe.py            # Bank Rate, SONIA, yield-curve zips, MPC votes
│   │   ├── ons.py            # UK CPI, unemployment, GDP
│   │   ├── fred.py           # US series
│   │   ├── fed_gsw.py        # Gürkaynak–Sack–Wright fitted US curve
│   │   └── schemas.py        # column/dtype/range checks for every processed table
│   ├── macro/
│   │   ├── gaps.py           # output/unemployment gaps
│   │   ├── taylor.py         # rule estimation, rolling windows, implied rate
│   │   └── policy_path.py    # rule-implied path, OIS-implied path, policy gap
│   ├── curves/
│   │   ├── nss.py            # NSS model, fitting, evaluation
│   │   ├── pca.py            # rolling PCA on yield changes
│   │   └── carry.py          # carry + roll-down
│   ├── rv/
│   │   ├── structures.py     # flies, steepeners, DV01/PCA weights
│   │   ├── signals.py        # z-score mean reversion, policy-gap signals
│   │   ├── costs.py          # transaction cost model
│   │   └── backtest.py       # walk-forward engine + metrics
│   ├── events/
│   │   ├── mpc_votes.py      # parse votes, build dissent features
│   │   └── event_study.py    # regressions + predictive models
│   └── report/
│       ├── figures.py
│       └── build.py          # writes reports/<date>/summary.md + figures
└── tests/
    ├── conftest.py           # synthetic fixtures; NO network in tests
    ├── fixtures/             # small frozen samples of each real source (for parser tests)
    ├── test_schemas.py
    ├── test_taylor.py
    ├── test_policy_path.py
    ├── test_nss.py
    ├── test_pca.py
    ├── test_carry.py
    ├── test_structures.py
    ├── test_backtest.py
    ├── test_no_lookahead.py
    └── test_events.py
```

---

## 3. Data

All downloads go through `cache.py`: store the raw file in `data/raw/<source>/<name>_<YYYYMMDD>.<ext>`, record URL, timestamp and SHA-256 in `data/raw/manifest.json`, and never re-download unless `--refresh` is passed. All URLs live in `config/default.yaml`, not in code. If a download fails, print the exact URL and tell the user to place the file manually in `data/raw/<source>/` — the loader must accept a manually placed file.

**Verify every URL and series code on first run** and record the result in `docs/DATA_NOTES.md`. Codes below are believed correct but must be checked.

### 3.1 UK

| Data | Source | Identifier / notes | Freq |
|---|---|---|---|
| Bank Rate | BoE Interactive Statistical Database (IADB) | `IUDBEDR` | daily |
| SONIA | BoE IADB | `IUDSOIA` | daily |
| Nominal gilt curve (spot, forward) | BoE "Yield curves" statistics page | daily nominal zip; Excel with several sheets (e.g. spot curve, forward curve, short-end sheets). Maturities in half-years up to 40y (verify) | daily |
| OIS (SONIA) curve | Same page | daily OIS zip; short end at monthly maturities (verify) | daily |
| Inflation-implied curve (optional) | Same page | for breakevens | daily |
| CPI annual rate | ONS | `D7G7` in dataset `MM23` | monthly |
| Unemployment rate (16+) | ONS | `MGSX` in dataset `LMS` | monthly |
| Real GDP | ONS | `ABMI` (chained volume) | quarterly |
| MPC votes | BoE "Monetary Policy Committee voting history" spreadsheet | one row per meeting, one column per member, vote recorded as a rate (verify format) | per meeting |
| MPC meeting dates | derive from the voting spreadsheet; cross-check with BoE announcement dates | | |

ONS: the old `api.ons.gov.uk/timeseries/...` endpoint may be retired. Implement the CSV "generator" download (`https://www.ons.gov.uk/generator?format=csv&uri=/<path-to-timeseries>`) with the manual-file fallback. Parse the ONS CSV header block (metadata rows before the data) robustly.

BoE yield-curve Excel parsing is the hardest loader. Requirements:
- Read every relevant sheet; the header row with maturities is not row 0 — detect it.
- Output long format: `date, maturity_years, curve ('nominal_spot'|'nominal_fwd'|'ois_spot'|'ois_fwd'), rate_pct`.
- Concatenate the archive files and the current-month file, drop duplicates (prefer latest download), sort.
- Schema check: rates in [-2, 20] %, maturities in (0, 40], no duplicate (date, maturity, curve).

### 3.2 US

| Data | Source | Identifier |
|---|---|---|
| Fed funds target range | FRED | `DFEDTARU`, `DFEDTARL` (post-2008), `DFEDTAR` (pre-2008) |
| Effective fed funds | FRED | `DFF` |
| SOFR | FRED | `SOFR` |
| Core PCE | FRED | `PCEPILFE` (compute y/y) |
| Headline CPI | FRED | `CPIAUCSL` |
| Unemployment | FRED | `UNRATE` |
| Natural rate of unemployment | FRED (CBO) | `NROU` |
| Real GDP / potential | FRED | `GDPC1`, `GDPPOT` |
| Treasury constant-maturity yields | FRED | `DGS3MO, DGS6MO, DGS1, DGS2, DGS3, DGS5, DGS7, DGS10, DGS20, DGS30` |
| Fitted Treasury curve | Federal Reserve, Gürkaynak–Sack–Wright `feds200628.csv` | columns `BETA0..BETA3, TAU1, TAU2, SVENY01..SVENY30` |
| Shadow rate (optional) | Atlanta Fed, Wu–Xia shadow federal funds rate | for effective-lower-bound periods |

Use the FRED CSV endpoint (`https://fred.stlouisfed.org/graph/fredgraph.csv?id=<SERIES>`), which needs no API key. If an API key is present in env `FRED_API_KEY`, the JSON API may be used instead; never commit keys.

**US market-implied path:** free US OIS data is not available. Use this proxy and label it as one everywhere: forward rates bootstrapped from GSW zero-coupon yields at 3-month steps out to 2 years. These include a term premium, so the US policy gap is biased; report that in `METHODS.md` and in every US chart caption.

### 3.3 Processed tables (Parquet, validated by `schemas.py`)

- `macro_uk_monthly`, `macro_us_monthly`: date (month end), policy_rate, inflation, core_inflation (US), unemployment, u_star, gap
- `curve_uk_daily`, `curve_us_daily`: long format as above
- `ois_uk_daily`: long format
- `mpc_meetings`: meeting_date, decision_bp, bank_rate_after, votes_for_hold, votes_for_cut, votes_for_hike, per-member votes (wide), n_members
- `nss_params_<ccy>`: date, beta0..beta3, lambda1, lambda2, rmse_bp, n_points

---

## 4. Methods

### 4.1 Gaps (`macro/gaps.py`)

- **US:** unemployment gap `u_t − u*_t` with `u*` = CBO `NROU` (interpolated to monthly). Output gap `y_t = 100·(GDPC1 − GDPPOT)/GDPPOT`, interpolated to monthly with forward fill only (no look-ahead).
- **UK:** no free official potential-output series. Two options, both implemented, selected in config:
  - `okun`: `y_t = −κ (u_t − u*_t)` with κ = 2 (configurable), `u*` from a **one-sided** HP filter (λ = 129,600 monthly) on unemployment. One-sided means at time t only data up to t is used.
  - `hp_gdp`: one-sided HP filter on log real GDP.
- Never use a two-sided HP filter in any series that feeds a backtest. A test enforces this (§6).

### 4.2 Taylor rule with smoothing (`macro/taylor.py`)

Target rate:

  i*_t = r* + π_t + φ_π (π_t − π*) + φ_y y_t

Smoothed rule:

  i_t = ρ i_{t−1} + (1 − ρ) i*_t + ε_t

Estimate the reduced form by OLS (HAC/Newey–West standard errors, 6 lags for monthly data):

  i_t = c + ρ i_{t−1} + b_π π_t + b_y y_t + ε_t

and recover structural parameters: `φ_π = b_π/(1−ρ) − 1`, `φ_y = b_y/(1−ρ)`, `r* = c/(1−ρ) − π*(−φ_π)` (rearrange carefully, unit-test it), with π* = 2. Report delta-method standard errors for the recovered parameters.

Outputs:
1. **Fixed-coefficient benchmark rules** (no estimation): Taylor (1993) φ_π = 0.5, φ_y = 0.5, r* = 0.5% (configurable); and a "balanced-approach" rule with φ_y = 1.0.
2. **Rolling estimated rule:** windows of 120 months (configurable), stepping monthly. For each window end T, estimate on [T−119, T] only. The implied rate at T uses coefficients from the window ending at T−1 (strictly out of sample).
3. **Rule gap:** `actual_t − implied_t` in bp.

**Effective lower bound:** periods where the policy rate is within 25bp of its floor make OLS meaningless. Config option `elb_handling`: `exclude` (drop those months from estimation, default) or `shadow` (US only: replace with Wu–Xia shadow rate). Rule-implied rates may go negative; report them, do not clip, and annotate ELB periods on charts.

### 4.3 Policy path vs market (`macro/policy_path.py`)

**Rule-implied path** for horizons h = 1..24 months:
- Forecast π and y with a simple, transparent model: a VAR(2) on (π, y) estimated on the same rolling window (statsmodels `VAR`). Include a naive random-walk forecast as a benchmark and report forecast RMSE for both.
- Iterate the smoothed rule forward: `î_{T+h} = ρ î_{T+h−1} + (1−ρ) i*(π̂_{T+h}, ŷ_{T+h})`, starting from the actual i_T.

**Market-implied path (UK):** from the SONIA OIS curve on date T, compute instantaneous forward rates at T+h months (use the BoE forward sheet directly if available; otherwise bootstrap from spot: `f(t1,t2) = (z2·t2 − z1·t1)/(t2 − t1)` with continuous compounding, documenting the convention).

**Policy gap:** `G_T(h) = market_T(h) − rule_T(h)` in bp, for h ∈ {3, 6, 12, 24}. Positive means the market prices more tightening than the rule implies.

Diagnostics:
- Plot G(12) over time, UK and US.
- Test whether G_T(h) predicts subsequent changes in the h-month OIS rate (forecast regression `Δ ois_{T→T+h}(short) = a + b·G_T(h) + e`, Newey–West with h−1 lags). Report b, t-stat and R² with no editorialising.

### 4.4 Nelson–Siegel–Svensson (`curves/nss.py`)

  y(τ) = β0 + β1·L1(τ, λ1) + β2·[L1(τ, λ1) − e^{−τ/λ1}] + β3·[L1(τ, λ2) − e^{−τ/λ2}],  L1(τ, λ) = (1 − e^{−τ/λ})/(τ/λ)

Fitting per date:
- Profile likelihood: for fixed (λ1, λ2) the betas are linear → solve by least squares. Optimise (λ1, λ2) over a coarse grid (λ1 ∈ [0.25, 5], λ2 ∈ [5, 30], λ2 > λ1 + 0.5 to avoid collinearity), then refine with `scipy.optimize.minimize` (L-BFGS-B, bounds).
- Warm start from the previous day's λ values; fall back to the grid if RMSE worsens by >50%.
- Fit to spot yields at maturities 0.5y..30y (UK) on the configured grid; equal weights, or 1/duration weights (config).
- Store per-date RMSE in bp. Flag dates with RMSE > 5bp.

Validation:
- **US:** compute yields from the published GSW parameters, fit our NSS to those yields, and require median absolute error vs GSW-implied yields < 1bp across 2–30y. This verifies the fitter against a published benchmark.
- **UK:** the BoE curve is already a smoothed spline, so NSS here is a compression to 6 interpretable parameters. Report median RMSE (target < 3bp) and show the worst 10 days.

### 4.5 PCA (`curves/pca.py`)

- Input: daily changes in spot yields at fixed maturities (UK: 1, 2, 3, 5, 7, 10, 15, 20, 30y; US: 1, 2, 3, 5, 7, 10, 20, 30y).
- Rolling window of 504 trading days (config). At date T use only changes up to T−1.
- Return loadings (sign-normalised: PC1 positive at 10y; PC2 positive at 30y minus 2y; PC3 positive at 5y), explained variance, and factor scores.
- Report the full-sample explained-variance table for reference only, labelled as in-sample.

### 4.6 Structures and weights (`rv/structures.py`)

Work in **yield space with DV01 weights**: a position is a vector w of DV01 exposures (£ or $ per bp) at each maturity; P&L from yield moves is `−Σ w_i Δy_i` (bp). This avoids needing individual bond prices. State this simplification in METHODS.md: these are constant-maturity points, not tradeable bonds; real implementation would use the nearest bonds or swaps.

- **2s5s10s butterfly, 50/50:** w = (−0.5, +1, −0.5) in DV01 at (2y, 5y, 10y). Long the belly = receive 5y.
- **2s5s10s butterfly, PCA-hedged:** w_5 = 1, solve w_2, w_10 so that w·ℓ1 = 0 and w·ℓ2 = 0, where ℓk are the PCA loadings at (2, 5, 10) from the window ending T−1. Exposure is then (approximately) PC3 only.
- **2s10s steepener:** w = (+1 at 2y, −1 at 10y) DV01-neutral; optionally PC1-neutral.

### 4.7 Carry and roll-down (`curves/carry.py`)

For holding period Δ (1 month default), approximating each point as a par bond held at constant maturity:

- **Roll-down (bp):** `RD_i = y(τ_i) − y(τ_i − Δ)` from today's curve (the yield falls as the bond ages down a positively sloped curve). P&L contribution = `w_i · RD_i`.
- **Carry (bp of yield, per DV01):** `C_i = (y(τ_i) − r_fund)·Δ / D_i`, where r_fund = SONIA (UK) or SOFR (US) and D_i = modified duration of a par bond at τ_i. P&L contribution = `w_i · C_i` (in bp-equivalent).
- Total expected carry+roll for a structure = Σ w_i (RD_i + C_i). Unit-test against a hand-worked example on a flat curve (carry+roll ≈ funding spread only) and on a linear curve.

### 4.8 Signals (`rv/signals.py`)

1. **Fly mean reversion:** the fly level `F_T = w·y_T` (w from §4.6). z-score `z_T = (F_T − mean)/std` over a trailing 252-day window ending T−1. Enter receive-belly when z ≤ −2, pay-belly when z ≥ +2, exit when |z| ≤ 0.5 or after 60 trading days (stop rule). One position at a time; size 1 unit DV01 on the belly.
2. **Carry-filtered fly:** as 1, but only enter if expected carry+roll over the next month has the same sign as the trade.
3. **Policy-gap curve trade (monthly):** if the 12-month policy gap G(12) > +X bp (market priced more hawkish than the rule), enter a 2s10s steepener (bet the front end rallies relative to the long end); if G(12) < −X, enter a flattener. X = 25bp default. Hold 1 month, re-evaluate monthly.
4. **Baselines for every signal:** always-on structure; random entry with the same number of trades and holding period (1,000 draws → report percentile of the strategy's Sharpe within the random distribution).

### 4.9 Backtest (`rv/backtest.py`, `rv/costs.py`)

- Daily P&L in bp of DV01 units: `pnl_t = −w_{t−1}·Δy_t + carry_roll_accrual_t − costs_t`. Positions are decided with data up to t−1 and held over [t−1, t].
- Costs: per-leg cost in bp of yield charged on entry and exit, per maturity bucket (default UK gilts: 0.2bp ≤10y, 0.4bp >10y; US Treasuries: 0.1bp / 0.2bp — configurable). Run a cost sensitivity at 0×, 1×, 2×, 4×.
- **Walk-forward:** every parameter chosen in any way (thresholds, windows) must be fixed in config before the run, or chosen on a training period (default: start → 2014-12-31) and evaluated untouched on the test period (2015-01-01 → end). Report train and test separately; test results are the headline.
- Metrics: annualised mean P&L (bp), volatility, Sharpe (bp P&L / bp vol, √252), hit rate, average holding period, number of trades, max drawdown (bp), Calmar, turnover, P&L attributed to (yield moves, carry, roll, costs).
- Subperiods: pre-2020, 2020–21 (pandemic QE), 2022–23 (hiking cycle), 2024–end.

### 4.10 MPC vote-split event study (`events/`)

Features per meeting m:
- `surprise_m`: change in the 1-month SONIA OIS rate from the close the day before to the close on decision day (bp). Proxy for the decision surprise; daily data cannot separate vote from decision since they are released together — state this.
- `dissent_dovish_m`, `dissent_hawkish_m`: number of members voting for a lower / higher rate than the decision.
- `split_m = dissent_hawkish − dissent_dovish`.
- Member type (internal vs external), if derivable from a hand-maintained `config/mpc_members.yaml` (name → internal/external, term dates). Mark this file as manually curated with sources.

Models:
1. **Curve reaction:** `Δ ois_m(h) = a + b·surprise_m + c·split_m + e` for h ∈ {6m, 12m, 24m}, OLS with robust SE. Coefficient c is the result: does the vote split move the curve beyond the decision surprise?
2. **Prediction:** ordered probit of the next meeting's decision (cut/hold/hike) on `split_m`, plus the market-implied probability from the OIS curve on the day before the next meeting. Compare log-loss and Brier score: OIS alone vs OIS + split. Evaluate with expanding-window out-of-sample predictions only.
3. **Robustness:** exclude meetings with unscheduled or emergency decisions (e.g. March 2020); split pre-/post-2008; with and without meetings where Bank Rate was at its floor.

Report the coefficients, standard errors, sample size and out-of-sample scores whatever they show.

---

## 5. CLI and outputs

```
meridian fetch [--refresh]      # download/cache all sources
meridian build                  # raw → processed Parquet + schema checks
meridian taylor                 # §4.1–4.2
meridian path                   # §4.3
meridian curves                 # §4.4–4.5
meridian backtest               # §4.6–4.9
meridian events                 # §4.10
meridian report                 # reports/<YYYY-MM-DD>/summary.md + figures/
meridian all                    # everything in order
```

`summary.md` must contain, in this order:
1. Data coverage table (source, first date, last date, rows, retrieval date).
2. Taylor rule: recovered parameters per rolling window (chart) + latest values with SEs; actual vs implied chart for UK and US with ELB shading.
3. Policy gap: G(12) chart; forecast-regression table.
4. NSS fit quality: RMSE distribution; US validation against GSW.
5. PCA: explained variance; loadings plot.
6. Backtests: one table per strategy (train vs test, all metrics), cost sensitivity, subperiods, random-baseline percentile, equity curves.
7. Event study: tables for models 1–3.
8. "Limitations" section, generated from a fixed list plus any flagged data issues (RMSE > 5bp days, missing data, proxy US path).

Figures: matplotlib, one figure per file, PNG at 150 dpi, axis labels with units, source line under every chart.

---

## 6. Tests (pytest, no network)

Unit tests use synthetic data from `conftest.py`. Parser tests use small frozen extracts in `tests/fixtures/`.

| Test | What it proves |
|---|---|
| `test_taylor.py::test_recovers_known_parameters` | Simulate 600 months from a smoothed rule with ρ=0.85, φ_π=0.5, φ_y=0.5, r*=1, σ=10bp; estimates within 2 SE of truth; structural-parameter recovery algebra round-trips exactly. |
| `test_taylor.py::test_rolling_is_out_of_sample` | Implied rate at T unchanged when data after T−1 is altered. |
| `test_policy_path.py::test_forward_bootstrap` | Forward rates from a known zero curve match analytic values to 1e-10. |
| `test_nss.py::test_recovers_parameters` | Generate yields from known NSS params + 0.5bp noise; fitted yields within 1bp; λs within 10%. |
| `test_nss.py::test_handles_flat_curve` | Flat curve fits without error; β1=β2=β3≈0. |
| `test_pca.py::test_sign_convention` | Loadings signs follow §4.5 after random sign flips of input. |
| `test_structures.py::test_pca_fly_neutral` | PCA-hedged fly weights have w·ℓ1 = w·ℓ2 = 0 to 1e-10; P&L ≈ 0 under pure PC1 or PC2 shocks. |
| `test_carry.py::test_flat_and_linear_curves` | Hand-worked examples match to 1e-8. |
| `test_backtest.py::test_deterministic_pnl` | Known yield path + known positions → exact P&L, costs, trade count. |
| `test_backtest.py::test_costs_reduce_pnl_monotonically` | P&L decreasing in cost multiplier. |
| `test_no_lookahead.py` | For every signal: perturb all data after date T; all positions and signals up to and including T unchanged. Also asserts no two-sided filter is used in backtest inputs. |
| `test_events.py::test_dissent_counting` | Fixture meetings → correct dovish/hawkish counts, including unanimous and 5–4 cases. |
| `test_events.py::test_planted_effect` | Synthetic data with a known c → regression recovers it. |
| `test_schemas.py` | Each processed table passes its schema; a corrupted fixture fails loudly. |

Coverage target: ≥ 85% on `macro/`, `curves/`, `rv/`, `events/`. CI: GitHub Actions running `ruff check`, `mypy`, `pytest --cov` on push.

---

## 7. Benchmarks and acceptance thresholds

| Item | Threshold |
|---|---|
| NSS fit, UK daily curves 2000–present | < 60 s total on a laptop (warm-started); median RMSE < 3bp |
| NSS vs GSW (US validation) | median abs error < 1bp, 99th percentile < 3bp, 2–30y |
| Full `meridian all` from cached raw data | < 10 min |
| Rolling PCA, UK, full sample | < 30 s |
| Test suite | < 60 s, no network |

Record actual timings in `reports/<date>/summary.md`.

---

## 8. Milestones (build in this order; each ends with passing tests and a commit)

**M1 — Minimum version (one evening):**
- Loaders: BoE Bank Rate, SONIA, nominal and OIS curves; ONS CPI and unemployment.
- Fixed-coefficient Taylor rule for the UK (§4.2 output 1) vs actual Bank Rate chart.
- Rolling PCA on UK spot curve + PCA-hedged 2s5s10s fly level chart.
- Tests: taylor (recovery algebra), pca, structures.

**M2 — Estimation and policy path:** rolling estimated rules UK + US, ELB handling, VAR forecasts, OIS-implied path, policy gap + forecast regression.

**M3 — Curves:** NSS fitter with GSW validation; carry and roll-down.

**M4 — Backtests:** signals 1–4, costs, walk-forward, baselines, subperiods.

**M5 — Event study:** MPC vote parsing, member file, models 1–3.

**M6 — Report:** `meridian report`, README headline results auto-inserted from `summary.md`, METHODS.md and DATA_NOTES.md complete.

---

## 9. Completion criteria (definition of done)

1. `pip install -e .[dev] && meridian fetch && meridian all` runs cleanly on a fresh clone (manual-file fallback documented for any source that blocks scripted download).
2. All tests pass; coverage ≥ 85% on the modelling packages; `ruff` and `mypy` clean.
3. All acceptance thresholds in §7 met, or the shortfall stated in the report.
4. `test_no_lookahead.py` covers every signal and the policy gap.
5. `summary.md` contains every section in §5, including test-period results, cost sensitivity, random baselines and limitations — even where results are null or negative.
6. `docs/DATA_NOTES.md` lists every URL and series code with the date it was verified.
7. No hard-coded parameters in modules; everything in `config/default.yaml`.

---

## 10. Code style

- Pure functions for all maths (`numpy`/`pandas` in, `numpy`/`pandas` out); I/O only in `data/` and `report/`.
- Type hints everywhere; docstrings state units (%, bp, years) and conventions (compounding, day count).
- Dates as `pandas.Timestamp`, month-end for monthly data, business days for daily.
- No classes unless they hold state that genuinely needs it (the fitted NSS result and config dataclasses are fine).
- Vectorise where it is clear; a readable loop over ~6,000 dates is fine.
- Random seeds set in config; every random baseline reproducible.
