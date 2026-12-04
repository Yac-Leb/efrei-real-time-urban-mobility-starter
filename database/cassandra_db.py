import os

from cassandra.cluster import Cluster
from cassandra.policies import WhiteListRoundRobinPolicy
from dotenv import load_dotenv

load_dotenv()


def get_cassandra_connection():
    """Retourne le cluster et une session Cassandra."""

    hosts = os.getenv(
        "CASSANDRA_HOST", "127.0.0.1"
    ).split(",")

    port = int(os.getenv("CASSANDRA_PORT", "9042"))

    keyspace = os.getenv(
        "CASSANDRA_KEYSPACE", "urban_mobility"
    )

    options = {}

    if os.getenv("CASSANDRA_LOCAL_MODE", "false").lower() == "true":
        options["load_balancing_policy"] = (
            WhiteListRoundRobinPolicy(hosts)
        )

    cluster = Cluster(
        contact_points=hosts,
        port=port,
        connect_timeout=10,
        **options
    )

    try:
        session = cluster.connect(keyspace)
        return cluster, session
    except Exception:
        cluster.shutdown()
        raise