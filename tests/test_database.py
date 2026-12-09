from unittest.mock import MagicMock

import pytest

from database import postgres, cassandra_db


def test_postgres_connection(monkeypatch):
    monkeypatch.setenv("POSTGRES_HOST", "localhost")
    monkeypatch.setenv("POSTGRES_PORT", "5433")
    monkeypatch.setenv("POSTGRES_DB", "test_db")
    monkeypatch.setenv("POSTGRES_USER", "test_user")
    monkeypatch.setenv("POSTGRES_PASSWORD", "test_password")

    connect = MagicMock()

    monkeypatch.setattr(
        postgres.psycopg, "connect", connect
    )

    postgres.get_connection()

    connect.assert_called_once()

    assert connect.call_args.kwargs["port"] == 5433
    assert connect.call_args.kwargs["dbname"] == "test_db"


@pytest.mark.parametrize("local_mode", ["true", "false"])
def test_cassandra_connection(monkeypatch, local_mode):
    monkeypatch.setenv(
        "CASSANDRA_LOCAL_MODE", local_mode
    )

    monkeypatch.setenv(
        "CASSANDRA_HOST", "127.0.0.1"
    )

    monkeypatch.setenv(
        "CASSANDRA_KEYSPACE", "urban_mobility"
    )

    cluster = MagicMock()

    monkeypatch.setattr(
        cassandra_db, "Cluster", lambda **kwargs: cluster
    )

    result_cluster, session = (
        cassandra_db.get_cassandra_connection()
    )

    assert result_cluster is cluster
    assert session is cluster.connect.return_value

    cluster.connect.assert_called_once_with(
        "urban_mobility"
    )


def test_cassandra_connection_failure(monkeypatch):
    cluster = MagicMock()

    cluster.connect.side_effect = ConnectionError(
        "Cassandra indisponible"
    )

    monkeypatch.setattr(
        cassandra_db, "Cluster", lambda **kwargs: cluster
    )

    with pytest.raises(ConnectionError):
        cassandra_db.get_cassandra_connection()

    cluster.shutdown.assert_called_once()