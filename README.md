# 🕷️ Universal Stealth Web Scraper

![Python](https://img.shields.io/badge/Python-3.9%2B-blue?style=flat-square&logo=python)
![Playwright](https://img.shields.io/badge/Playwright-Async-green?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-yellow?style=flat-square)

A production-ready, asynchronous web scraping template built with **Playwright** and **BeautifulSoup**. Designed to bypass basic bot protections (Cloudflare, DataDome) and extract data reliably into JSON or CSV.

Perfect for lead generation, price tracking, market research, and automated data pipelines.

## 🚀 Features

- 🥷 **Stealth Mode**: Integrated `playwright-stealth` to evade bot detection.
- ⚡ **Async Architecture**: Non-blocking scraping using `asyncio` for high performance.
- 🛡️ **Robust Error Handling**: Built-in timeouts, retry logic, and graceful failure management.
- 🌐 **Proxy Support**: Easily route traffic through residential or datacenter proxies.
- 💾 **Multi-Format Export**: Save results directly to `.json` or `.csv`.
- ⚙️ **CLI Interface**: Run and configure scrapes directly from your terminal using `argparse`.

## 🛠️ Tech Stack

- **Python 3.9+**
- **Playwright** (Browser automation)
- **BeautifulSoup4** (HTML parsing)
- **Asyncio** (Concurrency)

## 📦 Installation

1. Clone the repository:
   ````
   git clone https://github.com/Whyslab/universal-web-scraper.git
   cd universal-web-scraper
   Install dependencies:
   pip install -r requirements.txt
   Install Playwright browsers:
   playwright install chromium
   ```bash


   ````

💻 Usage
Run the scraper from your terminal by specifying the URL and the CSS selector of the elements you want to extract.
Basic Example (Extracting all H2 tags):
python scraper.py --url "https://example.com" --selector "h2" --format both
Advanced Example (With Proxy & Custom Output Name):
python scraper.py --url "https://target-site.com/products" --selector "div.product-card" --output "products_data" --format csv --proxy "http://user:pass@123.45.67.89:8000"
CLI Arguments
Argument
Description
Required
--url
Target webpage URL
✅
--selector
CSS selector for target elements (e.g., .price, h1)
✅
--output
Base filename for exported data (default: results)
❌
--format
Export format: json, csv, or both (default: both)
❌
--proxy
Proxy server URL
❌
🧩 Customization Guide
To adapt this template for complex websites (like React/Vue SPAs):

    Open scraper.py.
    Locate the scrape_data function.
    Replace the basic CSS selector logic with Playwright's explicit waits if the data loads dynamically via API.
    (Pro-Tip) Intercept XHR/Fetch API requests using page.on('response', ...) to grab raw JSON data directly from the site's internal API, bypassing HTML parsing entirely!

⚠️ Disclaimer
This tool is provided for educational and legitimate purposes only (e.g., scraping your own properties, public APIs, or sites where you have permission). Always respect a website's robots.txt and Terms of Service. The author is not responsible for any misuse of this code.
📄 License
MIT License. Free to use, modify, and distribute.
💡 Need a custom scraper or bot? I am available for freelance micro-tasks. Check out my GitHub Profile
for more automation tools!
