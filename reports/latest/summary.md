# Meridian rates research · 2026-11-21

<!-- meridian-headlines:start -->

Across 97 joint-release MPC meetings, one additional net hawkish vote was associated with **+0.97 bp** in the one-year SONIA yield after controlling for the one-month move (HC1 SE 0.40 bp).

Across 60 paired next-meeting forecasts, mean log loss was **0.649** with OIS alone and **0.670** with OIS plus the split. Corresponding Brier scores were 0.094 and 0.113.

Latest 12-month market-minus-rule gaps were UK +52.6 bp (2026-10-31), US +29.3 bp (2026-10-31). The US figure uses the Treasury-forward proxy.

In the UK test period, net Sharpe was **-0.34** for the fixed 2s5s10s butterfly and **-0.39** for the policy-gap steepener/flattener.

<!-- meridian-headlines:end -->

## 1. Data coverage

Dates below refer to observations included by each loader. CBO potential output and natural-rate series include projections. Macro inputs use only dates available under the release-lag convention.

| Source or series | First | Last | Rows | Retrieved |
| --- | --- | --- | --- | --- |
| IUDBEDR | 1980-01-02 | 2026-11-19 | 11851 | 2026-11-21 |
| IUDSOIA | 1997-01-02 | 2026-11-18 | 7551 | 2026-11-21 |
| D7G7 | 1989-01-31 | 2026-10-31 | 454 | 2026-11-21 |
| MGSX | 1971-02-28 | 2026-08-31 | 667 | 2026-11-21 |
| ABMI | 1955-03-31 | 2026-06-30 | 286 | 2026-11-21 |
| gilt | 2000-01-04 | 2026-10-30 | 1484506 | 2026-11-21 |
| Current nominal | 2026-11-02 | 2026-11-19 | 3548 | 2026-11-21 |
| ois | 2009-01-02 | 2026-10-30 | 759480 | 2026-11-21 |
| Current ois | 2026-11-02 | 2026-11-19 | 2800 | 2026-11-21 |
| DFF | 1954-07-01 | 2026-11-19 | 26440 | 2026-11-21 |
| DFEDTARU | 2008-12-16 | 2026-11-20 | 6549 | 2026-11-21 |
| DFEDTARL | 2008-12-16 | 2026-11-20 | 6549 | 2026-11-21 |
| DFEDTAR | 1982-09-27 | 2008-12-15 | 9577 | 2026-11-21 |
| SOFR | 2018-04-03 | 2026-11-19 | 2156 | 2026-11-21 |
| DGS3MO | 1981-09-01 | 2026-11-19 | 11304 | 2026-11-21 |
| DGS6MO | 1981-09-01 | 2026-11-19 | 11304 | 2026-11-21 |
| DGS1 | 1962-01-02 | 2026-11-19 | 16206 | 2026-11-21 |
| DGS2 | 1976-06-01 | 2026-11-19 | 12614 | 2026-11-21 |
| DGS3 | 1962-01-02 | 2026-11-19 | 16206 | 2026-11-21 |
| DGS5 | 1962-01-02 | 2026-11-19 | 16206 | 2026-11-21 |
| DGS7 | 1969-07-01 | 2026-11-19 | 14336 | 2026-11-21 |
| DGS10 | 1962-01-02 | 2026-11-19 | 16206 | 2026-11-21 |
| DGS20 | 1962-01-02 | 2026-11-19 | 14517 | 2026-11-21 |
| DGS30 | 1977-02-15 | 2026-11-19 | 12436 | 2026-11-21 |
| PCEPILFE | 1959-01-01 | 2026-09-01 | 813 | 2026-11-21 |
| CPIAUCSL | 1947-01-01 | 2026-10-01 | 957 | 2026-11-21 |
| UNRATE | 1948-01-01 | 2026-10-01 | 945 | 2026-11-21 |
| GDPC1 | 1947-01-01 | 2026-07-01 | 319 | 2026-11-21 |
| GDPPOT | 1949-01-01 | 2036-10-01 | 352 | 2026-11-21 |
| NROU | 1949-01-01 | 2036-10-01 | 352 | 2026-11-21 |
| gsw | 2000-01-03 | 2026-11-13 | 6721 | 2026-11-21 |
| votes | 1997-06-06 | 2026-11-05 | 316 | 2026-11-21 |

The daily IADB Bank Rate matched the adopted rate on 316 of 316 comparable decision dates. The voting file contains 316 meetings through 2026-11-05.

## 2. Policy rules

Each estimate uses a trailing calendar window. The one-month implied rate uses the previous window’s coefficients and macro inputs. Shading marks the configured effective-lower-bound band.

**UK · 2026-10-31.** Actual 3.75%, one-month implied 3.7449%, actual minus implied 0.50685 bp. Fixed Taylor and balanced-approach benchmarks are 4.9184% and 5.0868%.

![UK policy rates](../2026-11-21/figures/rules_uk.png)

![UK rolling rule coefficients](../2026-11-21/figures/coefficients_uk.png)

**US · 2026-10-31.** Actual 3.875%, one-month implied 3.8736%, actual minus implied 0.13535 bp. Fixed Taylor and balanced-approach benchmarks are 4.8819% and 5.5821%.

![US policy rates](../2026-11-21/figures/rules_us.png)

![US rolling rule coefficients](../2026-11-21/figures/coefficients_us.png)

Latest structural estimates with HAC delta-method standard errors in parentheses.

| Country | Window end | n | rho | phi_pi | phi_y | r_star |
| --- | --- | --- | --- | --- | --- | --- |
| UK | 2026-10-31 | 85 | 0.97665 (0.004291) | 0.55795 (0.34472) | 1.5729 (1.3534) | -0.11107 (0.9562) |
| US | 2026-10-31 | 96 | 0.95063 (0.014362) | 1.3719 (0.57326) | -1.0032 (0.69702) | 0.76983 (0.39475) |

## 3. Policy path and market pricing

The gap is market minus rule in basis points. UK estimates use SONIA forwards. The US GSW Treasury-forward proxy includes a term premium. Forecast regressions use a subsequent change in the same-tenor spot rate with overlapping-horizon HAC errors. VAR and random-walk RMSE columns are in percentage points.

### UK

Of 322 completed policy months, 322 produced a twelve-month rule forecast and 214 also had a market quote.

![Twelve-month market minus rule](../2026-11-21/figures/gap_uk.png)

| months | n | b | t | r2 | var_pi_rmse | var_gap_rmse | rw_pi_rmse | rw_gap_rmse |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 3 | 211 | 0.25182 | 1.6908 | 0.080711 | 0.8159 | 0.45119 | 0.76468 | 0.41217 |
| 6 | 208 | 0.1624 | 0.73337 | 0.03009 | 1.5128 | 0.79017 | 1.2959 | 0.66111 |
| 12 | 202 | 0.086429 | 0.86905 | 0.011771 | 2.9791 | 1.4292 | 2.194 | 1.0437 |
| 24 | 190 | 0.021719 | 0.5104 | 0.0027781 | 5.5927 | 2.4784 | 3.0161 | 1.3412 |

[All monthly forecasts and realised forecast errors](../2026-11-21/tables/path_uk.csv)

### US

Of 322 completed policy months, 322 produced a twelve-month rule forecast and 322 also had a market quote.

![Twelve-month market minus rule](../2026-11-21/figures/gap_us.png)

| months | n | b | t | r2 | var_pi_rmse | var_gap_rmse | rw_pi_rmse | rw_gap_rmse |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 3 | 319 | -0.0078611 | -0.11143 | 6.6775e-05 | 0.34027 | 1.1992 | 0.33013 | 1.1808 |
| 6 | 316 | -0.073348 | -0.90747 | 0.0087589 | 0.57041 | 1.6023 | 0.51622 | 1.5213 |
| 12 | 310 | -0.143 | -1.6649 | 0.060906 | 1.0142 | 2.0912 | 0.86254 | 1.9745 |
| 24 | 298 | -0.070069 | -2.0433 | 0.056787 | 2.0327 | 2.8769 | 1.233 | 2.4294 |

[All monthly forecasts and realised forecast errors](../2026-11-21/tables/path_us.csv)

## 4. Daily curve fits

RMSE is cross-sectional and measured in basis points. Each UK fit uses the observed maturities on the configured grid. The published gilt workbooks through 2015 end at 25 years.

![UK curve fit errors](../2026-11-21/figures/nss_uk.png)

[UK daily parameters, fit errors and flags](../2026-11-21/tables/nss_params_uk.csv)

<details>
<summary>Ten largest UK daily fit errors</summary>

| date | rmse_bp | n_points | lambda1 | lambda2 |
| --- | --- | --- | --- | --- |
| 2009-04-15 | 5.9289 | 11 | 0.26047 | 25.404 |
| 2009-04-16 | 5.6434 | 11 | 0.28557 | 24.912 |
| 2009-04-21 | 5.6309 | 11 | 0.25 | 24.167 |
| 2009-04-20 | 5.4306 | 11 | 0.26961 | 25.599 |
| 2009-04-14 | 5.3966 | 11 | 0.27947 | 22.728 |
| 2009-04-17 | 5.249 | 11 | 0.27893 | 26.277 |
| 2008-10-16 | 5.2337 | 11 | 5 | 16.452 |
| 2009-06-17 | 5.2094 | 11 | 0.2728 | 18.235 |
| 2009-06-16 | 5.2082 | 11 | 0.25274 | 17.508 |
| 2009-06-18 | 5.2068 | 11 | 0.26623 | 17.563 |

</details>

![US curve fit errors](../2026-11-21/figures/nss_us.png)

