import pytest

from data.errors import DataUnavailableError
from data.sample_provider import SAMPLE_PRICES, load_metadata, load_sample, save_sample


def test_save_then_load_roundtrip(tmp_path, aligned_rows):
    prices_path = tmp_path / "prices.csv"
    metadata_path = tmp_path / "metadata.json"
    save_sample(aligned_rows, prices_path, metadata_path)
    assert load_sample(prices_path) == aligned_rows
    assert "NOT LIVE" in load_metadata(metadata_path)["warning"].upper()


def test_missing_values_survive_roundtrip(tmp_path, misaligned_rows):
    prices_path = tmp_path / "prices.csv"
    save_sample(misaligned_rows, prices_path, tmp_path / "metadata.json")
    assert load_sample(prices_path)["TTE"][1]["close"] is None


def test_load_missing_file_raises(tmp_path):
    with pytest.raises(DataUnavailableError):
        load_sample(tmp_path / "absent.csv")


@pytest.mark.skipif(not SAMPLE_PRICES.exists(), reason="sample not generated yet")
def test_repository_sample_contains_three_series():
    rows = load_sample()
    assert set(rows) == {"RNO", "TTE", "CAC40"}
    assert all(len(series) >= 200 for series in rows.values())
