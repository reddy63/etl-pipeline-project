"""
main.py — ETL pipeline orchestrator.
Runs: Extract → Transform → Load
"""

import sys
import time
from src.utils import get_logger
from src import extract, transform, load

logger = get_logger("etl.main")


def run_pipeline() -> bool:
    logger.info("=" * 55)
    logger.info("  ETL PIPELINE — START")
    logger.info("=" * 55)
    t0 = time.perf_counter()

    try:
        # EXTRACT
        logger.info("[1/3] EXTRACT — generating synthetic data")
        raw_df = extract.run()
        logger.info("      Records generated: %d", len(raw_df))

        # TRANSFORM
        logger.info("[2/3] TRANSFORM — cleaning and enriching")
        clean_df = transform.run(raw_df)
        logger.info("      Records after cleaning: %d", len(clean_df))

        # LOAD
        logger.info("[3/3] LOAD — inserting into PostgreSQL")
        load.run(clean_df)

    except Exception as exc:
        logger.error("Pipeline FAILED: %s", exc, exc_info=True)
        return False

    elapsed = time.perf_counter() - t0
    logger.info("=" * 55)
    logger.info("  ETL PIPELINE — DONE  (%.2fs total)", elapsed)
    logger.info("=" * 55)
    return True


if __name__ == "__main__":
    success = run_pipeline()
    sys.exit(0 if success else 1)
