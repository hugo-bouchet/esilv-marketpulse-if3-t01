# Initial project scope: MarketPulse IF3-T01

| Item | Value |
|---|---|
| Project | MarketPulse: Renault and TotalEnergies vs the CAC 40 |
| Repository | https://github.com/hugo-bouchet/esilv-marketpulse-if3-t01 |
| Document version | 1.0 |
| Written on | 28/12/2026 |
| Team approval | Written by @Fanto66, approved by @hugo-bouchet on 28/12/2026 (review of the PR "docs: add initial project scope"); @jeezip92 confirms it in a comment on #1 before starting #8 |

## 1. Team and roles

| Member | GitHub | Role | Main area |
|---|---|---|---|
| Hugo Bouchet | @hugo-bouchet | Team lead, repository owner | Foundations, CI/CD, orchestration (snapshot, terminal), release |
| Romain Lardillat | @Fanto66 | Developer | Project scope, data layer (Yahoo, sample, quality checks), dashboard figures |
| Jules Matignon | @jeezip92 | Developer | Analytics (alignment, performance), Dash dashboard, README |

The team lead coordinates but is not the only developer: every member develops features,
reviews the others' work and can explain their own code.
Each member develops 4 to 5 Issues and reviews 4 to 5; the developer and the reviewer of a PR are
always two different people (details in the backlog, section 7).

## 2. Financial question and target audience

**Question:** over the last year, did Renault and TotalEnergies do better or worse than the
CAC 40, and by how many percentage points?

**Why these two assets against this index?**
- Both are CAC 40 constituents from opposite sectors: automotive (Renault, a cyclical stock,
  sensitive to consumption, interest rates and the electric transition) and energy (TotalEnergies,
  sensitive to oil and gas prices, with a high dividend).
- The three series are listed on the same exchange (Euronext Paris), in the same currency (EUR) and
  with the same trading calendar: the comparison is distorted neither by FX nor by time zones.
- The index is the natural benchmark of an investor in French equities: beating the CAC 40 is the
  reference objective of active management.

**Target audience:** students and junior analysts, retail investors who want to position two
CAC 40 stocks against the Paris market.

## 3. Universe: index and instruments

| Role | Name | Canonical ticker | Yahoo symbol | ISIN | Exchange | Currency / unit | Link with the index |
|---|---|---|---|---|---|---|---|
| Benchmark index | CAC 40 | `CAC40` | `^FCHI` | FR0003500008 | Euronext Paris | points | Benchmark |
| Instrument A | Renault | `RNO` | `RNO.PA` | FR0000131906 | Euronext Paris | EUR | CAC 40 constituent (automotive) |
| Instrument B | TotalEnergies | `TTE` | `TTE.PA` | FR0000120271 | Euronext Paris | EUR | CAC 40 constituent (energy) |

- Apple (AAPL), used in the labs, is excluded (an automated test checks it).
- The canonical tickers are the only identifiers used by analytics and by the application; the
  Yahoo symbols stay in the data layer (`src/data/`).
- **Source:** Yahoo Finance through the community library `yfinance` (not an official API).
  Availability checked on 28/12/2026: about 255 sessions over 1 year for each of the three series.
- **Bloomberg:** not used (access and licences not guaranteed). Explicitly excluded.

## 4. Period, frequency, price fields and assumptions

| Parameter | Choice |
|---|---|
| Period | Rolling 1 year up to the run date (`period="1y"`) |
| Frequency | Daily (`interval="1d"`), Euronext Paris sessions |
| Default field | `Close`: close adjusted for stock splits, without dividends |
| Optional field | `Adj Close`: close adjusted for dividends |
| Date format | `YYYY-MM-DD`, session date in Paris |

**Financial assumptions:**
- The CAC 40 (`^FCHI`) is a price index: dividends are not reinvested. For a consistent
  comparison, the default view uses `Close` for the three series (price return).
- `Adj Close` includes dividends (TotalEnergies pays a high dividend). Comparing `Adj Close` with a
  price index overstates the gap: the option exists but is flagged as such.
- Simple daily return: `r_t = P_t / P_(t-1) - 1`. Period return: `P_end / P_start - 1`.
  Base 100: `100 x P_t / P_start`. Gap vs the index: instrument return minus index return,
  in percentage points.

**Non-trading days, missing dates, missing values:**
- Weekends and Euronext holidays: no row exists, so these are not gaps.
- A date present in one series but not in another: only the **dates common to the three series**
  are kept (intersection). The dropped dates are listed and reported to the user.
- Missing, NaN, zero or negative price: the row is dropped by the quality checks and reported.
- Duplicated date: the last value received is kept and the anomaly is reported.
- **No value is ever invented** (no interpolation, no carry-forward of the previous day), because a
  fictitious price would create a fictitious return.
- When run during a trading session, the application receives a provisional (intraday) last price.

**Availability:** if Yahoo Finance does not answer, the application falls back to an **offline
sample** (`data/sample/`, dated Yahoo extraction) and clearly labels it **NOT LIVE**.

## 5. KPIs, charts and Dash page

**KPIs per asset:** last price (EUR or points), return over the period (%), gap vs CAC 40
(percentage points), verdict (outperforms / underperforms).

**Charts (one chart, four views):** base 100 of the three series (default view), cumulative
return (%), performance gap vs CAC 40 (pts), daily returns (%).

**Minimum interactions:**
1. Period: 1 month, 3 months, 6 months, year to date, 1 year (base 100 recomputed at the start of
   the window).
2. Chart view (dropdown).
3. Price field: Close or Adj Close.