[US daily parameters, fit errors and flags](../2026-11-21/tables/nss_params_us.csv)

| Country | Days | Median RMSE (bp) | 95th percentile (bp) | Maximum (bp) | Flagged days |
| --- | --- | --- | --- | --- | --- |
| UK | 6794 | 0.67793 | 2.3458 | 5.9289 | 20 |
| US | 6721 | 4.4688e-06 | 0.61336 | 4.5347 | 0 |

Across 194,909 US date–tenor pairs at 2–30 years, the absolute error against the published GSW parameter curve has median **1.4466e-06 bp** and 99th percentile **1.9026 bp**. Re-evaluating the published parameters against the Fed’s rounded yield columns gives median absolute difference 0.0023364 bp.

## 5. Principal components

The reference table uses the full complete-case sample and is in-sample. Rolling portfolios use loadings estimated through the previous close. Loadings have unit Euclidean norm.

### UK

| component | share | cumulative | n | first | last |
| --- | --- | --- | --- | --- | --- |
| 1 | 0.882 | 0.882 | 2750 | 2016-01-05 | 2026-11-19 |
| 2 | 0.097333 | 0.97934 | 2750 | 2016-01-05 | 2026-11-19 |
| 3 | 0.015488 | 0.99482 | 2750 | 2016-01-05 | 2026-11-19 |

![Latest factor loadings](../2026-11-21/figures/pca_uk.png)

![PCA-hedged butterfly level](../2026-11-21/figures/fly_uk.png)

### US

| component | share | cumulative | n | first | last |
| --- | --- | --- | --- | --- | --- |
| 1 | 0.83956 | 0.83956 | 6719 | 2000-01-04 | 2026-11-13 |
| 2 | 0.12125 | 0.96081 | 6719 | 2000-01-04 | 2026-11-13 |
| 3 | 0.020816 | 0.98163 | 6719 | 2000-01-04 | 2026-11-13 |

![Latest factor loadings](../2026-11-21/figures/pca_us.png)

![PCA-hedged butterfly level](../2026-11-21/figures/fly_us.png)

## 6. Relative-value backtests

The test period starts on 2015-01-01. An em dash marks an unavailable estimate. P&L is in bp per unit of receive DV01. Costs include entries, exits and liquidation. Positive-day fractions condition on an open position. The random percentile compares net Sharpe with 1,000 matched-entry draws.

The specified fly buys belly DV01 at a low weighted yield level. For fixed weights its yield-move P&L is minus the change in that level, so a rebound after this entry loses money.

### Test-period results

| country | strategy | days | trades | annual_mean | sharpe | random_pct |
| --- | --- | --- | --- | --- | --- | --- |
| UK | 50-50 fly | 3004 | 22 | -2.2451 | -0.33512 | 36.9 |
| UK | 50-50 carry-filtered fly | 3004 | 17 | -1.7588 | -0.30578 | 33.5 |
| UK | PCA fly | 1993 | 12 | -3.3446 | -0.52857 | 23.4 |
| UK | PCA carry-filtered fly | 1993 | 5 | -2.0785 | -0.50696 | 21.9 |
| UK | Policy steepener/flattener | 3004 | 14 | -16.641 | -0.38861 | 1.1 |
| US | 50-50 fly | 2153 | 16 | -2.1525 | -0.15105 | 35.7 |
| US | 50-50 carry-filtered fly | 2153 | 9 | -0.68156 | -0.070322 | 47.4 |
| US | PCA fly | 2153 | 14 | 3.8974 | 0.28525 | 91 |
| US | PCA carry-filtered fly | 2153 | 3 | -1.1726 | -0.29599 | 22.4 |
| US | Policy steepener/flattener | 2153 | 12 | 13.575 | 0.23063 | 72.5 |

[Daily held DV01 by tenor, P&L attribution and always-on returns](../2026-11-21/tables/equity.csv)

![UK out-of-sample cumulative P&L](../2026-11-21/figures/equity_uk.png)

<details>
<summary>UK · 50-50 fly</summary>

| Metric | Train · Signal | Train · Always on | Test · Signal | Test · Always on |
| --- | --- | --- | --- | --- |
| Observed days | 3537 | 3537 | 3004 | 3004 |
| Trades | 27 | 1 | 22 | 1 |
| Annual mean P&L (bp) | -0.87301 | 5.6017 | -2.2451 | 3.5057 |
| Annual volatility (bp) | 7.9939 | 13.398 | 6.6995 | 10.691 |
| Sharpe | -0.10921 | 0.41809 | -0.33512 | 0.32792 |
| Positive-day fraction while invested | 0.49959 | 0.51993 | 0.49326 | 0.49967 |
| Mean hold (trading days) | 45.593 | 3537 | 50.591 | 3004 |
| Maximum drawdown (bp) | 27.749 | 51.509 | 46.212 | 40.402 |
| Calmar | -0.031461 | 0.10875 | -0.048583 | 0.08677 |
| Turnover (DV01 units) | 108 | 4 | 88 | 4 |
| Yield-move P&L (bp) | -1.7921 | 6.5344 | -24.224 | 10.494 |
| Carry (bp) | 0.44507 | 54.44 | 5.3895 | 5.7709 |
| Roll-down (bp) | 10.694 | 18.45 | 9.6713 | 26.325 |
| Costs (bp) | -21.6 | -0.8 | -17.6 | -0.8 |
| Random-entry Sharpe percentile | 59.2 | — | 36.9 | — |
| Valid random draws | 1000 | 0 | 1000 | 0 |

</details>

<details>
<summary>UK · 50-50 carry-filtered fly</summary>

| Metric | Train · Signal | Train · Always on | Test · Signal | Test · Always on |
| --- | --- | --- | --- | --- |
| Observed days | 3537 | 3537 | 3004 | 3004 |
| Trades | 18 | 1 | 17 | 1 |
| Annual mean P&L (bp) | 0.26641 | 5.6017 | -1.7588 | 3.5057 |
| Annual volatility (bp) | 6.2914 | 13.398 | 5.7517 | 10.691 |
| Sharpe | 0.042345 | 0.41809 | -0.30578 | 0.32792 |
| Positive-day fraction while invested | 0.52315 | 0.51993 | 0.5 | 0.49967 |
| Mean hold (trading days) | 44.389 | 3537 | 50 | 3004 |
| Maximum drawdown (bp) | 24.191 | 51.509 | 40.418 | 40.402 |
| Calmar | 0.011013 | 0.10875 | -0.043514 | 0.08677 |
| Turnover (DV01 units) | 72 | 4 | 68 | 4 |
| Yield-move P&L (bp) | -9.9503 | 6.5344 | -28.648 | 10.494 |
| Carry (bp) | 9.7246 | 54.44 | 9.9571 | 5.7709 |
| Roll-down (bp) | 18.365 | 18.45 | 11.325 | 26.325 |
| Costs (bp) | -14.4 | -0.8 | -13.6 | -0.8 |
| Random-entry Sharpe percentile | 69 | — | 33.5 | — |
| Valid random draws | 1000 | 0 | 1000 | 0 |

</details>

<details>
<summary>UK · PCA fly</summary>

| Metric | Train · Signal | Train · Always on | Test · Signal | Test · Always on |
| --- | --- | --- | --- | --- |
| Observed days | 0 | 0 | 1993 | 1993 |
| Trades | 0 | 0 | 12 | 1 |
| Annual mean P&L (bp) | — | — | -3.3446 | 3.575 |
| Annual volatility (bp) | — | — | 6.3276 | 11.41 |
| Sharpe | — | — | -0.52857 | 0.31332 |
| Positive-day fraction while invested | — | — | 0.46125 | 0.50075 |
| Mean hold (trading days) | — | — | 45.167 | 1993 |
| Maximum drawdown (bp) | — | — | 34.294 | 42.14 |
| Calmar | — | — | -0.097526 | 0.084836 |
| Turnover (DV01 units) | — | — | 49.791 | 7.5885 |
| Yield-move P&L (bp) | — | — | -9.801 | 7.9489 |
| Carry (bp) | — | — | -7.9934 | 0.83805 |
| Roll-down (bp) | — | — | 1.3014 | 21.004 |
| Costs (bp) | — | — | -9.9581 | -1.5177 |
| Random-entry Sharpe percentile | — | — | 23.4 | — |
| Valid random draws | 0 | 0 | 1000 | 0 |

</details>

<details>
<summary>UK · PCA carry-filtered fly</summary>

| Metric | Train · Signal | Train · Always on | Test · Signal | Test · Always on |
| --- | --- | --- | --- | --- |
| Observed days | 0 | 0 | 1993 | 1993 |
| Trades | 0 | 0 | 5 | 1 |
| Annual mean P&L (bp) | — | — | -2.0785 | 3.575 |
| Annual volatility (bp) | — | — | 4.0999 | 11.41 |
| Sharpe | — | — | -0.50696 | 0.31332 |
| Positive-day fraction while invested | — | — | 0.45283 | 0.50075 |
| Mean hold (trading days) | — | — | 42.4 | 1993 |
| Maximum drawdown (bp) | — | — | 23.703 | 42.14 |
| Calmar | — | — | -0.087687 | 0.084836 |
| Turnover (DV01 units) | — | — | 20.896 | 7.5885 |
| Yield-move P&L (bp) | — | — | -20.364 | 7.9489 |
| Carry (bp) | — | — | 3.3484 | 0.83805 |
| Roll-down (bp) | — | — | 4.7564 | 21.004 |
| Costs (bp) | — | — | -4.1792 | -1.5177 |
| Random-entry Sharpe percentile | — | — | 21.9 | — |
| Valid random draws | 0 | 0 | 1000 | 0 |

