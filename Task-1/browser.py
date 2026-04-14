from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    page = browser.new_page()
    page.goto("https://quotes.toscrape.com/js/")
    page.wait_for_selector(".quote")

    quotes = page.locator(".quote")

    count = quotes.count()
    print("Total quotes found:", count)

    for i in range(count):
        text = quotes.nth(i).locator(".text").inner_text()
        author = quotes.nth(i).locator(".author").inner_text()
        print(f"{i+1}. {text} — {author}")

    browser.close()