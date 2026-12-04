import logging

from data_pipeline.extract import extract_data
from data_pipeline.transform import transform_data
from data_pipeline.load import load_postgres, load_cassandra



logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)


def main():
    try:
        logger.info("Début de l'ingestion")

        # EXTRACT
        raw_data = extract_data()

        logger.info(
            "Véhicules extraits : %s",
            len(raw_data["vehicles"])
        )

        # TRANSFORM
        df = transform_data(raw_data)

        logger.info(
            "Véhicules valides : %s",
            len(df)
        )

        # LOAD
        count = load_cassandra(df)

        logger.info(
            "Snapshots Cassandra enregistrés : %s",
            count
        )
        metrics = load_postgres(df)

        logger.info("Insertion PostgreSQL réussie")

        for key, value in metrics.items():
            logger.info("%s : %s", key, value)

        logger.info("Ingestion terminée")

        return 0

    except Exception:
        logger.exception("Échec de l'ingestion")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())