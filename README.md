# MarketPulse: Renault and TotalEnergies vs the CAC 40

[![Release](https://github.com/hugo-bouchet/esilv-marketpulse-if3-t01/actions/workflows/release.yml/badge.svg?branch=main)](https://github.com/hugo-bouchet/esilv-marketpulse-if3-t01/actions/workflows/release.yml)
![Python 3.12](https://img.shields.io/badge/python-3.12-3776AB)
![Dash](https://img.shields.io/badge/dashboard-Dash-008DE5)

Final project of the **Python, Git, Linux** course (ESILV A4 Financial Engineering), group IF3, team T01.

MarketPulse downloads one year of daily prices for **two CAC 40 stocks** and **their benchmark
index**, aligns them on the same dates, computes returns, period performance, base 100 and
performance gaps, then shows the result in the terminal and in an interactive **Dash dashboard**
that answers the question in one sentence.

> **Financial question:** over the last year, did Renault and TotalEnergies do better or worse than
> the CAC 40, and by how many points?

![MarketPulse dashboard](docs/dashboard.png)

Project scope: [docs/PROJECT_SCOPE.md](docs/PROJECT_SCOPE.md)
Evidence file: [docs/EVIDENCE.md](docs/EVIDENCE.md)
Contribution rules: [CONTRIBUTING.md](CONTRIBUTING.md)

## Investment universe

| Role | Asset | Ticker | Yahoo symbol | Exchange | Unit |
|---|---|---|---|---|---|
| Benchmark index | CAC 40 | `CAC40` | `^FCHI` | Euronext Paris | points |
| Instrument A | Renault | `RNO` | `RNO.PA` | Euronext Paris | EUR |
| Instrument B | TotalEnergies | `TTE` | `TTE.PA` | Euronext Paris | EUR |

Period: rolling 1 year. Frequency: daily (Euronext Paris trading sessions).

## Quick start (Linux, WSL or GitHub Codespaces)

Requirements: Python 3.12 (or newer) and Git. No account, no API key, no secret.

```bash
git clone https://github.com/hugo-bouchet/esilv-marketpulse-if3-t01.git
cd esilv-marketpulse-if3-t01
./scripts/setup.sh              # creates .venv and installs requirements.txt
source .venv/bin/activate       # repeat in every new terminal
python src/main.py              # summary in the terminal
./scripts/run_dashboard.sh      # dashboard on http://127.0.0.1:8050 (Ctrl+C to stop)
```

Without the script: `python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt`.

## Useful commands

| Command | Effect |
|---|---|
| `python src/main.py` | Terminal summary, Yahoo LIVE data (automatic fallback to the sample) |
| `python src/main.py --source sample` | Uses only the offline sample (no network) |
| `python src/main.py --window 6M` | Analysis window: `1M`, `3M`, `6M`, `YTD`, `1Y` |
| `python src/main.py --field adj_close` | Prices adjusted for dividends instead of `Close` |
| `python src/main.py --no-fallback` | Fails instead of switching to the sample |
| `python src/main.py --dashboard` | Starts the Dash dashboard (`--port 8051` to change the port) |
| `./scripts/check.sh` | Runs the CI locally: `ruff check`, `ruff format --check`, `pytest -q` |
| `./scripts/update_sample.sh` | Regenerates the offline sample from Yahoo Finance |

## Data sources: LIVE or sample

- **LIVE**: Yahoo Finance through the community library `yfinance` (not an official API).
  The source and the retrieval time are displayed.
- **Offline sample**: `data/sample/prices_sample.csv`, a frozen Yahoo extraction whose date is
  stored in `data/sample/metadata.json`. Used when Yahoo does not answer, or with `--source sample`.
  It is **always labelled NOT LIVE**.
- **Tests**: deterministic synthetic data in `tests/conftest.py`, no network call.

## Methodology

1. **Acquisition**: one canonical row per session `{date, ticker, close, adj_close}`.
2. **Quality**: a missing, NaN or <= 0 price is dropped; a duplicated date is reported. Nothing is invented.
3. **Alignment**: only the dates common to the three series are kept; the excluded dates are
   listed in the warnings.
4. **Calculations** (`src/analytics/performance.py`), in %:
   - daily return `r_t = (P_t / P_(t-1) - 1) x 100`;
   - period return `(P_end / P_start - 1) x 100`;
   - base 100 `100 x P_t / P_start` (first point = 100);
   - gap vs CAC 40 = instrument return - index return (percentage points).
5. **Presentation**: the terminal and the dashboard read the same snapshot; no calculation is
   repeated in the presentation layer. Both end with the same answer sentence, built from the
   gaps (`headline()` in `src/app/snapshot.py`).

`Close` is used by default because the CAC 40 is a price index (dividends are not reinvested).
`Adj Close` is available as an option: it includes dividends and therefore favours the stocks
against the price index.

## Tests and quality

```bash
./scripts/check.sh     # or: ruff check . && ruff format --check . && pytest -q
```

The tests cover the three series, misaligned dates, missing dates and prices, base 100, returns,
gaps vs the index, the offline fallback, the Yahoo provider (mocked, no network), the terminal
output and the dashboard.

## Continuous integration and versions

- `.github/workflows/ci.yml`: on every Pull Request, a `lint` job (ruff) then a `test` job (pytest)
  on Ubuntu with Python 3.12, with no secret and no call to Yahoo.
- `.github/workflows/release.yml`: on every merge into `main`, runs the CI again, computes the next
  SemVer version (`scripts/next_version.sh`, from the Conventional Commits), creates an annotated
  tag and a GitHub Release. It can also be run manually (Actions tab) to publish a given version.
- `main` is protected: Pull Request, approved review and green `lint` + `test` checks are required.

## Architecture

```text
src/
├── main.py                 entry point (terminal or --dashboard)
├── data/                   universe, Yahoo, sample, quality checks
├── analytics/              alignment and performance (pure functions)
└── app/                    snapshot, terminal, figures, Dash dashboard
tests/                      deterministic pytest tests
scripts/                    setup, check, run_dashboard, update_sample, next_version
docs/                       project scope, evidence file
data/sample/                offline sample (NOT LIVE)
.github/                    CI/Release workflows, Issue and PR templates
```

## Known limitations

- `yfinance` is not an official API: Yahoo may rate-limit requests or change its format.
  The fallback to the sample guarantees that the app starts, but with NOT LIVE data.
- When run during a trading session, the application receives a provisional last price.
- Comparing `Adj Close` with the CAC 40 (a price index) is not perfectly consistent.
- The dashboard uses Dash's development server: local use only.
- No risk indicators (volatility, drawdown, Sharpe): out of scope.

## Team

| Member | GitHub | Main contributions |
|---|---|---|
| Hugo Bouchet (team lead) | @hugo-bouchet | Foundations, CI/CD and versions, snapshot and terminal, final integration |
| Romain Lardillat | @Fanto66 | Project scope, Yahoo provider, quality checks and sample, figures and KPIs |
| Jules Matignon | @jeezip92 | Alignment, performance calculations, Dash dashboard, README |
