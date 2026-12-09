# Meridian

[![CI](https://github.com/shrxvxn007/Meridian/actions/workflows/ci.yml/badge.svg)](https://github.com/shrxvxn007/Meridian/actions/workflows/ci.yml)

Meridian links UK and US monetary-policy models to daily yield curves. It estimates smoothed Taylor rules, compares their forecast paths with market pricing, tests rates relative-value strategies and measures how Bank of England voting splits relate to SONIA yields.

Everything runs on public data with no credentials: Bank of England yield-curve archives and Bank Rate votes, Federal Reserve H.15 rates and GSW Treasury parameters, and FRED macro series. Every input is cached with its URL, retrieval time and SHA-256 checksum, so a run is reproducible from the manifest.

## Scope

- **Policy rules** — rolling reduced-form estimation of a Taylor rule with a smoothing term, converted to structural coefficients with delta-method standard errors, alongside fixed Taylor and balanced-approach benchmarks.
- **Policy paths** — VAR forecasts of inflation and the output gap iterated through the estimated rule, then compared with SONIA forwards (UK) and a Treasury-forward proxy from published GSW parameters (US).
- **Curves** — daily Nelson–Siegel–Svensson fits validated against the Fed's published parameters, plus rolling principal components of yield changes.
- **Relative value** — fixed-weight and PCA-hedged 2s5s10s butterflies and a policy-gap steepener, with roll-down, carry, financing, transaction costs and matched random-entry baselines.
- **MPC votes** — event-study regressions of OIS changes on the hawkish-minus-dovish vote split, and paired expanding-window ordered probits scored out of sample.

The configuration fixes every modelling and portfolio choice before evaluation. Points in time are enforced: at each date a model sees only information available under a stated release lag, and future realised data are attached only to score a forecast.

## Results

<!-- meridian-headlines:start -->

Across 97 joint-release MPC meetings, one additional net hawkish vote was associated with **+0.97 bp** in the one-year SONIA yield after controlling for the one-month move (HC1 SE 0.40 bp).

Across 60 paired next-meeting forecasts, mean log loss was **0.649** with OIS alone and **0.670** with OIS plus the split. Corresponding Brier scores were 0.094 and 0.113.

Latest 12-month market-minus-rule gaps were UK +52.6 bp (2026-10-31), US +29.3 bp (2026-10-31). The US figure uses the Treasury-forward proxy.

In the UK test period, net Sharpe was **-0.34** for the fixed 2s5s10s butterfly and **-0.39** for the policy-gap steepener/flattener.

<!-- meridian-headlines:end -->

The results block above is written by `meridian report`. The [latest research report](reports/latest/summary.md) contains sample sizes, signed results, uncertainty, paired forecast scores, cost sensitivity, benchmark timings and data limitations. The corresponding dated folder includes PNG figures, full-precision CSV tables and the run settings.

Negative relative-value results are reported as found. The strategies are specified before the test period, and the report separates train from test.

## Requirements

Python 3.11 or newer. The pinned dependencies are in [pyproject.toml](pyproject.toml); `ruff` is pinned because its default rule set changes between releases.

## Install and run

Use Python 3.11 or newer from the project directory.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
meridian fetch
meridian all
```

On Windows activate the environment with `.venv\Scripts\activate`. The public series require no credentials. The first fetch retrieves the daily BoE archives and Fed data. Subsequent runs reuse checksummed inputs. To update the data, use `meridian fetch --refresh`. On a machine that blocks a source, put the official file in the exact location printed by the command and rerun `meridian fetch`. See the [source catalogue](docs/DATA_NOTES.md) for filenames and official download pages.

## Commands

| Command | Result |
| --- | --- |
| `fetch` | Cache source bytes and record their URL, UTC retrieval time and SHA-256 |
| `build` | Validate rates, macro series, curve panels and individual MPC votes and write Parquet |
| `taylor` | Estimate rolling policy rules and build fixed-coefficient benchmarks |
| `path` | Generate 1–24-month policy paths, market gaps, forecast errors and HAC regressions |
| `curves` | Fit daily NSS models, validate the US fit against GSW and calculate rolling PCA |
| `backtest` | Evaluate fixed and PCA-hedged flies and the policy-gap curve strategy |
| `events` | Fit robust reaction regressions and score paired expanding-window ordered probits |
| `report` | Render the dated Markdown report, figures, data tables and README results |
| `all` | Run all stages in sequence |

Each stage rebuilds missing or stale prerequisites. Adjust [the settings](config/default.yaml) before running. For a separate experiment, use `meridian all --root PATH --config PATH/TO/settings.yaml`. Keep the member-role file beside the settings file. The training cutoff, feature windows, holds, costs and random seed are explicit. See [model definitions](docs/METHODS.md).

## Project layout

```
src/meridian/
  macro/    output and unemployment gaps, policy rules, VAR policy paths
  curves/   NSS fitting, principal components, carry and roll-down
  rv/       signals, structures, transaction costs, cost-aware backtests
  events/   MPC vote splits, event-study regressions, ordered probit forecasts
  data/     source loaders, checksummed cache, validation, stage orchestration
  report/   Markdown report, figures and full-precision tables
config/     default.yaml and the MPC member-role file
docs/       model definitions and the source catalogue
tests/      frozen source extracts and synthetic-data tests
```

## Verify

```bash
ruff check .
mypy
pytest --cov --cov-report=term-missing --cov-report=json:data/validation/coverage.json --junitxml=data/validation/junit.xml --cov-fail-under=85
```

Tests use synthetic datasets and small frozen extracts of official files. CI runs the same three commands on every push, and also checks that coverage stays above 85% in each modelling package. Run `meridian report` after verification to include the local test timing and coverage in the report.

The downloadable project includes the processed Parquet tables and the raw input checksums. Each dated report includes a settings file with its end date fixed. To regenerate that report from the included data, run `meridian report --config reports/YYYY-MM-DD/default.yaml` from the extracted project directory, substituting the date of the report.

## Data and limitations

The public series are subject to revision, and release schedules have changed historically, so the walk-forward tests establish temporal ordering within this dataset rather than exact real-time replication. The US market path is a Treasury-forward proxy that contains term premia. The UK and US relative-value structures are constant-maturity DV01 approximations rather than executable bonds or swaps. See [docs/DATA_NOTES.md](docs/DATA_NOTES.md) for source coverage, retrieval dates and known gaps.

## License

Released under the [MIT License](LICENSE).
