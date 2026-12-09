from unittest.mock import MagicMock

import pytest

from data_pipeline import scheduler


def test_scheduler(monkeypatch):
    monkeypatch.setenv("ETL_INTERVAL_SECONDS", "10")

    main = MagicMock(return_value=0)

    monkeypatch.setattr(scheduler, "main", main)

    sleep = MagicMock(side_effect=KeyboardInterrupt)

    monkeypatch.setattr(
        scheduler.time, "sleep", sleep
    )

    with pytest.raises(KeyboardInterrupt):
        scheduler.run_scheduler()

    main.assert_called_once()
    sleep.assert_called_once_with(10)


def test_invalid_interval(monkeypatch):
    monkeypatch.setenv("ETL_INTERVAL_SECONDS", "0")

    with pytest.raises(ValueError):
        scheduler.run_scheduler()