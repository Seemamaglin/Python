
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
REPORTS_DIR = BASE_DIR / "reports_output"
LOG_FILE = BASE_DIR / "scraper.log"
DB_PATH = BASE_DIR / "products.db"

BASE_URL = "https://books.toscrape.com"
PRODUCTS_PATH = "/catalogue/page-{page}.html"       # {page} is replaced at runtime
START_PAGE = 1
REQUEST_TIMEOUT = 30 
USE_DYNAMIC_RENDERING = False               

RATE_LIMIT_DELAY = (1.5, 3.5)                
MAX_RETRIES = 3                               
RETRY_BACKOFF_FACTOR = 2                      
RETRY_STATUS_CODES = {403, 429, 500, 502, 503}  
USER_AGENTS_COUNT = 10                        


HEADLESS_BROWSER = True                       
BROWSER_TYPE = "chromium"                     
PAGE_LOAD_TIMEOUT = 15000                     
PRODUCT_SELECTOR = "div.product-card"         


SELECTORS = {
    "product_container": "article.product_pod",
    "product_name": "h3 a",                   
    "product_price": "p.price_color",
    "product_sku": None,                      
    "product_link": "h3 a",
    "pagination_total": "li.current",
    "next_page": "li.next a",
}

DB_URL = f"sqlite:///{DB_PATH}"               

MAX_CONCURRENT_REQUESTS = 5                   

SCHEDULE_HOUR = 2                             

REPORTS_DIR.mkdir(parents=True, exist_ok=True)
