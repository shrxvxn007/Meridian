# Meridian

Meridian links UK and US monetary-policy models to daily yield curves. It estimates smoothed Taylor rules, compares their forecast paths with market pricing, tests rates relative-value strategies and measures how Bank of England voting splits relate to SONIA yields.

## Results

<!-- meridian-headlines:start -->

Across 97 joint-release MPC meetings, one additional net hawkish vote was associated with **+0.97 bp** in the one-year SONIA yield after controlling for the one-month move (HC1 SE 0.40 bp).

Across 60 paired next-meeting forecasts, mean log loss was **0.649** with OIS alone and **0.670** with OIS plus the split. Corresponding Brier scores were 0.094 and 0.113.

Latest 12-month market-minus-rule gaps were UK +52.6 bp (2026-10-31), US +29.3 bp (2026-10-31). The US figure uses the Treasury-forward proxy.

In the UK test period, net Sharpe was **-0.34** for the fixed 2s5s10s butterfly and **-0.39** for the policy-gap steepener/flattener.

<!-- meridian-headlines:end -->

The [latest research report](reports/latest/summary.md) contains sample sizes, signed results, uncertainty, paired forecast scores, cost sensitivity, benchmark timings and data limitations. The corresponding dated folder includes PNG figures, full-precision CSV tables and the run settings.

## Run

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

## Verify

```bash
ruff check .
mypy
pytest --cov --cov-report=term-missing --cov-report=json:data/validation/coverage.json --junitxml=data/validation/junit.xml --cov-fail-under=85
```

Tests use synthetic datasets and small frozen extracts of official files. Run `meridian report` after verification to include the local test timing and coverage in the report.

The downloadable project includes the processed Parquet tables and the raw input checksums. Each dated report includes a settings file with its end date fixed. To regenerate that report from the included data, run `meridian report --config reports/YYYY-MM-DD/default.yaml` from the extracted project directory, substituting the date of the report.
