import csv
import logging
from datetime import datetime, timedelta
from config import settings
from database.operations import get_latest_prices_before, get_current_prices

logger = logging.getLogger(__name__)

def generate_daily_report():
    today = datetime.now().date()
    yesterday_limit = datetime.combine(today, datetime.min.time())
    
    previous_prices = get_latest_prices_before(yesterday_limit)
    current_prices = get_current_prices()
    
    changes = []
    
    for sku, product_info in current_prices.items():
        current_price = product_info["price"]
        name = product_info["name"]
        
        if sku in previous_prices:
            old_price = previous_prices[sku]
            if old_price != current_price:
                diff = current_price - old_price
                pct_change = (diff / old_price) * 100 if old_price > 0 else 0
                
                direction = "UP" if diff > 0 else "DOWN"
                
                changes.append({
                    "Product": name,
                    "SKU": sku,
                    "Old Price": old_price,
                    "New Price": current_price,
                    "Change %": round(pct_change, 2),
                    "Direction": direction
                })
    
    if not changes:
        logger.info("No price changes detected today.")
        return
        
    filename = settings.REPORTS_DIR / f"price_changes_{today}.csv"
    
    print("\n=== Price Change Report ===")
    print(f"+{'-'*31}+{'-'*11}+{'-'*11}+{'-'*8}+")
    print(f"| {'Product':<29} | {'Old Price':<9} | {'New Price':<9} | {'Change':<6} |")
    print(f"+{'-'*31}+{'-'*11}+{'-'*11}+{'-'*8}+")
    for change in changes:
        prod_name = (change['Product'][:26] + '...') if len(change['Product']) > 29 else change['Product']
        old_p = f"${change['Old Price']:.2f}"
        new_p = f"${change['New Price']:.2f}"
        pct = f"{change['Change %']:+.1f}%"
        print(f"| {prod_name:<29} | {old_p:<9} | {new_p:<9} | {pct:>6} |")
    print(f"+{'-'*31}+{'-'*11}+{'-'*11}+{'-'*8}+")
    
    try:
        with open(filename, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=["Product", "SKU", "Old Price", "New Price", "Change %", "Direction"])
            writer.writeheader()
            writer.writerows(changes)
            
        print(f"{len(changes)} price changes detected. Report saved to {filename}\n")
    except Exception as e:
        logger.error(f"Failed to generate CSV report: {e}")
