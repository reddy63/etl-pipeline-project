"""scheduler.py — Run the ETL pipeline on a schedule using APScheduler."""

from apscheduler.schedulers.blocking import BlockingScheduler
from main import run_pipeline
from src.utils import get_logger

logger = get_logger("etl.scheduler")

scheduler = BlockingScheduler()

# Run every day at 02:00 AM
@scheduler.scheduled_job("cron", hour=2, minute=0)
def scheduled_run():
    logger.info("Scheduled ETL run triggered")
    run_pipeline()

if __name__ == "__main__":
    logger.info("Scheduler started — ETL runs daily at 02:00")
    scheduler.start()