</details>

<details>
<summary>UK · Policy steepener/flattener</summary>

| Metric | Train · Signal | Train · Always on | Test · Signal | Test · Always on |
| --- | --- | --- | --- | --- |
| Observed days | 1493 | 1493 | 3004 | 3004 |
| Trades | 5 | 1 | 14 | 1 |
| Annual mean P&L (bp) | 3.0013 | -15.902 | -16.641 | -20.453 |
| Annual volatility (bp) | 61.083 | 63.029 | 42.821 | 46.883 |
| Sharpe | 0.049135 | -0.25229 | -0.38861 | -0.43625 |
| Positive-day fraction while invested | 0.4968 | 0.46885 | 0.49756 | 0.47403 |
| Mean hold (trading days) | 281.4 | 1493 | 175.57 | 3004 |
| Maximum drawdown (bp) | 160.36 | 210.07 | 351.96 | 317.74 |
| Calmar | 0.018716 | -0.075696 | -0.047281 | -0.064369 |
| Turnover (DV01 units) | 20 | 4 | 56 | 4 |
| Yield-move P&L (bp) | -76.637 | -131.33 | -328.29 | -73.478 |
| Carry (bp) | 31.059 | -70.595 | 105.08 | -92.836 |
| Roll-down (bp) | 67.359 | 108.51 | 36.04 | -76.695 |
| Costs (bp) | -4 | -0.8 | -11.2 | -0.8 |
| Random-entry Sharpe percentile | 50.5 | — | 1.1 | — |
| Valid random draws | 1000 | 0 | 1000 | 0 |

</details>

![US out-of-sample cumulative P&L](../2026-11-21/figures/equity_us.png)

<details>
<summary>US · 50-50 fly</summary>

| Metric | Train · Signal | Train · Always on | Test · Signal | Test · Always on |
| --- | --- | --- | --- | --- |
| Observed days | 0 | 0 | 2153 | 2153 |
| Trades | 0 | 0 | 16 | 1 |
| Annual mean P&L (bp) | — | — | -2.1525 | 3.205 |
| Annual volatility (bp) | — | — | 14.251 | 19.8 |
| Sharpe | — | — | -0.15105 | 0.16187 |
| Positive-day fraction while invested | — | — | 0.49747 | 0.51324 |
| Mean hold (trading days) | — | — | 49.375 | 2153 |
| Maximum drawdown (bp) | — | — | 33.093 | 34.617 |
| Calmar | — | — | -0.065043 | 0.092587 |
| Turnover (DV01 units) | — | — | 64 | 4 |
| Yield-move P&L (bp) | — | — | 0.48998 | 12.25 |
| Carry (bp) | — | — | -10.079 | -12.225 |
| Roll-down (bp) | — | — | -2.4012 | 27.758 |
| Costs (bp) | — | — | -6.4 | -0.4 |
| Random-entry Sharpe percentile | — | — | 35.7 | — |
| Valid random draws | 0 | 0 | 1000 | 0 |

</details>

<details>
<summary>US · 50-50 carry-filtered fly</summary>

| Metric | Train · Signal | Train · Always on | Test · Signal | Test · Always on |
| --- | --- | --- | --- | --- |
| Observed days | 0 | 0 | 2153 | 2153 |
| Trades | 0 | 0 | 9 | 1 |
| Annual mean P&L (bp) | — | — | -0.68156 | 3.205 |
| Annual volatility (bp) | — | — | 9.692 | 19.8 |
| Sharpe | — | — | -0.070322 | 0.16187 |
| Positive-day fraction while invested | — | — | 0.50839 | 0.51324 |
| Mean hold (trading days) | — | — | 46.333 | 2153 |
| Maximum drawdown (bp) | — | — | 25.151 | 34.617 |
| Calmar | — | — | -0.027099 | 0.092587 |
| Turnover (DV01 units) | — | — | 36 | 4 |
| Yield-move P&L (bp) | — | — | -12.785 | 12.25 |
| Carry (bp) | — | — | 1.3021 | -12.225 |
| Roll-down (bp) | — | — | 9.26 | 27.758 |
| Costs (bp) | — | — | -3.6 | -0.4 |
| Random-entry Sharpe percentile | — | — | 47.4 | — |
| Valid random draws | 0 | 0 | 1000 | 0 |

</details>

<details>
<summary>US · PCA fly</summary>

| Metric | Train · Signal | Train · Always on | Test · Signal | Test · Always on |
| --- | --- | --- | --- | --- |
| Observed days | 0 | 0 | 2153 | 2153 |
| Trades | 0 | 0 | 14 | 1 |
| Annual mean P&L (bp) | — | — | 3.8974 | 7.3435 |
| Annual volatility (bp) | — | — | 13.663 | 19.508 |
| Sharpe | — | — | 0.28525 | 0.37643 |
| Positive-day fraction while invested | — | — | 0.51511 | 0.51928 |
| Mean hold (trading days) | — | — | 59.071 | 2153 |
| Maximum drawdown (bp) | — | — | 13.428 | 43.331 |
| Calmar | — | — | 0.29025 | 0.16948 |
| Turnover (DV01 units) | — | — | 60.349 | 8.605 |
| Yield-move P&L (bp) | — | — | 102.31 | 73.224 |
| Carry (bp) | — | — | -34.797 | -28.803 |
| Roll-down (bp) | — | — | -28.176 | 19.18 |
| Costs (bp) | — | — | -6.0349 | -0.8605 |
| Random-entry Sharpe percentile | — | — | 91 | — |
| Valid random draws | 0 | 0 | 1000 | 0 |

</details>

<details>
<summary>US · PCA carry-filtered fly</summary>

| Metric | Train · Signal | Train · Always on | Test · Signal | Test · Always on |
| --- | --- | --- | --- | --- |
| Observed days | 0 | 0 | 2153 | 2153 |
| Trades | 0 | 0 | 3 | 1 |
| Annual mean P&L (bp) | — | — | -1.1726 | 7.3435 |
| Annual volatility (bp) | — | — | 3.9615 | 19.508 |
| Sharpe | — | — | -0.29599 | 0.37643 |
| Positive-day fraction while invested | — | — | 0.5102 | 0.51928 |
| Mean hold (trading days) | — | — | 49 | 2153 |
| Maximum drawdown (bp) | — | — | 13.705 | 43.331 |
| Calmar | — | — | -0.085557 | 0.16948 |
| Turnover (DV01 units) | — | — | 12.931 | 8.605 |
| Yield-move P&L (bp) | — | — | -14.592 | 73.224 |
| Carry (bp) | — | — | 1.8593 | -28.803 |
| Roll-down (bp) | — | — | 4.008 | 19.18 |
| Costs (bp) | — | — | -1.2931 | -0.8605 |
| Random-entry Sharpe percentile | — | — | 22.4 | — |
| Valid random draws | 0 | 0 | 1000 | 0 |

</details>

<details>
<summary>US · Policy steepener/flattener</summary>

| Metric | Train · Signal | Train · Always on | Test · Signal | Test · Always on |
| --- | --- | --- | --- | --- |
| Observed days | 0 | 0 | 2153 | 2153 |
| Trades | 0 | 0 | 12 | 1 |
| Annual mean P&L (bp) | — | — | 13.575 | -12.979 |
| Annual volatility (bp) | — | — | 58.861 | 61.787 |
| Sharpe | — | — | 0.23063 | -0.21006 |
| Positive-day fraction while invested | — | — | 0.52336 | 0.47794 |
| Mean hold (trading days) | — | — | 151.58 | 2153 |
| Maximum drawdown (bp) | — | — | 157.54 | 233.19 |
| Calmar | — | — | 0.086169 | -0.055658 |
| Turnover (DV01 units) | — | — | 48 | 4 |
| Yield-move P&L (bp) | — | — | -35.9 | -18.98 |
| Carry (bp) | — | — | 55.748 | -7.1265 |
| Roll-down (bp) | — | — | 100.93 | -84.38 |
| Costs (bp) | — | — | -4.8 | -0.4 |
| Random-entry Sharpe percentile | — | — | 72.5 | — |
| Valid random draws | 0 | 0 | 1000 | 0 |

</details>

<details>
<summary>Transaction costs</summary>

