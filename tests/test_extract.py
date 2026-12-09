from data_pipeline import extract


def test_extract_data(monkeypatch, sample_data):

    monkeypatch.setattr(
        extract,
        "get_vehicles",
        lambda: sample_data["vehicles"]
    )

    monkeypatch.setattr(
        extract,
        "get_current_weather",
        lambda: sample_data["weather"]
    )

    result = extract.extract_data()

    assert result["vehicles"] == sample_data["vehicles"]
    assert result["weather"] == sample_data["weather"]
    assert result["ingested_at"] is not None