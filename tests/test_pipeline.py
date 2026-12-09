from unittest.mock import MagicMock

from data_pipeline import main as pipeline


def test_pipeline_success(monkeypatch, sample_data):
    monkeypatch.setattr(
        pipeline, "extract_data", lambda: sample_data
    )

    cassandra = MagicMock(return_value=1)

    postgres = MagicMock(return_value={
        "total_vehicles": 1
    })

    monkeypatch.setattr(
        pipeline, "load_cassandra", cassandra
    )

    monkeypatch.setattr(
        pipeline, "load_postgres", postgres
    )

    assert pipeline.main() == 0

    cassandra.assert_called_once()
    postgres.assert_called_once()


def test_pipeline_failure(monkeypatch):
    def fail():
        raise RuntimeError("API indisponible")

    monkeypatch.setattr(
        pipeline, "extract_data", fail
    )

    assert pipeline.main() == 1 