| country | strategy | period | cost_multiple | days | trades | annual_mean | vol | sharpe | max_dd | costs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| UK | 50-50 fly | Train | 0 | 3537 | 27 | 0.66592 | 7.9675 | 0.08358 | 25.037 | 0 |
| UK | 50-50 fly | Train | 1 | 3537 | 27 | -0.87301 | 7.9939 | -0.10921 | 27.749 | -21.6 |
| UK | 50-50 fly | Train | 2 | 3537 | 27 | -2.4119 | 8.0954 | -0.29794 | 37.35 | -43.2 |
| UK | 50-50 fly | Train | 4 | 3537 | 27 | -5.4898 | 8.5111 | -0.64502 | 77.053 | -86.4 |
| UK | 50-50 fly | Test | 0 | 3004 | 22 | -0.7687 | 6.6846 | -0.11499 | 32.612 | 0 |
| UK | 50-50 fly | Test | 1 | 3004 | 22 | -2.2451 | 6.6995 | -0.33512 | 46.212 | -17.6 |
| UK | 50-50 fly | Test | 2 | 3004 | 22 | -3.7216 | 6.8005 | -0.54725 | 60.43 | -35.2 |
| UK | 50-50 fly | Test | 4 | 3004 | 22 | -6.6744 | 7.2433 | -0.92146 | 89.23 | -70.4 |
| UK | 50-50 carry-filtered fly | Train | 0 | 3537 | 18 | 1.2924 | 6.2747 | 0.20596 | 21.966 | 0 |
| UK | 50-50 carry-filtered fly | Train | 1 | 3537 | 18 | 0.26641 | 6.2914 | 0.042345 | 24.191 | -14.4 |
| UK | 50-50 carry-filtered fly | Train | 2 | 3537 | 18 | -0.75955 | 6.372 | -0.1192 | 30.591 | -28.8 |
| UK | 50-50 carry-filtered fly | Train | 4 | 3537 | 18 | -2.8115 | 6.7144 | -0.41872 | 48.168 | -57.6 |
| UK | 50-50 carry-filtered fly | Test | 0 | 3004 | 17 | -0.61788 | 5.7185 | -0.10805 | 30.818 | 0 |
| UK | 50-50 carry-filtered fly | Test | 1 | 3004 | 17 | -1.7588 | 5.7517 | -0.30578 | 40.418 | -13.6 |
| UK | 50-50 carry-filtered fly | Test | 2 | 3004 | 17 | -2.8996 | 5.8622 | -0.49463 | 50.632 | -27.2 |
| UK | 50-50 carry-filtered fly | Test | 4 | 3004 | 17 | -5.1814 | 6.2961 | -0.82295 | 71.432 | -54.4 |
| UK | PCA fly | Train | 0 | 0 | 0 | — | — | — | — | — |
| UK | PCA fly | Train | 1 | 0 | 0 | — | — | — | — | — |
| UK | PCA fly | Train | 2 | 0 | 0 | — | — | — | — | — |
| UK | PCA fly | Train | 4 | 0 | 0 | — | — | — | — | — |
| UK | PCA fly | Test | 0 | 1993 | 12 | -2.0854 | 6.3204 | -0.32995 | 29.923 | 0 |
| UK | PCA fly | Test | 1 | 1993 | 12 | -3.3446 | 6.3276 | -0.52857 | 34.294 | -9.9581 |
| UK | PCA fly | Test | 2 | 1993 | 12 | -4.6037 | 6.4158 | -0.71756 | 39.246 | -19.916 |
| UK | PCA fly | Test | 4 | 1993 | 12 | -7.1219 | 6.8198 | -1.0443 | 56.326 | -39.833 |
| UK | PCA carry-filtered fly | Train | 0 | 0 | 0 | — | — | — | — | — |
| UK | PCA carry-filtered fly | Train | 1 | 0 | 0 | — | — | — | — | — |
| UK | PCA carry-filtered fly | Train | 2 | 0 | 0 | — | — | — | — | — |
| UK | PCA carry-filtered fly | Train | 4 | 0 | 0 | — | — | — | — | — |
| UK | PCA carry-filtered fly | Test | 0 | 1993 | 5 | -1.5501 | 4.0791 | -0.38 | 22.062 | 0 |
| UK | PCA carry-filtered fly | Test | 1 | 1993 | 5 | -2.0785 | 4.0999 | -0.50696 | 23.703 | -4.1792 |
| UK | PCA carry-filtered fly | Test | 2 | 1993 | 5 | -2.6069 | 4.1737 | -0.6246 | 25.345 | -8.3584 |
| UK | PCA carry-filtered fly | Test | 4 | 1993 | 5 | -3.6638 | 4.4678 | -0.82004 | 31.739 | -16.717 |
| UK | Policy steepener/flattener | Train | 0 | 1493 | 5 | 3.6764 | 61.092 | 0.060179 | 158.76 | 0 |
| UK | Policy steepener/flattener | Train | 1 | 1493 | 5 | 3.0013 | 61.083 | 0.049135 | 160.36 | -4 |
| UK | Policy steepener/flattener | Train | 2 | 1493 | 5 | 2.3261 | 61.079 | 0.038084 | 161.96 | -8 |
| UK | Policy steepener/flattener | Train | 4 | 1493 | 5 | 0.97585 | 61.083 | 0.015976 | 165.16 | -16 |
| UK | Policy steepener/flattener | Test | 0 | 3004 | 14 | -15.701 | 42.818 | -0.3667 | 346.36 | 0 |
| UK | Policy steepener/flattener | Test | 1 | 3004 | 14 | -16.641 | 42.821 | -0.38861 | 351.96 | -11.2 |
| UK | Policy steepener/flattener | Test | 2 | 3004 | 14 | -17.58 | 42.835 | -0.41042 | 357.56 | -22.4 |
| UK | Policy steepener/flattener | Test | 4 | 3004 | 14 | -19.46 | 42.895 | -0.45365 | 368.76 | -44.8 |
| US | 50-50 fly | Train | 0 | 0 | 0 | — | — | — | — | — |
| US | 50-50 fly | Train | 1 | 0 | 0 | — | — | — | — | — |
| US | 50-50 fly | Train | 2 | 0 | 0 | — | — | — | — | — |
| US | 50-50 fly | Train | 4 | 0 | 0 | — | — | — | — | — |
| US | 50-50 fly | Test | 0 | 2153 | 16 | -1.4034 | 14.24 | -0.098549 | 28.693 | 0 |
| US | 50-50 fly | Test | 1 | 2153 | 16 | -2.1525 | 14.251 | -0.15105 | 33.093 | -6.4 |
| US | 50-50 fly | Test | 2 | 2153 | 16 | -2.9016 | 14.271 | -0.20332 | 37.493 | -12.8 |
| US | 50-50 fly | Test | 4 | 2153 | 16 | -4.3998 | 14.343 | -0.30676 | 46.425 | -25.6 |
| US | 50-50 carry-filtered fly | Train | 0 | 0 | 0 | — | — | — | — | — |
| US | 50-50 carry-filtered fly | Train | 1 | 0 | 0 | — | — | — | — | — |
| US | 50-50 carry-filtered fly | Train | 2 | 0 | 0 | — | — | — | — | — |
| US | 50-50 carry-filtered fly | Train | 4 | 0 | 0 | — | — | — | — | — |
| US | 50-50 carry-filtered fly | Test | 0 | 2153 | 9 | -0.26019 | 9.6785 | -0.026883 | 23.551 | 0 |
| US | 50-50 carry-filtered fly | Test | 1 | 2153 | 9 | -0.68156 | 9.692 | -0.070322 | 25.151 | -3.6 |
| US | 50-50 carry-filtered fly | Test | 2 | 2153 | 9 | -1.1029 | 9.7141 | -0.11354 | 26.751 | -7.2 |
| US | 50-50 carry-filtered fly | Test | 4 | 2153 | 9 | -1.9457 | 9.7838 | -0.19887 | 29.951 | -14.4 |
| US | PCA fly | Train | 0 | 0 | 0 | — | — | — | — | — |
| US | PCA fly | Train | 1 | 0 | 0 | — | — | — | — | — |
| US | PCA fly | Train | 2 | 0 | 0 | — | — | — | — | — |
| US | PCA fly | Train | 4 | 0 | 0 | — | — | — | — | — |
| US | PCA fly | Test | 0 | 2153 | 14 | 4.6037 | 13.677 | 0.3366 | 12.577 | 0 |
| US | PCA fly | Test | 1 | 2153 | 14 | 3.8974 | 13.663 | 0.28525 | 13.428 | -6.0349 |
| US | PCA fly | Test | 2 | 2153 | 14 | 3.191 | 13.66 | 0.2336 | 14.278 | -12.07 |
| US | PCA fly | Test | 4 | 2153 | 14 | 1.7783 | 13.687 | 0.12993 | 17.695 | -24.14 |
| US | PCA carry-filtered fly | Train | 0 | 0 | 0 | — | — | — | — | — |
| US | PCA carry-filtered fly | Train | 1 | 0 | 0 | — | — | — | — | — |
| US | PCA carry-filtered fly | Train | 2 | 0 | 0 | — | — | — | — | — |
| US | PCA carry-filtered fly | Train | 4 | 0 | 0 | — | — | — | — | — |
| US | PCA carry-filtered fly | Test | 0 | 2153 | 3 | -1.0212 | 3.9653 | -0.25754 | 12.834 | 0 |
| US | PCA carry-filtered fly | Test | 1 | 2153 | 3 | -1.1726 | 3.9615 | -0.29599 | 13.705 | -1.2931 |
| US | PCA carry-filtered fly | Test | 2 | 2153 | 3 | -1.3239 | 3.9658 | -0.33383 | 14.576 | -2.5862 |
| US | PCA carry-filtered fly | Test | 4 | 2153 | 3 | -1.6266 | 3.999 | -0.40676 | 16.318 | -5.1724 |
| US | Policy steepener/flattener | Train | 0 | 0 | 0 | — | — | — | — | — |
| US | Policy steepener/flattener | Train | 1 | 0 | 0 | — | — | — | — | — |
| US | Policy steepener/flattener | Train | 2 | 0 | 0 | — | — | — | — | — |
| US | Policy steepener/flattener | Train | 4 | 0 | 0 | — | — | — | — | — |
| US | Policy steepener/flattener | Test | 0 | 2153 | 12 | 14.137 | 58.862 | 0.24017 | 156.74 | 0 |
| US | Policy steepener/flattener | Test | 1 | 2153 | 12 | 13.575 | 58.861 | 0.23063 | 157.54 | -4.8 |
| US | Policy steepener/flattener | Test | 2 | 2153 | 12 | 13.014 | 58.862 | 0.22109 | 158.34 | -9.6 |
| US | Policy steepener/flattener | Test | 4 | 2153 | 12 | 11.89 | 58.871 | 0.20197 | 159.94 | -19.2 |

