import argparse
import asyncio
import csv
import json
import logging
import random
import re
from collections.abc import Awaitable, Callable

from bs4 import BeautifulSoup
from playwright.async_api import TimeoutError as PlaywrightTimeout
from playwright.async_api import async_playwright
from playwright_stealth import Stealth

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%H:%M:%S",
)

BACKOFF_BASE = 2.0

_WHITESPACE = re.compile(r"\s+")

DEFAULT_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)


def _clean(text: str) -> str:
    """
    Collapse runs of whitespace and trim the edges.

    `get_text(strip=True)` only trims the ends, so markup indented across
    several lines still yields "First\n    item". Scraped output is usually
    compared or stored, and stray internal whitespace makes two identical
    values look different.
    """
    return _WHITESPACE.sub(" ", text).strip()


def extract_items(html: str, selector: str) -> list[dict]:
    """
    Turn a page's HTML into rows.

    Split out from the browser path deliberately: this is the part worth
    testing, and it needs no Chromium to do it. Replace the body here to pull
    several fields off each card instead of one string.
    """
    soup = BeautifulSoup(html, "html.parser")
    return [{"content": _clean(item.get_text())} for item in soup.select(selector)]


async def _fetch_once(url: str, selector: str, proxy: str | None) -> list[dict]:
    """Run a single scrape attempt. Raises on failure so the caller can retry."""
    proxy_settings = {"server": proxy} if proxy else None

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True, proxy=proxy_settings)
        try:
            context = await browser.new_context(user_agent=DEFAULT_USER_AGENT)
            page = await context.new_page()
            await Stealth().apply_stealth_async(page)

            await page.goto(url, timeout=30_000, wait_until="domcontentloaded")

            # Wait for the data itself, not just the document — guards against
            # a page that returns 200 before the content is rendered.
            if selector:
                await page.wait_for_selector(selector, timeout=10_000)

            return extract_items(await page.content(), selector)
        finally:
            await browser.close()


async def scrape_data(
    url: str,
    selector: str,
    proxy: str | None = None,
    retries: int = 3,
    fetcher: Callable[[str, str, str | None], Awaitable[list[dict]]] | None = None,
) -> list[dict]:
    """
    Scrape `selector` from `url` through a stealth-patched headless Chromium.

    Transient failures (timeouts, dropped connections, a proxy hiccup) are retried
    with exponential backoff plus jitter, so a single flaky request does not end
    the run. Returns an empty list once the attempts are exhausted.
    """
    for attempt in range(1, retries + 1):
        try:
            logging.info("Scraping %s (attempt %d/%d)", url, attempt, retries)
            data = await (fetcher or _fetch_once)(url, selector, proxy)
            logging.info("Scraped %d element(s)", len(data))
            return data
        except PlaywrightTimeout:
            reason = "timed out: page did not load or the selector never appeared"
        except Exception as exc:  # noqa: BLE001 - retry on any transport-level failure
            reason = f"failed: {exc}"

        if attempt == retries:
            logging.error("Giving up after %d attempts — %s", retries, reason)
            return []

        # Exponential backoff with jitter, so parallel runs do not retry in lockstep.
        delay = BACKOFF_BASE ** (attempt - 1) + random.uniform(0, 1)
        logging.warning("Attempt %d %s — retrying in %.1fs", attempt, reason, delay)
        await asyncio.sleep(delay)

    return []


def save_results(data: list[dict], filename: str, format: str) -> None:
    if not data:
        logging.warning("Nothing to save.")
        return

    written = []
    if format in ("json", "both"):
        with open(f"{filename}.json", "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
        written.append(f"{filename}.json")

    if format in ("csv", "both"):
        with open(f"{filename}.csv", "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=data[0].keys())
            writer.writeheader()
            writer.writerows(data)
        written.append(f"{filename}.csv")

    logging.info("Saved %d row(s) to %s", len(data), ", ".join(written))


async def main() -> None:
    parser = argparse.ArgumentParser(description="Universal Stealth Web Scraper")
    parser.add_argument("--url", required=True, help="Target URL")
    parser.add_argument(
        "--selector", required=True, help="CSS selector to extract, e.g. 'h2.title'"
    )
    parser.add_argument("--output", default="results", help="Output file name, without extension")
    parser.add_argument(
        "--format", choices=["json", "csv", "both"], default="both", help="Output format"
    )
    parser.add_argument("--proxy", help="Proxy as http://user:pass@ip:port")
    parser.add_argument(
        "--retries", type=int, default=3, help="Attempts before giving up (default: 3)"
    )

    args = parser.parse_args()

    results = await scrape_data(args.url, args.selector, args.proxy, args.retries)
    save_results(results, args.output, args.format)


if __name__ == "__main__":
    asyncio.run(main())
