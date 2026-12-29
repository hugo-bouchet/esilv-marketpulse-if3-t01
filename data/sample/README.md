# Offline sample (NOT LIVE)

- `prices_sample.csv`: one row per trading session and per asset (`date,ticker,close,adj_close`)
  for `CAC40`, `RNO` and `TTE` over 1 year.
- `metadata.json`: source, extraction date and time, number of rows.

This data is a **frozen Yahoo Finance extraction** taken at the date shown in `metadata.json`.
It is used when Yahoo Finance is unavailable and it is always labelled **NOT LIVE**.
The automated tests do not depend on it (they use `tests/conftest.py`).

Regenerate it (network required): `./scripts/update_sample.sh`
