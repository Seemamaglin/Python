import logging
from urllib.parse import urljoin
from config import settings
from .engine import get_html
from .parser import parse_products, get_next_page_url

logger = logging.getLogger(__name__)

def scrape_all_pages() -> list:
    all_products = []
    
    start_path = settings.PRODUCTS_PATH.format(page=settings.START_PAGE)
    current_url = urljoin(settings.BASE_URL, start_path)
    
    page_num = settings.START_PAGE
    
    while current_url:
        logger.info(f"--- Scraping Page {page_num} ---")
        
        html = get_html(current_url)
        if not html:
            logger.error(f"Stopping pagination due to failure on page {page_num}")
            break
            
        products = parse_products(html, current_url)
        if not products:
            logger.warning(f"No products found on page {page_num}. Ending pagination.")
            break
            
        all_products.extend(products)
        logger.info(f"Extracted {len(products)} products from page {page_num}")
        
        next_url = get_next_page_url(html, current_url)
        if next_url:
            current_url = next_url
            page_num += 1
        else:
            logger.info("No 'Next' button found. Reached the last page.")
            break
            
    logger.info(f"Scraping complete. Total products extracted: {len(all_products)}")
    return all_products
