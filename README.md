# 🕷️ Universal Stealth Web Scraper

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.9%2B-blue?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Playwright-Async-green?style=for-the-badge&logo=playwright&logoColor=white" alt="Playwright">
  <img src="https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge" alt="License">
</p>

A production-ready, asynchronous web scraping template built with **Playwright** and **BeautifulSoup**. It is specifically designed to evade basic bot protection systems (like Cloudflare or DataDome) and reliably extract structured data into JSON or CSV formats.

Perfect for lead generation, price monitoring, market research, and building automated data pipelines.

---

## 🚀 Features

- 🥷 **Stealth Mode:** Pre-configured with `playwright-stealth` to camouflage automation footprints.
- ⚡ **Async Architecture:** Non-blocking operations powered by `asyncio` for maximum performance.
- 🛡️ **Robust Error Handling:** Built-in timeouts, retry mechanisms, and graceful failure management.
- 🌐 **Proxy Support:** Seamless traffic routing through residential or datacenter proxies.
- 💾 **Multi-Format Export:** Extract directly to `.json`, `.csv`, or both simultaneously.
- ⚙️ **CLI Interface:** Run and configure your scrapers directly from the terminal via `argparse`.

---

## 🛠️ Tech Stack

- **Python 3.9+**
- **Playwright** (Browser automation)
- **BeautifulSoup4** (HTML parsing)
- **Asyncio** (Concurrency)

---

## 📦 Installation

1. **Clone the repository:**

   ```bash
   git clone [https://github.com/Whyslab/universal-web-scraper-template.git](https://github.com/Whyslab/universal-web-scraper-template.git)
   cd universal-web-scraper-template
   ```

2. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

3. **Install Playwright Chromium browser:**
   ```bash
   playwright install chromium
   ```

---

## 💻 Usage

Run the scraper from your terminal by specifying the target URL and the CSS selector of the elements you want to extract.

### Basic Example (Extracting all H2 tags)

```bash
python scraper.py --url "[https://example.com](https://example.com)" --selector "h2" --format both
```

### Advanced Example (With Proxy & Custom Output Name)

```bash
python scraper.py --url "[https://target-site.com/products](https://target-site.com/products)" --selector "div.product-card" --output "products_data" --format csv --proxy "[http://user:pass@123.45.67.89:8000](http://user:pass@123.45.67.89:8000)"
```

### CLI Arguments

| Argument     | Description                                             | Required |  Default  |
| :----------- | :------------------------------------------------------ | :------: | :-------: |
| `--url`      | Target webpage URL                                      |    ✅    |  _None_   |
| `--selector` | CSS selector for target elements (e.g., `.price`, `h1`) |    ✅    |  _None_   |
| `--output`   | Base filename for exported data                         |    ❌    | `results` |
| `--format`   | Export format: `json`, `csv`, or `both`                 |    ❌    |  `both`   |
| `--proxy`    | Proxy server URL (`http://...`)                         |    ❌    |  _None_   |

---

## 🧩 Customization Guide

To adapt this template for highly dynamic websites (like React, Vue, or Angular SPAs):

1. Open `scraper.py`.
2. Locate the `scrape_data` function.
3. Replace basic CSS selector logic with Playwright's explicit waits (`page.wait_for_selector(...)`) if data loads asynchronously.
4. 💡 **Pro-Tip:** Intercept XHR/Fetch API requests using `page.on('response', ...)` to grab raw JSON data directly from the site's internal API, bypassing HTML parsing entirely!

---

## ⚠️ Disclaimer

> This tool is provided for educational and legitimate purposes only (e.g., scraping your own properties, public APIs, or sites where you have explicit permission). Always respect a website's `robots.txt` and Terms of Service. The author is not responsible for any misuse of this code.

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

💡 **Need a custom scraper or automation bot?** I am available for freelance micro-tasks. Check out my [GitHub Profile](https://github.com/Whyslab) for more automation tools!
