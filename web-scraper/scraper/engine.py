import logging
# pyrefly: ignore [missing-import]
import httpx
from urllib.parse import urljoin
from config import settings
from .anti_detection import get_random_headers, rate_limit

logger = logging.getLogger(__name__)

client = httpx.Client(http2=True, follow_redirects=True, timeout=settings.REQUEST_TIMEOUT)

def fetch_page(url: str) -> str:
    rate_limit()
    headers = get_random_headers()
    
    for attempt in range(1, settings.MAX_RETRIES + 1):
        try:
            logger.info(f"Fetching {url} (Attempt {attempt}/{settings.MAX_RETRIES})")
            response = client.get(url, headers=headers)
            
            if response.status_code == 200:
                return response.text
                
            if response.status_code in settings.RETRY_STATUS_CODES:
                logger.warning(f"Received status {response.status_code} for {url}.")
            else:
                logger.error(f"Failed to fetch {url}. Status: {response.status_code}")
                return ""
                
        except httpx.RequestError as e:
            logger.warning(f"Request failed: {e}")
            
        if attempt < settings.MAX_RETRIES:
            backoff_time = (settings.RETRY_BACKOFF_FACTOR ** attempt) 
            logger.info(f"Backing off for {backoff_time}s before retrying...")
            import time
            time.sleep(backoff_time)
            
    logger.error(f"Exhausted all retries for {url}.")
    return ""

def fetch_page_dynamic(url: str) -> str:
    from playwright.sync_api import sync_playwright
    
    rate_limit()
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=settings.HEADLESS_BROWSER)
        context = browser.new_context(user_agent=get_random_headers()["User-Agent"])
        page = context.new_page()
        
        try:
            logger.info(f"Fetching dynamically {url}")
            page.goto(url, timeout=settings.PAGE_LOAD_TIMEOUT)
            page.wait_for_selector(settings.PRODUCT_SELECTOR, timeout=settings.PAGE_LOAD_TIMEOUT)
            return page.content()
        except Exception as e:
            logger.error(f"Playwright failed to load {url}: {e}")
            return ""
        finally:
            browser.close()

def get_html(url: str) -> str:
    if settings.USE_DYNAMIC_RENDERING:
        return fetch_page_dynamic(url)
    return fetch_page(url)