</details>

[Transaction costs with all metrics and P&L components](../2026-11-21/tables/cost_sensitivity.csv)

<details>
<summary>Calendar subperiods</summary>

| country | strategy | period | subperiod | days | trades | annual_mean | vol | sharpe | max_dd | costs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| UK | 50-50 fly | Train | pre_2020 | 3537 | 27 | -0.87301 | 7.9939 | -0.10921 | 27.749 | -21.6 |
| UK | 50-50 fly | Train | pandemic | 0 | 0 | — | — | — | — | — |
| UK | 50-50 fly | Train | hiking | 0 | 0 | — | — | — | — | — |
| UK | 50-50 fly | Train | since_2024 | 0 | 0 | — | — | — | — | — |
| UK | 50-50 fly | Test | pre_2020 | 1264 | 12 | -1.9336 | 6.1533 | -0.31424 | 21.426 | -9.6 |
| UK | 50-50 fly | Test | pandemic | 507 | 4 | -2.1703 | 5.4118 | -0.40103 | 14.872 | -2.8 |
| UK | 50-50 fly | Test | hiking | 501 | 5 | -5.0454 | 10.246 | -0.49242 | 21.462 | -3.2 |
| UK | 50-50 fly | Test | since_2024 | 732 | 3 | -0.9183 | 5.1824 | -0.1772 | 10.539 | -2 |
| UK | 50-50 carry-filtered fly | Train | pre_2020 | 3537 | 18 | 0.26641 | 6.2914 | 0.042345 | 24.191 | -14.4 |
| UK | 50-50 carry-filtered fly | Train | pandemic | 0 | 0 | — | — | — | — | — |
| UK | 50-50 carry-filtered fly | Train | hiking | 0 | 0 | — | — | — | — | — |
| UK | 50-50 carry-filtered fly | Train | since_2024 | 0 | 0 | — | — | — | — | — |
| UK | 50-50 carry-filtered fly | Test | pre_2020 | 1264 | 11 | -2.1891 | 5.8981 | -0.37116 | 22.708 | -8.8 |
| UK | 50-50 carry-filtered fly | Test | pandemic | 507 | 3 | -3.6206 | 4.8404 | -0.748 | 14.489 | -2 |
| UK | 50-50 carry-filtered fly | Test | hiking | 501 | 3 | -0.76481 | 7.8506 | -0.09742 | 15.241 | -1.6 |
| UK | 50-50 carry-filtered fly | Test | since_2024 | 732 | 2 | -0.40629 | 4.1719 | -0.097388 | 8.8697 | -1.2 |
| UK | PCA fly | Train | pre_2020 | 0 | 0 | — | — | — | — | — |
| UK | PCA fly | Train | pandemic | 0 | 0 | — | — | — | — | — |
| UK | PCA fly | Train | hiking | 0 | 0 | — | — | — | — | — |
| UK | PCA fly | Train | since_2024 | 0 | 0 | — | — | — | — | — |
| UK | PCA fly | Test | pre_2020 | 253 | 3 | -2.7953 | 3.9829 | -0.70182 | 5.8682 | -2.1358 |
| UK | PCA fly | Test | pandemic | 507 | 3 | -2.0824 | 6.52 | -0.31939 | 13.844 | -2.1019 |
| UK | PCA fly | Test | hiking | 501 | 5 | -8.7295 | 8.6644 | -1.0075 | 30.131 | -3.6717 |
| UK | PCA fly | Test | since_2024 | 732 | 3 | -0.72298 | 4.7699 | -0.15157 | 6.919 | -2.0486 |
| UK | PCA carry-filtered fly | Train | pre_2020 | 0 | 0 | — | — | — | — | — |
| UK | PCA carry-filtered fly | Train | pandemic | 0 | 0 | — | — | — | — | — |
| UK | PCA carry-filtered fly | Train | hiking | 0 | 0 | — | — | — | — | — |
| UK | PCA carry-filtered fly | Train | since_2024 | 0 | 0 | — | — | — | — | — |
| UK | PCA carry-filtered fly | Test | pre_2020 | 253 | 2 | -4.9225 | 3.2787 | -1.5014 | 5.6399 | -1.7088 |
| UK | PCA carry-filtered fly | Test | pandemic | 507 | 1 | -0.9612 | 5.4688 | -0.17576 | 10.534 | -0.84371 |
| UK | PCA carry-filtered fly | Test | hiking | 501 | 2 | -4.7418 | 4.2684 | -1.1109 | 15.225 | -1.2194 |
| UK | PCA carry-filtered fly | Test | since_2024 | 732 | 1 | -0.046489 | 2.9809 | -0.015596 | 6.2513 | -0.40727 |
| UK | Policy steepener/flattener | Train | pre_2020 | 1493 | 5 | 3.0013 | 61.083 | 0.049135 | 160.36 | -4 |
| UK | Policy steepener/flattener | Train | pandemic | 0 | 0 | — | — | — | — | — |
| UK | Policy steepener/flattener | Train | hiking | 0 | 0 | — | — | — | — | — |
| UK | Policy steepener/flattener | Train | since_2024 | 0 | 0 | — | — | — | — | — |
| UK | Policy steepener/flattener | Test | pre_2020 | 1264 | 4 | -14.844 | 33.522 | -0.4428 | 153.66 | -3.2 |
| UK | Policy steepener/flattener | Test | pandemic | 507 | 2 | -26.133 | 41.713 | -0.62648 | 69.597 | -1.2 |
| UK | Policy steepener/flattener | Test | hiking | 501 | 4 | -42.035 | 68.885 | -0.61021 | 180.42 | -2.4 |
| UK | Policy steepener/flattener | Test | since_2024 | 732 | 6 | 4.2097 | 33.726 | 0.12482 | 39.848 | -4.4 |
| US | 50-50 fly | Train | pre_2020 | 0 | 0 | — | — | — | — | — |
| US | 50-50 fly | Train | pandemic | 0 | 0 | — | — | — | — | — |
| US | 50-50 fly | Train | hiking | 0 | 0 | — | — | — | — | — |
| US | 50-50 fly | Train | since_2024 | 0 | 0 | — | — | — | — | — |
| US | 50-50 fly | Test | pre_2020 | 435 | 3 | -0.43056 | 8.746 | -0.049229 | 8.0762 | -1.2 |
| US | 50-50 fly | Test | pandemic | 502 | 5 | -2.5828 | 13.685 | -0.18874 | 26.702 | -2 |
| US | 50-50 fly | Test | hiking | 499 | 3 | -1.6413 | 21.628 | -0.075891 | 22.432 | -1.2 |
| US | 50-50 fly | Test | since_2024 | 717 | 5 | -3.2516 | 10.374 | -0.31345 | 19.677 | -2 |
| US | 50-50 carry-filtered fly | Train | pre_2020 | 0 | 0 | — | — | — | — | — |
| US | 50-50 carry-filtered fly | Train | pandemic | 0 | 0 | — | — | — | — | — |
| US | 50-50 carry-filtered fly | Train | hiking | 0 | 0 | — | — | — | — | — |
| US | 50-50 carry-filtered fly | Train | since_2024 | 0 | 0 | — | — | — | — | — |
| US | 50-50 carry-filtered fly | Test | pre_2020 | 435 | 3 | 1.8274 | 7.9954 | 0.22855 | 6.2908 | -1.2 |
| US | 50-50 carry-filtered fly | Test | pandemic | 502 | 3 | -8.3002 | 8.9087 | -0.9317 | 17.29 | -1 |
| US | 50-50 carry-filtered fly | Test | hiking | 499 | 2 | 1.7012 | 13.528 | 0.12576 | 15.525 | -0.6 |
| US | 50-50 carry-filtered fly | Test | since_2024 | 717 | 2 | 1.4721 | 7.7813 | 0.18918 | 6.6753 | -0.8 |
| US | PCA fly | Train | pre_2020 | 0 | 0 | — | — | — | — | — |
| US | PCA fly | Train | pandemic | 0 | 0 | — | — | — | — | — |
| US | PCA fly | Train | hiking | 0 | 0 | — | — | — | — | — |
| US | PCA fly | Train | since_2024 | 0 | 0 | — | — | — | — | — |
| US | PCA fly | Test | pre_2020 | 435 | 3 | 3.2658 | 8.7025 | 0.37527 | 8.4725 | -1.33 |
| US | PCA fly | Test | pandemic | 502 | 4 | -1.9623 | 12.558 | -0.15627 | 13.428 | -1.72 |
| US | PCA fly | Test | hiking | 499 | 3 | 17.114 | 21.277 | 0.80434 | 12.591 | -1.3099 |
| US | PCA fly | Test | since_2024 | 717 | 4 | -0.81497 | 9.4499 | -0.086241 | 11.031 | -1.675 |
| US | PCA carry-filtered fly | Train | pre_2020 | 0 | 0 | — | — | — | — | — |
| US | PCA carry-filtered fly | Train | pandemic | 0 | 0 | — | — | — | — | — |
| US | PCA carry-filtered fly | Train | hiking | 0 | 0 | — | — | — | — | — |
| US | PCA carry-filtered fly | Train | since_2024 | 0 | 0 | — | — | — | — | — |
| US | PCA carry-filtered fly | Test | pre_2020 | 435 | 0 | 0 | 0 | — | 0 | 0 |
| US | PCA carry-filtered fly | Test | pandemic | 502 | 2 | -5.4557 | 7.3859 | -0.73867 | 11.822 | -0.87052 |
| US | PCA carry-filtered fly | Test | hiking | 499 | 0 | 0 | 0 | — | 0 | 0 |
| US | PCA carry-filtered fly | Test | since_2024 | 717 | 1 | 0.2988 | 2.9882 | 0.099992 | 3.3844 | -0.42258 |
| US | Policy steepener/flattener | Train | pre_2020 | 0 | 0 | — | — | — | — | — |
| US | Policy steepener/flattener | Train | pandemic | 0 | 0 | — | — | — | — | — |
| US | Policy steepener/flattener | Train | hiking | 0 | 0 | — | — | — | — | — |
| US | Policy steepener/flattener | Train | since_2024 | 0 | 0 | — | — | — | — | — |
| US | Policy steepener/flattener | Test | pre_2020 | 435 | 3 | 7.8465 | 29.835 | 0.263 | 24.829 | -1.2 |
| US | Policy steepener/flattener | Test | pandemic | 502 | 2 | -28.848 | 58.244 | -0.49531 | 144.77 | -0.6 |
| US | Policy steepener/flattener | Test | hiking | 499 | 4 | 77.872 | 85.462 | 0.91119 | 66.078 | -1.2 |
| US | Policy steepener/flattener | Test | since_2024 | 717 | 5 | 2.0062 | 49.019 | 0.040926 | 69.175 | -1.8 |

