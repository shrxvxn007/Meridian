# Model definitions

Rates are in percent, maturity is in years, and a percentage point is 100 basis points (bp). UK and US P&Ls are reported separately in bp-equivalent units per unit of DV01. The configuration fixes model and portfolio choices before evaluation.

## Information dates

Monthly policy rates are the last available target rate in each completed calendar month. US policy is the target-range midpoint after December 2008 and the point target beforehand. UK inflation is headline CPI year on year. US estimation uses core PCE inflation year on year. Headline US CPI is retained in the macro table.

The available information series lag UK CPI by one month, the centred UK three-month unemployment series by three months, UK quarterly GDP by three months, US monthly series by one month and US quarterly inputs by two months. Quarterly values carry forward after that lag. The date on a forecast is its origin. Future realised data are attached only to evaluate a forecast. A missing market observation gives an unavailable gap. There is no extrapolation across missing UK tenors.

The exercise uses revised historical vintages. Release schedules sometimes changed, and historical curve estimates can also be revised. The walk-forward tests establish temporal ordering within this dataset. Exact real-time replication would require vintage inputs and the publication time of each curve.

## Economic gaps

For the UK, the default gap is −κ(u − u*), with κ = 2. The unemployment trend is the expanding-sample endpoint of the HP smoother with monthly λ = 129,600. The state consists of level and slope. Measurement variance is one and second-difference variance is 1/λ. This recursion gives the same endpoint as fitting HP separately to every prefix. The alternative uses 100 times the difference between log quarterly GDP and its one-sided trend, with quarterly λ = 1,600. The two-sided smoother enters only an independent test of the endpoint calculation.

US output gap is 100(GDPC1 − GDPPOT)/GDPPOT. US unemployment gap is UNRATE − NROU, with quarterly NROU carried forward after its release lag.

## Smoothed policy rules

The target is i* = r* + π + φπ(π − π*) + φy y. Fixed Taylor and balanced-approach benchmarks use π* = 2%, r* = 0.5% and φπ = 0.5. Their output-gap coefficients are 0.5 and 1 respectively.

The estimated reduced form regresses the policy rate on a constant, its one-month lag, inflation and the output gap. For reduced-form parameters (c, ρ, bπ, by), let d = 1 − ρ. Then φπ = bπ/d − 1, φy = by/d and r* = c/d + π*φπ. HAC covariance uses six monthly lags. The Jacobian of this transformation converts reduced-form covariance into structural standard errors.

The 120-month estimation window advances one month at a time. The default excludes target observations within 25 bp of a configured floor of 0.10% in the UK and 0% in the US. The policy lag retains its calendar position, including a prior month at the floor. An eligible window needs 36 complete observations and full column rank. With US shadow mode, available Wu–Xia observations replace the rate in floor months, including the lagged rate used in estimation. The standalone UK behaviour stays on the exclusion rule. Rates and smoothing coefficients are unconstrained. For the one-month implied rate at T, coefficients, macro inputs and starting rate come from T−1. The rule gap is actual minus implied in bp.

## Policy paths and forward rates

For each eligible month end, fit a VAR(2) to the same trailing 120 calendar months of inflation and the output gap. Iterate the smoothed rule from the observed policy rate using the VAR forecasts. The random-walk benchmark holds both macro inputs at their current levels. RMSE is reported separately for inflation and the gap against subsequent values of those same information series.

UK pricing uses the Bank’s instantaneous SONIA forward sheet wherever available. For a missing forward point the fallback computes a one-month interval forward from continuously compounded spot rates, f = (t₂z₂ − t₁z₁)/(t₂ − t₁). Maturity interpolation is within the same date and within the observed support. A month uses a single closing curve. The OIS gap is 100(market − rule), so a positive gap means the market prices higher rates.

The US market path is a Treasury-forward proxy. Use the last observed parameter row in each month, skipping blank holiday rows. Evaluate the Federal Reserve’s published GSW parameters at quarter-year boundaries, then obtain the continuously compounded forward for each 3-month bucket. Each monthly horizon uses its enclosing bucket. Treasury term premia affect this comparison. Sub-year GSW values extrapolate the fitted curve below the shortest published one-year zero-coupon yield.

At 3, 6, 12 and 24 months, regress the future change in the same-tenor spot rate on the current policy gap, both in bp. The intercept is included and Newey–West errors use h−1 lags. Realised outcomes have no role in forming trades. Figures preserve unavailable months and all estimable outcomes.

## Curve fits and principal components

The NSS basis consists of 1, L(τ,λ₁), L(τ,λ₁) − exp(−τ/λ₁), and L(τ,λ₂) − exp(−τ/λ₂), with L = (1 − exp(−τ/λ))/(τ/λ). Given two decays, weighted least squares solves all four beta coefficients. A coarse decay grid precedes L-BFGS-B refinement. Conditional bounds keep λ₂ more than 0.5 years above λ₁. The next day starts from the preceding fit and retries the grid if RMSE deteriorates by more than 50%. The default equal weighting can be replaced by inverse zero-coupon duration weighting. Missing tenors are dropped. A flat curve has a canonical zero-curvature solution.

UK daily RMSE compresses the published gilt spline. The US benchmark refits zero yields generated by the published GSW parameters on the configured grid and compares the resulting curves across all integer tenors from 2 to 30 years. A separate check compares the published parameters with the Fed’s rounded yield columns.

