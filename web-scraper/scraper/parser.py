import re
import logging
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from datetime import datetime
from config import settings

logger = logging.getLogger(__name__)

class Product:
    def __init__(self, name, price, sku, url):
        self.name = name
        self.price = price
        self.sku = sku
        self.url = url
        self.scraped_at = datetime.now()
        
    def __repr__(self):
        return f"<Product {self.name} | ${self.price} | {self.sku}>"

def clean_price(raw_price: str) -> float:
    if not raw_price:
        return 0.0
    cleaned = re.sub(r'[^\d.]', '', raw_price)
    try:
        return float(cleaned)
    except ValueError:
        logger.warning(f"Failed to parse price: {raw_price}")
        return 0.0

def parse_products(html: str, page_url: str) -> list:
    if not html:
        return []
        
    soup = BeautifulSoup(html, "lxml")
    products = []
    
    containers = soup.select(settings.SELECTORS["product_container"])
    
    for container in containers:
        try:
            name_elem = container.select_one(settings.SELECTORS["product_name"])
            name = name_elem.get("title") if name_elem else "Unknown"
            
            price_elem = container.select_one(settings.SELECTORS["product_price"])
            raw_price = price_elem.get_text(strip=True) if price_elem else "0"
            price = clean_price(raw_price)
            
            link_elem = container.select_one(settings.SELECTORS["product_link"])
            relative_url = link_elem.get("href") if link_elem else ""
            absolute_url = urljoin(page_url, relative_url)
            
            if settings.SELECTORS["product_sku"]:
                sku_elem = container.select_one(settings.SELECTORS["product_sku"])
                sku = sku_elem.get("data-sku") if sku_elem else absolute_url
            else:
                sku = absolute_url.rstrip('/').split('/')[-2]
            
            products.append(Product(name=name, price=price, sku=sku, url=absolute_url))
            
        except Exception as e:
            logger.error(f"Error parsing a product container: {e}")
            
    return products

def get_next_page_url(html: str, current_url: str) -> str:
    if not html:
        return None
        
    soup = BeautifulSoup(html, "lxml")
    next_elem = soup.select_one(settings.SELECTORS["next_page"])
    
    if next_elem and next_elem.get("href"):
        return urljoin(current_url, next_elem.get("href"))
        
    return None
