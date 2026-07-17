import sqlite3
import logging
from datetime import datetime
from config import settings
from .models import CREATE_PRODUCTS_TABLE, CREATE_PRICE_HISTORY_TABLE

logger = logging.getLogger(__name__)

def get_connection():
    db_path = settings.DB_URL.replace("sqlite:///", "")
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row 
    return conn

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(CREATE_PRODUCTS_TABLE)
    cursor.execute(CREATE_PRICE_HISTORY_TABLE)
    conn.commit()
    conn.close()
    logger.info("Database initialized.")

def upsert_product(product):
    conn = get_connection()
    cursor = conn.cursor()
    now = datetime.now()
    
    try:
        cursor.execute("SELECT id FROM products WHERE sku = ?", (product.sku,))
        row = cursor.fetchone()
        
        if row:
            product_id = row['id']
            cursor.execute("""
                UPDATE products 
                SET name = ?, url = ?, updated_at = ?
                WHERE id = ?
            """, (product.name, product.url, now, product_id))
        else:
            cursor.execute("""
                INSERT INTO products (sku, name, url, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?)
            """, (product.sku, product.name, product.url, now, now))
            product_id = cursor.lastrowid
            
        cursor.execute("""
            INSERT INTO price_history (product_id, price, scraped_at)
            VALUES (?, ?, ?)
        """, (product_id, product.price, now))
        
        conn.commit()
    except Exception as e:
        logger.error(f"Failed to upsert product {product.sku}: {e}")
        conn.rollback()
    finally:
        conn.close()

def get_latest_prices_before(date_limit: datetime) -> dict:
    conn = get_connection()
    cursor = conn.cursor()
    
    query = """
        SELECT p.sku, ph.price
        FROM products p
        JOIN price_history ph ON p.id = ph.product_id
        WHERE ph.scraped_at = (
            SELECT MAX(scraped_at)
            FROM price_history
            WHERE product_id = p.id AND scraped_at < ?
        )
    """
    cursor.execute(query, (date_limit,))
    results = {row['sku']: row['price'] for row in cursor.fetchall()}
    conn.close()
    
    return results

def get_current_prices() -> dict:
    conn = get_connection()
    cursor = conn.cursor()
    
    query = """
        SELECT p.sku, ph.price, p.name
        FROM products p
        JOIN price_history ph ON p.id = ph.product_id
        WHERE ph.scraped_at = (
            SELECT MAX(scraped_at)
            FROM price_history
            WHERE product_id = p.id
        )
    """
    cursor.execute(query)
    results = {row['sku']: {"price": row['price'], "name": row['name']} for row in cursor.fetchall()}
    conn.close()
    
    return results
