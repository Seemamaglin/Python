import logging
import sys
from config import settings
from scraper.pagination import scrape_all_pages
from database.operations import init_db, upsert_product
from reports.generator import generate_daily_report

def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format="[%(asctime)s] %(levelname)s — %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler(settings.LOG_FILE)
        ]
    )

def run_scraper():
    logger = logging.getLogger(__name__)
    logger.info(f"Scraper started — target: {settings.BASE_URL}")
    
    init_db()
    
    products = scrape_all_pages()
    logger.info(f"Total: {len(products)} products found")
    
    for product in products:
        upsert_product(product)
        
    logger.info(f"{len(products)} products saved to DB")
    
    generate_daily_report()
    
    logger.info("Scraping job finished.")

if __name__ == "__main__":
    setup_logging()
    
    if len(sys.argv) > 1 and sys.argv[1] == "--schedule":
        from apscheduler.schedulers.blocking import BlockingScheduler
        logger = logging.getLogger(__name__)
        logger.info(f"Starting scheduler. Job will run at {settings.SCHEDULE_HOUR:02d}:{settings.SCHEDULE_MINUTE:02d} daily.")
        
        scheduler = BlockingScheduler()
        scheduler.add_job(run_scraper, 'cron', hour=settings.SCHEDULE_HOUR, minute=settings.SCHEDULE_MINUTE)
        try:
            scheduler.start()
        except (KeyboardInterrupt, SystemExit):
            pass
    else:
        run_scraper()