</details>

[Calendar subperiods with all metrics and P&L components](../2026-11-21/tables/subperiods.csv)

## 7. MPC vote splits

The signed split counts members preferring a higher policy rate minus members preferring a lower one. A positive coefficient measures a higher same-day SONIA move per additional net hawkish vote, conditional on the 1-month OIS move. Daily closes also reflect the statement, forecasts and other news. The joint-release sample starts on 6 August 2015.

| Tenor (months) | Meetings | bp per net vote | HC1 SE (bp) | Two-sided p |
| --- | --- | --- | --- | --- |
| 6 | 97 | 0.73627 | 0.29775 | 0.013407 |
| 12 | 97 | 0.96886 | 0.39862 | 0.015076 |
| 24 | 97 | 0.90037 | 0.45653 | 0.048587 |

<details>
<summary>All reaction coefficients, member splits and robustness samples</summary>

| sample | specification | months | n | term | coefficient | se | p |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Joint-release period | split | 6 | 97 | const | -0.042342 | 0.3895 | 0.91343 |
| Joint-release period | split | 6 | 97 | surprise | 0.85166 | 0.13953 | 1.0349e-09 |
| Joint-release period | split | 6 | 97 | split | 0.73627 | 0.29775 | 0.013407 |
| Joint-release period | dissent_hawkish + dissent_dovish | 6 | 97 | const | 0.15728 | 0.57131 | 0.78308 |
| Joint-release period | dissent_hawkish + dissent_dovish | 6 | 97 | surprise | 0.85125 | 0.13898 | 9.0709e-10 |
| Joint-release period | dissent_hawkish + dissent_dovish | 6 | 97 | dissent_hawkish | 0.61253 | 0.48085 | 0.20272 |
| Joint-release period | dissent_hawkish + dissent_dovish | 6 | 97 | dissent_dovish | -0.91865 | 0.3527 | 0.009198 |
| Joint-release period | internal_split + external_split | 6 | 97 | const | -0.022539 | 0.38827 | 0.95371 |
| Joint-release period | internal_split + external_split | 6 | 97 | surprise | 0.84021 | 0.13789 | 1.1064e-09 |
| Joint-release period | internal_split + external_split | 6 | 97 | internal_split | 1.5774 | 0.73087 | 0.030911 |
| Joint-release period | internal_split + external_split | 6 | 97 | external_split | 0.43943 | 0.43356 | 0.31081 |
| Joint-release period | split | 12 | 97 | const | -0.38241 | 0.61192 | 0.53201 |
| Joint-release period | split | 12 | 97 | surprise | 0.71421 | 0.16587 | 1.6626e-05 |
| Joint-release period | split | 12 | 97 | split | 0.96886 | 0.39862 | 0.015076 |
| Joint-release period | dissent_hawkish + dissent_dovish | 12 | 97 | const | -0.04933 | 0.90985 | 0.95676 |
| Joint-release period | dissent_hawkish + dissent_dovish | 12 | 97 | surprise | 0.71353 | 0.16541 | 1.6064e-05 |
| Joint-release period | dissent_hawkish + dissent_dovish | 12 | 97 | dissent_hawkish | 0.7624 | 0.66218 | 0.24959 |
| Joint-release period | dissent_hawkish + dissent_dovish | 12 | 97 | dissent_dovish | -1.2732 | 0.56366 | 0.023899 |
| Joint-release period | internal_split + external_split | 12 | 97 | const | -0.35833 | 0.61571 | 0.56059 |
| Joint-release period | internal_split + external_split | 12 | 97 | surprise | 0.70029 | 0.16485 | 2.1554e-05 |
| Joint-release period | internal_split + external_split | 12 | 97 | internal_split | 1.9919 | 1.0656 | 0.061591 |
| Joint-release period | internal_split + external_split | 12 | 97 | external_split | 0.60783 | 0.62197 | 0.32844 |
| Joint-release period | split | 24 | 97 | const | -1.1671 | 0.7609 | 0.12506 |
| Joint-release period | split | 24 | 97 | surprise | 0.47975 | 0.18229 | 0.0084929 |
| Joint-release period | split | 24 | 97 | split | 0.90037 | 0.45653 | 0.048587 |
| Joint-release period | dissent_hawkish + dissent_dovish | 24 | 97 | const | -0.40877 | 1.0235 | 0.68961 |
| Joint-release period | dissent_hawkish + dissent_dovish | 24 | 97 | surprise | 0.4782 | 0.1821 | 0.0086391 |
| Joint-release period | dissent_hawkish + dissent_dovish | 24 | 97 | dissent_hawkish | 0.43028 | 0.72565 | 0.55321 |
| Joint-release period | dissent_hawkish + dissent_dovish | 24 | 97 | dissent_dovish | -1.5932 | 0.75819 | 0.035612 |
| Joint-release period | internal_split + external_split | 24 | 97 | const | -1.1437 | 0.77336 | 0.13917 |
| Joint-release period | internal_split + external_split | 24 | 97 | surprise | 0.46622 | 0.18399 | 0.011281 |
| Joint-release period | internal_split + external_split | 24 | 97 | internal_split | 1.8954 | 1.3057 | 0.14659 |
| Joint-release period | internal_split + external_split | 24 | 97 | external_split | 0.54919 | 0.781 | 0.48194 |
| Scheduled | split | 6 | 95 | const | -0.15912 | 0.38296 | 0.67777 |
| Scheduled | split | 6 | 95 | surprise | 1.0133 | 0.12353 | 2.3519e-16 |
| Scheduled | split | 6 | 95 | split | 0.93827 | 0.27278 | 0.00058246 |
| Scheduled | dissent_hawkish + dissent_dovish | 6 | 95 | const | -0.0811 | 0.57295 | 0.88744 |
| Scheduled | dissent_hawkish + dissent_dovish | 6 | 95 | surprise | 1.0111 | 0.12669 | 1.4515e-15 |
| Scheduled | dissent_hawkish + dissent_dovish | 6 | 95 | dissent_hawkish | 0.88877 | 0.46169 | 0.054223 |
| Scheduled | dissent_hawkish + dissent_dovish | 6 | 95 | dissent_dovish | -1.0049 | 0.35139 | 0.0042414 |
| Scheduled | internal_split + external_split | 6 | 95 | const | -0.1373 | 0.38288 | 0.71989 |
| Scheduled | internal_split + external_split | 6 | 95 | surprise | 0.99809 | 0.12328 | 5.6735e-16 |
| Scheduled | internal_split + external_split | 6 | 95 | internal_split | 1.6223 | 0.71261 | 0.022812 |
| Scheduled | internal_split + external_split | 6 | 95 | external_split | 0.68689 | 0.41288 | 0.096179 |
| Scheduled | split | 12 | 95 | const | -0.48178 | 0.62029 | 0.43734 |
| Scheduled | split | 12 | 95 | surprise | 0.87146 | 0.18422 | 2.2404e-06 |
| Scheduled | split | 12 | 95 | split | 1.1643 | 0.38908 | 0.0027678 |
| Scheduled | dissent_hawkish + dissent_dovish | 12 | 95 | const | -0.2433 | 0.93953 | 0.79566 |
| Scheduled | dissent_hawkish + dissent_dovish | 12 | 95 | surprise | 0.86484 | 0.189 | 4.7425e-06 |
| Scheduled | dissent_hawkish + dissent_dovish | 12 | 95 | dissent_hawkish | 1.013 | 0.66725 | 0.12898 |
| Scheduled | dissent_hawkish + dissent_dovish | 12 | 95 | dissent_dovish | -1.3678 | 0.57431 | 0.017236 |
| Scheduled | internal_split + external_split | 12 | 95 | const | -0.454 | 0.62663 | 0.46875 |
| Scheduled | internal_split + external_split | 12 | 95 | surprise | 0.85209 | 0.18718 | 5.3085e-06 |
| Scheduled | internal_split + external_split | 12 | 95 | internal_split | 2.035 | 1.0537 | 0.053444 |
| Scheduled | internal_split + external_split | 12 | 95 | external_split | 0.84429 | 0.62805 | 0.17885 |
| Scheduled | split | 24 | 95 | const | -1.2616 | 0.78161 | 0.10651 |
| Scheduled | split | 24 | 95 | surprise | 0.61661 | 0.24401 | 0.011504 |
| Scheduled | split | 24 | 95 | split | 1.071 | 0.46334 | 0.0208 |
| Scheduled | dissent_hawkish + dissent_dovish | 24 | 95 | const | -0.56352 | 1.0687 | 0.598 |
| Scheduled | dissent_hawkish + dissent_dovish | 24 | 95 | surprise | 0.59724 | 0.25218 | 0.017868 |
| Scheduled | dissent_hawkish + dissent_dovish | 24 | 95 | dissent_hawkish | 0.62815 | 0.74912 | 0.40175 |
| Scheduled | dissent_hawkish + dissent_dovish | 24 | 95 | dissent_dovish | -1.6668 | 0.77716 | 0.031976 |
| Scheduled | internal_split + external_split | 24 | 95 | const | -1.2341 | 0.79925 | 0.12258 |
| Scheduled | internal_split + external_split | 24 | 95 | surprise | 0.59744 | 0.2524 | 0.017933 |
| Scheduled | internal_split + external_split | 24 | 95 | internal_split | 1.9328 | 1.2941 | 0.1353 |
| Scheduled | internal_split + external_split | 24 | 95 | external_split | 0.75437 | 0.82299 | 0.35934 |
| Pre-2008 decision day (historical check) | split | 6 | 0 | const | — | — | — |
| Pre-2008 decision day (historical check) | split | 6 | 0 | surprise | — | — | — |
| Pre-2008 decision day (historical check) | split | 6 | 0 | split | — | — | — |
| Pre-2008 decision day (historical check) | dissent_hawkish + dissent_dovish | 6 | 0 | const | — | — | — |
| Pre-2008 decision day (historical check) | dissent_hawkish + dissent_dovish | 6 | 0 | surprise | — | — | — |
| Pre-2008 decision day (historical check) | dissent_hawkish + dissent_dovish | 6 | 0 | dissent_hawkish | — | — | — |
| Pre-2008 decision day (historical check) | dissent_hawkish + dissent_dovish | 6 | 0 | dissent_dovish | — | — | — |
| Pre-2008 decision day (historical check) | internal_split + external_split | 6 | 0 | const | — | — | — |
| Pre-2008 decision day (historical check) | internal_split + external_split | 6 | 0 | surprise | — | — | — |
| Pre-2008 decision day (historical check) | internal_split + external_split | 6 | 0 | internal_split | — | — | — |
| Pre-2008 decision day (historical check) | internal_split + external_split | 6 | 0 | external_split | — | — | — |
| Pre-2008 decision day (historical check) | split | 12 | 0 | const | — | — | — |
| Pre-2008 decision day (historical check) | split | 12 | 0 | surprise | — | — | — |
| Pre-2008 decision day (historical check) | split | 12 | 0 | split | — | — | — |
| Pre-2008 decision day (historical check) | dissent_hawkish + dissent_dovish | 12 | 0 | const | — | — | — |
| Pre-2008 decision day (historical check) | dissent_hawkish + dissent_dovish | 12 | 0 | surprise | — | — | — |
| Pre-2008 decision day (historical check) | dissent_hawkish + dissent_dovish | 12 | 0 | dissent_hawkish | — | — | — |
| Pre-2008 decision day (historical check) | dissent_hawkish + dissent_dovish | 12 | 0 | dissent_dovish | — | — | — |
| Pre-2008 decision day (historical check) | internal_split + external_split | 12 | 0 | const | — | — | — |
| Pre-2008 decision day (historical check) | internal_split + external_split | 12 | 0 | surprise | — | — | — |
| Pre-2008 decision day (historical check) | internal_split + external_split | 12 | 0 | internal_split | — | — | — |
| Pre-2008 decision day (historical check) | internal_split + external_split | 12 | 0 | external_split | — | — | — |
| Pre-2008 decision day (historical check) | split | 24 | 0 | const | — | — | — |
| Pre-2008 decision day (historical check) | split | 24 | 0 | surprise | — | — | — |
| Pre-2008 decision day (historical check) | split | 24 | 0 | split | — | — | — |
| Pre-2008 decision day (historical check) | dissent_hawkish + dissent_dovish | 24 | 0 | const | — | — | — |
| Pre-2008 decision day (historical check) | dissent_hawkish + dissent_dovish | 24 | 0 | surprise | — | — | — |
| Pre-2008 decision day (historical check) | dissent_hawkish + dissent_dovish | 24 | 0 | dissent_hawkish | — | — | — |
| Pre-2008 decision day (historical check) | dissent_hawkish + dissent_dovish | 24 | 0 | dissent_dovish | — | — | — |
| Pre-2008 decision day (historical check) | internal_split + external_split | 24 | 0 | const | — | — | — |
| Pre-2008 decision day (historical check) | internal_split + external_split | 24 | 0 | surprise | — | — | — |
| Pre-2008 decision day (historical check) | internal_split + external_split | 24 | 0 | internal_split | — | — | — |
| Pre-2008 decision day (historical check) | internal_split + external_split | 24 | 0 | external_split | — | — | — |
| Post-2008 decision day (includes delayed votes) | split | 6 | 176 | const | -0.074026 | 0.23433 | 0.75207 |
| Post-2008 decision day (includes delayed votes) | split | 6 | 176 | surprise | 0.83216 | 0.12576 | 3.6673e-11 |
| Post-2008 decision day (includes delayed votes) | split | 6 | 176 | split | 0.56717 | 0.24478 | 0.020498 |
| Post-2008 decision day (includes delayed votes) | dissent_hawkish + dissent_dovish | 6 | 176 | const | 0.10293 | 0.2807 | 0.71385 |
| Post-2008 decision day (includes delayed votes) | dissent_hawkish + dissent_dovish | 6 | 176 | surprise | 0.82993 | 0.1254 | 3.6296e-11 |
| Post-2008 decision day (includes delayed votes) | dissent_hawkish + dissent_dovish | 6 | 176 | dissent_hawkish | 0.42104 | 0.34671 | 0.2246 |
| Post-2008 decision day (includes delayed votes) | dissent_hawkish + dissent_dovish | 6 | 176 | dissent_dovish | -0.83175 | 0.29825 | 0.0052907 |
| Post-2008 decision day (includes delayed votes) | internal_split + external_split | 6 | 176 | const | -0.049898 | 0.23344 | 0.83074 |
| Post-2008 decision day (includes delayed votes) | internal_split + external_split | 6 | 176 | surprise | 0.82497 | 0.12426 | 3.163e-11 |
| Post-2008 decision day (includes delayed votes) | internal_split + external_split | 6 | 176 | internal_split | 1.3966 | 0.65382 | 0.032677 |
| Post-2008 decision day (includes delayed votes) | internal_split + external_split | 6 | 176 | external_split | 0.29181 | 0.34576 | 0.39869 |
| Post-2008 decision day (includes delayed votes) | split | 12 | 176 | const | -0.31976 | 0.36742 | 0.38414 |
| Post-2008 decision day (includes delayed votes) | split | 12 | 176 | surprise | 0.67928 | 0.14844 | 4.7397e-06 |
| Post-2008 decision day (includes delayed votes) | split | 12 | 176 | split | 0.72084 | 0.32655 | 0.027284 |
| Post-2008 decision day (includes delayed votes) | dissent_hawkish + dissent_dovish | 12 | 176 | const | -0.013653 | 0.44103 | 0.9753 |
| Post-2008 decision day (includes delayed votes) | dissent_hawkish + dissent_dovish | 12 | 176 | surprise | 0.67542 | 0.14835 | 5.2878e-06 |
| Post-2008 decision day (includes delayed votes) | dissent_hawkish + dissent_dovish | 12 | 176 | dissent_hawkish | 0.46806 | 0.4696 | 0.3189 |
| Post-2008 decision day (includes delayed votes) | dissent_hawkish + dissent_dovish | 12 | 176 | dissent_dovish | -1.1785 | 0.46341 | 0.010985 |
| Post-2008 decision day (includes delayed votes) | internal_split + external_split | 12 | 176 | const | -0.28857 | 0.37088 | 0.43653 |
| Post-2008 decision day (includes delayed votes) | internal_split + external_split | 12 | 176 | surprise | 0.66998 | 0.14717 | 5.3011e-06 |
| Post-2008 decision day (includes delayed votes) | internal_split + external_split | 12 | 176 | internal_split | 1.793 | 0.9483 | 0.058656 |
| Post-2008 decision day (includes delayed votes) | internal_split + external_split | 12 | 176 | external_split | 0.36489 | 0.49622 | 0.46213 |
| Post-2008 decision day (includes delayed votes) | split | 24 | 176 | const | -0.73074 | 0.47383 | 0.12302 |
| Post-2008 decision day (includes delayed votes) | split | 24 | 176 | surprise | 0.44709 | 0.16464 | 0.0066169 |
| Post-2008 decision day (includes delayed votes) | split | 24 | 176 | split | 0.64512 | 0.37765 | 0.087586 |
| Post-2008 decision day (includes delayed votes) | dissent_hawkish + dissent_dovish | 24 | 176 | const | -0.043457 | 0.51508 | 0.93276 |
| Post-2008 decision day (includes delayed votes) | dissent_hawkish + dissent_dovish | 24 | 176 | surprise | 0.43843 | 0.1655 | 0.0080713 |
| Post-2008 decision day (includes delayed votes) | dissent_hawkish + dissent_dovish | 24 | 176 | dissent_hawkish | 0.077564 | 0.51372 | 0.87999 |
| Post-2008 decision day (includes delayed votes) | dissent_hawkish + dissent_dovish | 24 | 176 | dissent_dovish | -1.6727 | 0.66595 | 0.012011 |
| Post-2008 decision day (includes delayed votes) | internal_split + external_split | 24 | 176 | const | -0.70263 | 0.48597 | 0.14823 |
| Post-2008 decision day (includes delayed votes) | internal_split + external_split | 24 | 176 | surprise | 0.43871 | 0.16515 | 0.0078976 |
| Post-2008 decision day (includes delayed votes) | internal_split + external_split | 24 | 176 | internal_split | 1.6113 | 1.1671 | 0.1674 |
| Post-2008 decision day (includes delayed votes) | internal_split + external_split | 24 | 176 | external_split | 0.32435 | 0.63494 | 0.60947 |
| Outside floor band | split | 6 | 70 | const | -0.17439 | 0.50943 | 0.73212 |
| Outside floor band | split | 6 | 70 | surprise | 0.95543 | 0.13079 | 2.7735e-13 |
| Outside floor band | split | 6 | 70 | split | 0.89308 | 0.29576 | 0.0025307 |
| Outside floor band | dissent_hawkish + dissent_dovish | 6 | 70 | const | -0.13753 | 0.98226 | 0.88865 |
| Outside floor band | dissent_hawkish + dissent_dovish | 6 | 70 | surprise | 0.95435 | 0.13711 | 3.3939e-12 |
| Outside floor band | dissent_hawkish + dissent_dovish | 6 | 70 | dissent_hawkish | 0.87353 | 0.58584 | 0.13594 |
| Outside floor band | dissent_hawkish + dissent_dovish | 6 | 70 | dissent_dovish | -0.91719 | 0.46089 | 0.046585 |
| Outside floor band | internal_split + external_split | 6 | 70 | const | -0.15218 | 0.5037 | 0.76257 |
| Outside floor band | internal_split + external_split | 6 | 70 | surprise | 0.9182 | 0.1224 | 6.2922e-14 |
| Outside floor band | internal_split + external_split | 6 | 70 | internal_split | 1.9045 | 0.71452 | 0.0076896 |
| Outside floor band | internal_split + external_split | 6 | 70 | external_split | 0.47555 | 0.45806 | 0.29919 |
| Outside floor band | split | 12 | 70 | const | -0.59003 | 0.80614 | 0.46422 |
| Outside floor band | split | 12 | 70 | surprise | 0.75349 | 0.18068 | 3.041e-05 |
| Outside floor band | split | 12 | 70 | split | 1.0568 | 0.41805 | 0.011472 |
| Outside floor band | dissent_hawkish + dissent_dovish | 12 | 70 | const | -0.42808 | 1.5911 | 0.7879 |
| Outside floor band | dissent_hawkish + dissent_dovish | 12 | 70 | surprise | 0.74872 | 0.18955 | 7.8131e-05 |
| Outside floor band | dissent_hawkish + dissent_dovish | 12 | 70 | dissent_hawkish | 0.97092 | 0.86458 | 0.26144 |
| Outside floor band | dissent_hawkish + dissent_dovish | 12 | 70 | dissent_dovish | -1.1627 | 0.73995 | 0.11609 |
| Outside floor band | internal_split + external_split | 12 | 70 | const | -0.55676 | 0.80235 | 0.48773 |
| Outside floor band | internal_split + external_split | 12 | 70 | surprise | 0.69771 | 0.16606 | 2.6501e-05 |
| Outside floor band | internal_split + external_split | 12 | 70 | internal_split | 2.5718 | 1.0265 | 0.012235 |
| Outside floor band | internal_split + external_split | 12 | 70 | external_split | 0.43138 | 0.66473 | 0.51636 |
| Outside floor band | split | 24 | 70 | const | -1.6496 | 0.98521 | 0.094048 |
| Outside floor band | split | 24 | 70 | surprise | 0.43245 | 0.23297 | 0.063424 |
| Outside floor band | split | 24 | 70 | split | 0.86851 | 0.48407 | 0.072781 |
| Outside floor band | dissent_hawkish + dissent_dovish | 24 | 70 | const | -0.99715 | 1.7749 | 0.57426 |
| Outside floor band | dissent_hawkish + dissent_dovish | 24 | 70 | surprise | 0.41323 | 0.24492 | 0.091566 |
| Outside floor band | dissent_hawkish + dissent_dovish | 24 | 70 | dissent_hawkish | 0.52247 | 0.95789 | 0.58545 |
| Outside floor band | dissent_hawkish + dissent_dovish | 24 | 70 | dissent_dovish | -1.2954 | 0.91098 | 0.15504 |
| Outside floor band | internal_split + external_split | 24 | 70 | const | -1.6083 | 0.98798 | 0.10355 |
| Outside floor band | internal_split + external_split | 24 | 70 | surprise | 0.36316 | 0.21904 | 0.097326 |
| Outside floor band | internal_split + external_split | 24 | 70 | internal_split | 2.7504 | 1.2289 | 0.025214 |
| Outside floor band | internal_split + external_split | 24 | 70 | external_split | 0.091633 | 0.81967 | 0.91099 |

