# Scheduled Web Scraper 🕷️📚

A production-grade web scraping pipeline built in Python to extract structured product data (names, prices, SKUs) from e-commerce websites (currently configured for `books.toscrape.com`). 

It persists historical pricing data in a local SQLite database, automatically detects price drops or increases, and generates daily CSV reports and terminal-friendly ASCII tables for any price changes.

## ✨ Features
- **Smart Scraping Engine:** Supports fast, asynchronous static scraping via `httpx` and dynamic JavaScript rendering via `playwright`.
- **Anti-Detection Mechanics:** Uses randomized `fake-useragent` headers, automated rate-limiting delays, and exponential backoff on retries.
- **Data Persistence:** Stores product catalogs and historical price snapshots in a local `SQLite` database.
- **Automated Price Reports:** Calculates price fluctuations day-by-day. Outputs a clean ASCII table to the terminal and exports a detailed `.csv` report.
- **Background Scheduling:** Built-in `apscheduler` support allows the scraper to run automatically at a specific time every day.

---

## 🚀 Setup & Installation

### 1. Install Conda (Miniconda)
It's highly recommended to use a Conda environment for this project. If you are on a Mac, you can install it via Homebrew:
```bash
brew install --cask miniconda
conda init zsh
```
*(Restart your terminal after installation)*

### 2. Create the Environment
Navigate to the project directory and create a fresh Python 3.9 environment:
```bash
conda create -n scraper-env python=3.9 -y
conda activate scraper-env
```

### 3. Install Dependencies
Install all required Python packages and the Playwright browser binaries:
```bash
pip install -r requirements.txt
playwright install
```

---

## 💻 Usage

Make sure your Conda environment is activated (`conda activate scraper-env`) before running any commands.

**Run the scraper immediately:**
```bash
python main.py
```
*This will scrape all pages, save data to SQLite, check for price changes against yesterday's data, and output an ASCII table and CSV report if changes are found.*

**Run the scraper automatically on a schedule:**
```bash
python main.py --schedule
```
*This keeps the script running in the background and executes the scraper daily at the hour/minute defined in `config/settings.py`.*

**Generate a report without scraping:**
If you want to manually trigger the daily report generator:
```bash
python -c "from reports.generator import generate_daily_report; generate_daily_report()"
```

---

## 📂 Project Structure

- `main.py` - The main entry point. Initializes the DB and kicks off pagination/scheduling.
- `config/settings.py` - Central configuration file (CSS selectors, URLs, timeouts, retry limits).
- `scraper/` - Contains the core scraping logic:
  - `engine.py` - Handles HTTP requests (both static `httpx` and dynamic `playwright`).
  - `parser.py` - Uses BeautifulSoup4 to extract product elements.
  - `pagination.py` - Handles navigating through multiple pages.
  - `anti_detection.py` - Randomized headers and rate limiting.
- `database/` - SQLite database initialization and upsert operations.
- `reports/` - Compares current prices with historical prices and generates CSV/ASCII reports.
- `reports_output/` - Directory where the generated `price_changes.csv` files are saved.