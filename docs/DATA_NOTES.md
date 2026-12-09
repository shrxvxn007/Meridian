# Data notes

## Verification on 21 November 2026

The official BoE, ONS, FRED, Federal Reserve Board and Atlanta Fed downloads were retrieved and their contents inspected. The default run uses the files available on that date. The Atlanta Fed file was checked separately for the optional shadow-rate mode. The local shell could not resolve external hosts, so this run imported official browser downloads through the manual-file path. The equivalent short programmatic URL for every input is in the catalogue below. An unattended first download from a fresh machine remains a separate verification step.

The raw cache keeps the original bytes and a SHA-256 manifest. Each entry records a retrieval time, the configured source URL and whether the bytes were imported manually. A same-day revision receives a separate name if its contents differ. A successful refresh retains previous dated files. On an ordinary run Meridian checks the recorded hashes. A replacement placed at the documented manual path is imported on the next fetch.

## Sources and manual filenames

| Data or series identifiers | Manual path | Download |
| --- | --- | --- |
| IUDBEDR, IUDSOIA · daily | `data/raw/boe/uk_rates.csv` | [Official file](https://www.bankofengland.co.uk/boeapps/database/_iadb-fromshowcolumns.asp?csv.x=yes&Datefrom=01/Jan/1980&Dateto=now&SeriesCodes=IUDBEDR,IUDSOIA&CSVF=TN&UsingCodes=Y) |
| Nominal gilt spot and forward · daily archive | `data/raw/boe/glcnominalddata.zip` | [Official file](https://www.bankofengland.co.uk/-/media/boe/files/statistics/yield-curves/glcnominalddata.zip) |
| SONIA spot and forward · daily archive | `data/raw/boe/oisddata.zip` | [Official file](https://www.bankofengland.co.uk/-/media/boe/files/statistics/yield-curves/oisddata.zip) |
| Nominal gilt and SONIA · current month | `data/raw/boe/latest-yield-curve-data.zip` | [Official file](https://www.bankofengland.co.uk/-/media/boe/files/statistics/yield-curves/latest-yield-curve-data.zip) |
| Individual Bank Rate votes · per announcement | `data/raw/boe/mpcvoting.xlsx` | [Official file](https://www.bankofengland.co.uk/-/media/boe/files/monetary-policy-summary-and-minutes/mpcvoting.xlsx) |
| D7G7 / MM23 · monthly annual rate | `data/raw/ons/D7G7.csv` | [Official file](https://www.ons.gov.uk/generator?format=csv&uri=/economy/inflationandpriceindices/timeseries/d7g7/mm23) |
| MGSX / LMS · monthly, centred | `data/raw/ons/MGSX.csv` | [Official file](https://www.ons.gov.uk/generator?format=csv&uri=/employmentandlabourmarket/peoplenotinwork/unemployment/timeseries/mgsx/lms) |
| ABMI / QNA · quarterly | `data/raw/ons/ABMI.csv` | [Official file](https://www.ons.gov.uk/generator?format=csv&uri=/economy/grossdomesticproductgdp/timeseries/abmi/qna) |
| GSW BETA0–3, TAU1–2, SVENY01–30 · daily | `data/raw/fed/feds200628.csv` | [Official file](https://www.federalreserve.gov/data/yield-curve-tables/feds200628.csv) |
| DFF, DFEDTARU, DFEDTARL, DFEDTAR, SOFR · daily | `data/raw/fred/us_rates.zip` | [Official file](https://fred.stlouisfed.org/graph/fredgraph.csv?id=DFF,DFEDTARU,DFEDTARL,DFEDTAR,SOFR) |
| DGS3MO, DGS6MO, DGS1, DGS2, DGS3, DGS5, DGS7, DGS10, DGS20, DGS30 · daily | `data/raw/fred/us_treasuries.csv` | [Official file](https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS3MO,DGS6MO,DGS1,DGS2,DGS3,DGS5,DGS7,DGS10,DGS20,DGS30) |
| PCEPILFE, CPIAUCSL, UNRATE · monthly | `data/raw/fred/us_monthly.csv` | [Official file](https://fred.stlouisfed.org/graph/fredgraph.csv?id=PCEPILFE,CPIAUCSL,UNRATE) |
| GDPC1, GDPPOT, NROU · quarterly | `data/raw/fred/us_quarterly.csv` | [Official file](https://fred.stlouisfed.org/graph/fredgraph.csv?id=GDPC1,GDPPOT,NROU) |
| Wu–Xia · monthly, optional | `data/raw/fed/WuXiaShadowRate.xlsx` | [Official file](https://www.atlantafed.org/-/media/Project/Atlanta/FRBA/Documents/research-and-data/data/wu-xia-shadow-federal-funds-rate/WuXiaShadowRate.xlsx) |

### Bank of England

IUDBEDR is Official Bank Rate. IUDSOIA is the daily sterling overnight index average. The IADB CSV export can append annotations and series codes to its column headers and order dates newest first. A blank recent SONIA observation is a missing fixing. [IADB directory](https://www.bankofengland.co.uk/boeapps/database/) · [SONIA benchmark](https://www.bankofengland.co.uk/markets/sonia-benchmark)

The nominal archive contains eight Excel workbooks starting in 1979. The default curve sample starts in 2000. The 2000–04 and 2005–15 long grids end at 25 years. The 2016–24 grid reaches 40 years. In the current-month ZIP the nominal and OIS workbooks sit beside real and inflation workbooks. Meridian reads the four relevant spot/forward sheets of each nominal or OIS workbook. It finds the maturity labels and ignores the info sheet, refresh formulas and empty holiday rows. The short-end sheets contain months and approximate decimal years. Integer month counts give exact relative tenors such as 1/12. The other sheets contain half-year maturities. The current-month workbook takes precedence on a same-retrieval-day overlap. [BoE daily archive and curve conventions](https://www.bankofengland.co.uk/statistics/yield-curves)

The OIS archive contains 2009–15, 2016–24 and 2025–present workbooks. The one-month spot series starts on 2 January 2009. The latest archive plus current-month files used here end on 19 November 2026. Early OIS curves stop at five years, which includes all the required MPC event-study tenors. BoE zero and instantaneous forward yields use continuous compounding. [Yield curves](https://www.bankofengland.co.uk/statistics/yield-curves)

The voting workbook contains separate sheets for Bank Rate and asset-purchase decisions. Only **Bank Rate Decisions** feeds the event study. It has member columns grouped by current and past membership, a baseline rate above the first meeting, Excel dates in column B and the implemented rate in column C. Rate cells contain fractions such as 0.0375 for 3.75%. Whitespace in member names is normalised. Absent members have blank cells. All 316 dated decisions matched the independent IADB Bank Rate observation on their recorded date, including unchanged rates. The first recorded decision is 6 June 1997 and the last is 5 November 2026. [Voting workbook and announcement process](https://www.bankofengland.co.uk/monetary-policy)

Cross-checks against announcement releases include 6 August 2015, 26 March 2020, 18 December 2025 and 5 November 2026. For example, the 5–4 cut to 3.75% was announced on 18 December 2025 after the meeting ending the previous day. On 5 November 2026 a member preferred a larger hike, so the signed dissent count was +1 even though all nine favoured an increase. The scheduled-only sensitivity excludes the special March 2020 decisions. [August 2015](https://www.bankofengland.co.uk/monetary-policy-summary-and-minutes/2015/mpc-august-2015) · [March 2020](https://www.bankofengland.co.uk/monetary-policy-summary-and-minutes/2020/march-2020) · [December 2025](https://www.bankofengland.co.uk/monetary-policy-summary-and-minutes/2025/december-2025) · [November 2026](https://www.bankofengland.co.uk/monetary-policy-summary-and-minutes/2026/november-2026/)

Votes and decisions began to be published simultaneously in August 2015. Earlier decision dates are labelled explicitly in robustness tables. Member categories are curated in the YAML file, with effective voting intervals and a dated change for Ben Broadbent. [2015 remit](https://www.bankofengland.co.uk/-/media/boe/files/letter/2015/chancellor-letter-140115.pdf) · [MPC member roles](https://www.bankofengland.co.uk/about/people/monetary-policy-committee) · [2014 annual report](https://www.bankofengland.co.uk/-/media/boe/files/annual-report/2014/boe-2014.pdf)

### Office for National Statistics

The generator CSV files include title, CDID, dataset and release metadata before the observations. Annual and quarterly aggregates can appear alongside monthly data. The parser selects the specified periodicity by the period label. D7G7/MM23 is the published annual CPI rate. MGSX/LMS is the seasonally adjusted unemployment rate for ages 16 and over. Its August 2026 label represents July–September and was published on 17 November. The default model therefore lags this centred series by three months. ABMI/QNA is seasonally adjusted real GDP in chained-volume £ millions. The QNA vintage used here ends in 2026 Q2, with later GDP estimates potentially available in other releases. [CPI](https://www.ons.gov.uk/economy/inflationandpriceindices/timeseries/d7g7/mm23) · [Unemployment](https://www.ons.gov.uk/employmentandlabourmarket/peoplenotinwork/unemployment/timeseries/mgsx/lms) · [November labour release](https://www.ons.gov.uk/employmentandlabourmarket/peopleinwork/employmentandemployeetypes/bulletins/uklabourmarket/november2026) · [GDP](https://www.ons.gov.uk/economy/grossdomesticproductgdp/timeseries/abmi/qna)

### US sources

FRED graph CSVs provide the native-frequency series in the catalogue. An export mixing seven-day federal funds data and business-day SOFR returns a ZIP of frequency-specific CSVs. The funding loader accepts either this archive or a combined CSV. When downloading manually, choose **Max** in the graph before exporting. SOFR begins on 3 April 2018. Growth in the CBO projection horizon can extend the raw date range beyond the run date, so macro joins advance only through realised policy dates. Treasury constant-maturity (par) yields are stored separately from the fitted zero curve. [FRED](https://fred.stlouisfed.org/) · [SOFR](https://fred.stlouisfed.org/series/SOFR) · [CBO natural rate](https://fred.stlouisfed.org/series/NROU)

The Board’s feds200628.csv starts with explanatory text and a convention table. The parser searches for the Date/BETA0 header, then reads BETA0–BETA3, TAU1–TAU2 and SVENY01–SVENY30. The US path is derived from **Treasury** zero yields and includes a term premium. The processed GSW snapshot ends on 13 November 2026. [GSW source and download](https://www.federalreserve.gov/data/nominal-yield-curve.htm)

The optional Wu–Xia workbook has a chart sheet and a Data sheet. Its third data column is the end-of-month shadow rate in percent. The Atlanta Fed suspended updates after the March 2022 rate increase. A missing shadow observation leaves an ineligible estimation row. [Wu–Xia shadow federal funds rate](https://www.atlantafed.org/research-and-data/data/wu-xia-shadow-federal-funds-rate)

## Frozen fixtures

The tests retain small extracts from these downloads. The curve fixture keeps original maturity metadata and observed cells. The voting fixture retains the original member headers, a preceding rate and consecutive dated decisions. Full dated inputs and their SHA-256 values remain in the local raw cache. Synthetic fixtures used for estimator recovery and look-ahead checks do not enter the research report.