</details>

### Next meeting

Both ordered-probit models are calibrated on an expanding window and scored on exactly the same subsequent decisions. The market predictor uses the last OIS close before the next announcement. This is a forecast at that later close. The unadjusted quote provides only an expected move, so the signed probability proxy assumes a 25 bp cut or hike versus a hold. Log loss and the three-class Brier score favour lower values.

| sample | model | n | fit_failures | log_loss | brier |
| --- | --- | --- | --- | --- | --- |
| Joint-release period | OIS alone | 60 | 0 | 0.6485 | 0.093859 |
| Joint-release period | OIS + split | 60 | 0 | 0.66984 | 0.11295 |
| Scheduled | OIS alone | 57 | 0 | 0.66253 | 0.082523 |
| Scheduled | OIS + split | 57 | 0 | 1.0833 | 0.15393 |
| Pre-2008 decision day (historical check) | OIS alone | 0 | 0 | — | — |
| Pre-2008 decision day (historical check) | OIS + split | 0 | 0 | — | — |
| Post-2008 decision day (includes delayed votes) | OIS alone | 60 | 0 | 0.6485 | 0.093859 |
| Post-2008 decision day (includes delayed votes) | OIS + split | 60 | 0 | 0.66984 | 0.11295 |
| Outside floor band | OIS alone | 33 | 0 | 0.9909 | 0.062979 |
| Outside floor band | OIS + split | 33 | 0 | 1.2889 | 0.15335 |

