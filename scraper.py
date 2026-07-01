import asyncio
import json
import csv
import logging
import argparse
from bs4 import BeautifulSoup
from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeout
from playwright_stealth import stealth_async

# Настройка красивого логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)s | %(message)s',
    datefmt='%H:%M:%S'
)

async def scrape_data(url: str, selector: str, proxy: str = None):
    """
    Асинхронный парсер с поддержкой stealth-режима и прокси.
    """
    proxy_settings = {"server": proxy} if proxy else None
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            proxy=proxy_settings
        )
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        page = await context.new_page()
        await stealth_async(page)

        try:
            logging.info(f"🚀 Запуск парсинга: {url}")
            await page.goto(url, timeout=30000, wait_until="domcontentloaded")
            
            # Явное ожидание появления данных (защита от пустых страниц)
            if selector:
                await page.wait_for_selector(selector, timeout=10000)
            
            content = await page.content()
            soup = BeautifulSoup(content, 'html.parser')
            
            data = []
            # Динамический поиск по переданному селектору
            for item in soup.select(selector):
                data.append({"content": item.get_text(strip=True)})
                
            logging.info(f"✅ Успешно спарсено элементов: {len(data)}")
            return data

        except PlaywrightTimeout:
            logging.error("❌ Таймаут: страница не загрузилась или элемент не найден.")
            return []
        except Exception as e:
            logging.error(f"❌ Критическая ошибка: {e}")
            return []
        finally:
            await browser.close()

def save_results(data: list, filename: str, format: str):
    if not data:
        logging.warning("Нет данных для сохранения.")
        return

    if format in ['json', 'both']:
        with open(f"{filename}.json", 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
            
    if format in ['csv', 'both']:
        with open(f"{filename}.csv", 'w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=data[0].keys())
            writer.writeheader()
            writer.writerows(data)
            
    logging.info(f"💾 Данные сохранены в {filename}.{format}")

async def main():
    parser = argparse.ArgumentParser(description="Universal Stealth Web Scraper")
    parser.add_argument("--url", required=True, help="Целевой URL")
    parser.add_argument("--selector", required=True, help="CSS селектор для поиска (например, 'h2.title')")
    parser.add_argument("--output", default="results", help="Имя выходного файла")
    parser.add_argument("--format", choices=['json', 'csv', 'both'], default='both', help="Формат сохранения")
    parser.add_argument("--proxy", help="Прокси в формате http://user:pass@ip:port")
    
    args = parser.parse_args()

    results = await scrape_data(args.url, args.selector, args.proxy)
    save_results(results, args.output, args.format)

if __name__ == "__main__":
    asyncio.run(main())