**Messages:** source badge (LIVE in green, NOT LIVE sample in orange), quality alerts (excluded
dates, dropped rows, incomplete history), explicit error message when the data is unavailable or
insufficient for the selected period.

**Page sketch:**

```text
+------------------------------------------------------------------------+
| MarketPulse                                                            |
| Question: did Renault and TotalEnergies beat the CAC 40?               |
| [LIVE] Yahoo Finance (retrieved ...)  or  [NOT LIVE] offline sample    |
+------------------------------------------------------------------------+
| Period (o)1M (o)3M (o)6M (o)YTD (x)1Y | View [Base 100 v] | (x)Close   |
+------------------------------------------------------------------------+
| Answer: "From ... to ..., <stock> beat the CAC 40 by x.x pts while     |
|          <other stock> lagged it by y.y pts."                          |
+----------------------+----------------------+--------------------------+
| Renault (RNO)        | TotalEnergies (TTE)  | CAC 40 (CAC40)           |
| Instrument, Euronext | Instrument, Euronext | Benchmark index          |
|   +x.xx %  (big)     |   +x.xx %  (big)     |   +x.xx %                |
| +x.xx pts vs CAC 40  | +x.xx pts vs CAC 40  | benchmark                |
+----------------------+----------------------+--------------------------+
| [alerts, if any]                                                       |
|  Chart: 3 base 100 lines, last value written at the end of each line   |
|  Period: from ... to ... (N sessions) - Frequency - Units              |
+------------------------------------------------------------------------+
| Asset | Role | Last price | Period return | Gap vs CAC 40 | Verdict    |
+------------------------------------------------------------------------+
| > Methodology and assumptions                                          |
+------------------------------------------------------------------------+
```

## 6. Architecture

```text
src/
├── main.py              entry point: terminal or dashboard (--dashboard)
├── data/                acquisition and quality (the only place where Yahoo symbols appear)
│   ├── universe.py        universe: CAC40, RNO, TTE
│   ├── yahoo_provider.py  Yahoo Finance -> canonical rows
│   ├── sample_provider.py offline sample (CSV)
│   ├── quality.py         quality checks
│   └── errors.py          DataUnavailableError
├── analytics/           pure, tested functions
│   ├── alignment.py       dates common to the three series
│   └── performance.py     returns, base 100, performance, gaps
└── app/                 presentation
    ├── snapshot.py        orchestration: one shared result
    ├── terminal.py        text output
    ├── figures.py         Plotly charts and KPIs
    └── dashboard.py       Dash application
```

Flow: `Yahoo or sample -> canonical rows -> quality -> alignment -> calculations -> snapshot ->
terminal / Dash`. Acquire once, compute once, present many times.

## 7. Backlog

Full, up-to-date backlog: https://github.com/hugo-bouchet/esilv-marketpulse-if3-t01/issues
(each Issue contains its goal, acceptance criteria, developer, reviewer and verifiable result).

| Issue | Title | Milestone | Developer | Reviewer |
|---|---|---|---|---|
| #1 | Write the initial project scope | M0 | Romain | Hugo |
| #2 | Create the project skeleton and the universe | M1 | Hugo | Romain |
| #3 | Collaboration rules and GitHub templates | M1 | Romain | Hugo |
| #4 | CI workflow: lint, then tests | M1 | Hugo | Romain |
| #5 | Release workflow: SemVer tag and GitHub Release | M1 | Hugo | Romain |
| #6 | Yahoo Finance provider to canonical rows | M2 | Romain | Hugo |
| #7 | Quality checks and offline sample | M2 | Romain | Jules |
| #8 | Align the three series on their common dates | M2 | Jules | Romain |
| #9 | Returns, base 100 and gaps vs the index | M2 | Jules | Hugo |
| #10 | Application snapshot and terminal output | M2 | Hugo | Jules |
| #11 | Plotly figures and KPI table | M3 | Romain | Jules |
| #12 | Interactive Dash dashboard | M3 | Jules | Romain |
| #13 | Reproducible README | M4 | Jules | Hugo |
| #14 | Clean-clone check, evidence and submission version | M4 | Hugo | Jules |

**Schedule:** Hugo and Romain start with the foundations and the data layer (#1 to #7).
Jules joins with the review of #7, then takes the analytics (#8, #9), the dashboard and the
README (#12, #13), and reviews #10, #11 and #14.

## 8. How to run and test

```bash
git clone https://github.com/hugo-bouchet/esilv-marketpulse-if3-t01.git
cd esilv-marketpulse-if3-t01
./scripts/setup.sh && source .venv/bin/activate
python src/main.py                    # terminal summary
python src/main.py --dashboard        # http://127.0.0.1:8050
./scripts/check.sh                    # ruff + pytest, same as the CI
```

## 9. Risks, external dependencies and exclusions

| Risk | Impact | Mitigation |
|---|---|---|
| Yahoo Finance unavailable or rate limit reached | No LIVE data | Automatic fallback to the sample, labelled NOT LIVE |
| `yfinance` API change | Acquisition code broken | Pinned versions in `requirements.txt`, isolated provider tested with a fake Yahoo |
| Misaligned dates or missing values | Wrong calculations | Quality checks, date intersection, alerts |
| Close / Adj Close misinterpretation | Biased comparison | Close by default, documented assumption |
| A member becomes unavailable | Delay | Cross reviews: every module is known by at least two people |

**External dependencies:** Yahoo Finance (network), GitHub and GitHub Actions. No secret, no API
key and no credentials are needed.

**Explicit exclusions:** Bloomberg, risk indicators (volatility, drawdown, Sharpe, correlation),
online deployment, Docker, database, currency conversion.