[Paired meeting-level probabilities and losses](../2026-11-21/tables/event_predictions.csv)

[Meeting dates, individual votes, curve moves and market predictors](../2026-11-21/tables/event_panel.csv)

## 8. Limitations and checks

- The macro series and fitted curves come from revised data. Release lags approximate what was available at each month end. Historical data vintages and executable bid–ask quotes would be needed to demonstrate real-time performance.

- Constant-maturity legs approximate par-bond carry using zero yields. BoE curve publication follows the market close. GSW is a staff research product with its own publication delay. The market-close convention abstracts from those delays.

- Treasury forward rates contain a term premium. The sub-year US inputs extrapolate the published GSW parameter curve. UK SONIA can also differ from Bank Rate and embody risk premia.

- UK archive maturities reach 25 years through 2015. SOFR starts in April 2018. Each portfolio’s day count shows its available history. A zero-day training period yields no performance estimate.

- Simultaneous announcements prevent causal attribution to votes alone. Before August 2015, votes were typically published later. Decision-day regressions covering that period are historical checks. The OIS archive starts in 2009 and has zero pre-2008 meeting observations.

- A one-month OIS quote cannot identify three decision probabilities on its own. The forecast uses a fixed move-size assumption and ordered-probit calibration. Emergency meeting dates may have been unknown at the preceding close. The scheduled-only row excludes them.

- Structural Taylor coefficients become poorly identified when rate smoothing approaches one. Unconstrained parameters and negative or unusually large rule forecasts remain in the results.

- Daily fit RMSE exceeded 5 bp on UK 20 of 6,794, US 0 of 6,721 dates.

### Acceptance benchmarks

| Measure | Actual | Target | Status |
| --- | --- | --- | --- |
| UK NSS (s) | 9.0807 | <60 | Passed |
| UK rolling PCA (s) | 0.20084 | <30 | Passed |
| UK median fit RMSE (bp) | 0.67793 | <3 | Passed |
| US median absolute error (bp) | 1.4466e-06 | <1 | Passed |
| US 99th-percentile error (bp) | 1.9026 | <3 | Passed |
| Offline tests (s) | 10.526 | <60 | Passed |
| macro line coverage (%) | 97.059 | ≥85 | Passed |
| curves line coverage (%) | 100 | ≥85 | Passed |
| rv line coverage (%) | 98.601 | ≥85 | Passed |
| events line coverage (%) | 96.104 | ≥85 | Passed |
| Cached pipeline (s) | 58.328 | <600 | Passed |

29 tests, 0 failures or errors.

| Stage | Seconds |
| --- | --- |
| fetch | 0.16376 |
| build | 19.68 |
| taylor | 1.1435 |
| path | 3.1336 |
| curves | 27.352 |
| backtest | 1.9454 |
| events | 1.2146 |
| report | 3.6738 |
| all | 58.328 |

Full-precision machine-readable tables accompany this report. The input manifest records retrieval times, source URLs and SHA-256 hashes.

[Run settings](../2026-11-21/default.yaml) · [Source manifest](../2026-11-21/manifest.json) · [Model definitions](../2026-11-21/METHODS.md) · [Source notes](../2026-11-21/DATA_NOTES.md)
