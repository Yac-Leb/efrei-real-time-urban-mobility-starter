import os
import time
import logging

from data_pipeline.main import main

logger = logging.getLogger(__name__)


def run_scheduler():
    interval = int(os.getenv("ETL_INTERVAL_SECONDS", "300"))

    if interval <= 0:
        raise ValueError("Intervalle invalide")

    while True:
        main()

        logger.info(
            "Prochaine ingestion dans %s secondes",
            interval
        )

        time.sleep(interval)


if __name__ == "__main__":
    try:
        run_scheduler()
    except KeyboardInterrupt:
        logger.info("Scheduler arrêté")