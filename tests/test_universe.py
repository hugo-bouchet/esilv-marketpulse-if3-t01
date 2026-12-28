from data.universe import ASSETS, BENCHMARK_TICKER, INSTRUMENT_TICKERS, all_tickers, get_asset


def test_universe_has_one_benchmark_and_two_distinct_instruments():
    assert BENCHMARK_TICKER == "CAC40"
    assert len(set(INSTRUMENT_TICKERS)) == 2
    assert BENCHMARK_TICKER not in INSTRUMENT_TICKERS


def test_apple_is_excluded_from_final_project():
    symbols = {asset["yahoo_symbol"] for asset in ASSETS.values()}
    assert "AAPL" not in INSTRUMENT_TICKERS
    assert "AAPL" not in symbols


def test_every_asset_documents_source_and_exchange():
    for ticker in all_tickers():
        asset = get_asset(ticker)
        assert asset["yahoo_symbol"]
        assert asset["exchange"] == "Euronext Paris"
        assert asset["currency"] == "EUR"
