import time
import random
import logging
from fake_useragent import UserAgent
from config import settings

logger = logging.getLogger(__name__)
ua = UserAgent(fallback="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

def get_random_headers() -> dict:
    return {
        "User-Agent": ua.random,
        "Accept-Language": "en-US,en;q=0.9",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1"
    }

def rate_limit():
    delay = random.uniform(settings.RATE_LIMIT_DELAY[0], settings.RATE_LIMIT_DELAY[1])
    logger.debug(f"Rate limiting: sleeping for {delay:.2f}s")
    time.sleep(delay)