PCA uses the covariance of daily yield changes. At T, loadings use 504 preceding trading-day changes. Each input pillar must be observed throughout the estimation window. The current change is projected onto those loadings to give a score in bp. PC1 is positive at 10y, PC2 has 30y loading above its 2y loading, and PC3 is positive at 5y. The reference explained-variance table is explicitly in-sample. Published UK 30y data begin in 2016. The full UK grid consequently has no pre-2015 training-period PCA fly result.

## Relative value and accounting

Positive DV01 receives the tenor. The fixed fly uses (−0.5, +1, −0.5) at 2y, 5y and 10y. The PCA fly fixes the belly at +1 and solves the two-by-two wing system for zero PC1 and PC2 exposure. A singular hedge is unavailable. The default steepener receives one unit at 2y and pays one at 10y. The configurable PC1 hedge sizes the 10y leg to remove first-factor exposure.

Yield-move P&L is −w·Δy in bp. At each close, one-month roll-down is 100[y(τ) − y(τ−Δ)] from the same observed spot curve. Carry is 100(y − funding)Δ/D, where y and funding are in percent and D is par-bond modified duration, [1 − (1 + y/(100m))^(−mτ)]/(y/100) for m coupons a year. Duration tends to τ at zero yield. The backtest uses the latest prior-date overnight fixing, then scales the preceding close’s estimated carry and roll by the actual calendar interval over 365.25 days.

Classic and PCA fly z-scores use the preceding 252 fly levels. The receive-belly entry is at z ≤ −2, pay-belly at z ≥ +2. Exit at |z| ≤ 0.5 or after 60 held intervals. A position keeps its entry hedge. The carry-filtered version requires a positive signed one-month carry plus roll. With F = w·y, the spec’s receive-at-low-F convention loses on a rebound in F through the yield-move component. This sign is fixed in advance.

The monthly policy trade receives the 2s10s steepener for a 12-month gap above +25 bp, reverses below −25 bp and goes flat otherwise. Calendar-month-end signals take effect after a tradable close at which the origin date has passed. Positions chosen at a close earn only subsequent moves. A portfolio starts flat for each train/test evaluation and liquidates at its end. A break in required pricing coverage closes the evaluation block. Stale rule forecasts are discarded. Always-on PCA portfolios rebalance their hedge at each close and pay for that turnover.

Per-leg costs multiply the absolute change in DV01 by the configured one-way cost. UK tenors through 10 years cost 0.2 bp a side and longer tenors 0.4 bp. US levels are 0.1 and 0.2 bp. Results include 0×, 1×, 2× and 4× costs. Closed-day P&L is zero. Annualised mean and volatility use 252 observations per year. Positive-day hit rate conditions on an open position. Max drawdown uses the running high of additive P&L, including initial equity of zero. Calmar divides annual mean by maximum drawdown.

Each random baseline preserves trade count, holding lengths and sides within the same tradable blocks. Randomised trades use the hedge available on their own entry dates and incur the same financing and cost model. The simulation samples nonoverlapping placements, keeping consecutive same-direction trades distinguishable. Sharpe percentiles include half weight for ties, with the fixed seed in the configuration. Test-period parameters are untouched. The unit-DV01 constant-maturity structures approximate bonds or swaps. Bid–ask execution, intraday publication delays and financing specific to an actual security can change realised returns.

## MPC identification and forecasting

The event date is the announcement date recorded in the Bank Rate vote sheet. Votes are preferred rate levels. A dovish dissent is strictly below the adopted rate and a hawkish dissent strictly above it. These counts can differ from the counts for a cut, hold or hike relative to the preceding meeting. Split is hawkish minus dovish. Historical appointments supply the internal/external comparison. Ben Broadbent changes category in July 2014.

The event window is the preceding available curve close to the announcement-day close. The one-month change is a decision-surprise proxy. Regress each 6-, 12- and 24-month OIS change on this proxy and the split, with an intercept and HC1 errors. Additional specifications separate hawkish and dovish votes and internal and external splits. A vote, policy statement and other news can all affect the control and the dependent variable. The coefficient is a conditional association.

The primary specification begins with simultaneous minutes on 6 August 2015. Historical decision-day checks are labelled separately. Robustness includes scheduled-only announcements, pre-/post-2008 decision days and exclusion of the configured floor band. There is no pre-2008 SONIA curve in these files.

For forecasting, the current split is paired with the next decision in the original chronological sequence, even when the analysis later filters a sample. The OIS predictor is observed at the last available close before that next release. Convert the one-month continuous zero to a simple annualised rate, subtract the latest previously published SONIA fixing and divide by the fraction of the coming month after the decision. Normalise the expected move by 25 bp and cap it at ±1. This signed proxy corresponds to an adjacent hold/move assumption. It cannot distinguish all possible sizes and directions or remove all risk premia.

The ordered probit uses categories cut, hold and hike, two ordered thresholds and market-only or market-plus-split predictors. The fixed, small slope penalty stabilises separated samples. The initial fit needs 36 observations and all three outcomes. Each subsequent fit uses only decisions public by its quote date. Scoring uses paired predictions from the two models. Multiclass Brier is the sum of the three squared probability errors. Log loss is the negative natural logarithm of the realised category probability. An emergency announcement may be known only in hindsight, so the scheduled-only score drops pairs involving an emergency.
