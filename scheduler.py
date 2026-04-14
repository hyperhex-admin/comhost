import schedule
import time
import logging
from datetime import datetime
from fetcher import fetch_and_save, fetch_current_prices
from database import init_db

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('scheduler.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


def job_market_open():
    logger.info("=== Market Open Snapshot ===")
    saved = fetch_and_save()
    logger.info(f"Saved {saved} records at market open")


def job_midday():
    logger.info("=== Mid-Day Benchmark Snapshot ===")
    saved = fetch_and_save()
    logger.info(f"Saved {saved} records (mid-day benchmark)")


def job_market_close():
    logger.info("=== Market Close Snapshot ===")
    saved = fetch_and_save()
    logger.info(f"Saved {saved} records at market close")


def job_hourly():
    logger.info("=== Hourly Update ===")
    saved = fetch_and_save()
    logger.info(f"Saved {saved} records")


def setup_schedule():
    schedule.every().day.at("09:00").do(job_market_open)
    schedule.every().day.at("12:30").do(job_midday)
    schedule.every().day.at("17:00").do(job_market_close)
    
    schedule.every(30).minutes.do(job_hourly)
    
    logger.info("Schedule configured:")
    logger.info("  - Market Open: 09:00")
    logger.info("  - Mid-Day: 12:30")
    logger.info("  - Market Close: 17:00")
    logger.info("  - Hourly updates: Every 30 mins")


def run_scheduler():
    init_db()
    setup_schedule()
    
    logger.info("Scheduler started. Press Ctrl+C to stop.")
    
    try:
        while True:
            schedule.run_pending()
            time.sleep(60)
    except KeyboardInterrupt:
        logger.info("Scheduler stopped by user")


if __name__ == "__main__":
    run_scheduler()
