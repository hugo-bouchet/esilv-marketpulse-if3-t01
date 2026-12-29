import main as entrypoint


def test_default_arguments():
    args = entrypoint.parse_args([])
    assert (args.source, args.window, args.field) == ("yahoo", "1Y", "close")


def test_main_prints_terminal_summary(monkeypatch, capsys, market_data):
    monkeypatch.setattr(entrypoint, "load_market_data", lambda source, allow_fallback: market_data)
    assert entrypoint.main(["--source", "sample"]) == 0
    assert "TotalEnergies (TTE)" in capsys.readouterr().out


def test_main_returns_error_code_when_data_is_unavailable(monkeypatch, capsys, market_data):
    market_data["rows_by_ticker"]["RNO"] = []
    monkeypatch.setattr(entrypoint, "load_market_data", lambda source, allow_fallback: market_data)
    assert entrypoint.main([]) == 1
    assert "RNO" in capsys.readouterr().err
