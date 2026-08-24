import csv
import json

import pytest

from scraper import extract_items, save_results, scrape_data

PAGE = """
<html><body>
  <div class="card"><h2 class="title"> First  item </h2><span class="price">10 EUR</span></div>
  <div class="card"><h2 class="title">Second item</h2><span class="price">20 EUR</span></div>
</body></html>
"""


class TestExtractItems:
    def test_returns_one_row_per_match(self):
        assert extract_items(PAGE, ".title") == [
            {"content": "First item"},
            {"content": "Second item"},
        ]

    def test_collapses_internal_whitespace(self):
        # " First  item " has both padding and a double space inside it.
        assert extract_items(PAGE, ".title")[0]["content"] == "First item"

    def test_collapses_newlines_from_indented_markup(self):
        html = '<p class="t">line one\n        line two</p>'
        assert extract_items(html, ".t") == [{"content": "line one line two"}]

    def test_no_match_returns_empty(self):
        assert extract_items(PAGE, ".nope") == []

    def test_selector_picks_the_right_nodes(self):
        assert extract_items(PAGE, ".price") == [
            {"content": "10 EUR"},
            {"content": "20 EUR"},
        ]


class TestSaveResults:
    def test_writes_json(self, tmp_path):
        target = tmp_path / "out"
        save_results([{"content": "a"}], str(target), "json")
        assert json.loads((tmp_path / "out.json").read_text()) == [{"content": "a"}]
        assert not (tmp_path / "out.csv").exists()

    def test_writes_csv_with_header(self, tmp_path):
        target = tmp_path / "out"
        save_results([{"content": "a"}, {"content": "b"}], str(target), "csv")
        rows = list(csv.DictReader((tmp_path / "out.csv").open()))
        assert rows == [{"content": "a"}, {"content": "b"}]

    def test_both_writes_two_files(self, tmp_path):
        target = tmp_path / "out"
        save_results([{"content": "a"}], str(target), "both")
        assert (tmp_path / "out.json").exists()
        assert (tmp_path / "out.csv").exists()

    def test_empty_data_writes_nothing(self, tmp_path):
        target = tmp_path / "out"
        save_results([], str(target), "both")
        assert list(tmp_path.iterdir()) == []

    def test_csv_columns_follow_the_first_row(self, tmp_path):
        target = tmp_path / "out"
        save_results([{"title": "x", "price": "1"}], str(target), "csv")
        header = (tmp_path / "out.csv").read_text().splitlines()[0]
        assert header == "title,price"


@pytest.fixture(autouse=True)
def fast_backoff(monkeypatch):
    """Keep the retry tests from actually sleeping for seconds."""
    monkeypatch.setattr("scraper.BACKOFF_BASE", 1.0)
    monkeypatch.setattr("scraper.random.uniform", lambda a, b: 0.0)
    monkeypatch.setattr("scraper.asyncio.sleep", _no_sleep)


async def _no_sleep(_seconds):
    return None


@pytest.mark.asyncio
class TestScrapeDataRetries:
    async def test_returns_on_first_success(self):
        calls = {"n": 0}

        async def fetcher(url, selector, proxy):
            calls["n"] += 1
            return [{"content": "ok"}]

        data = await scrape_data("https://x.example", ".a", fetcher=fetcher)
        assert data == [{"content": "ok"}]
        assert calls["n"] == 1

    async def test_retries_then_succeeds(self):
        calls = {"n": 0}

        async def fetcher(url, selector, proxy):
            calls["n"] += 1
            if calls["n"] < 3:
                raise ConnectionError("flaky")
            return [{"content": "ok"}]

        data = await scrape_data("https://x.example", ".a", retries=3, fetcher=fetcher)
        assert data == [{"content": "ok"}]
        assert calls["n"] == 3

    async def test_gives_up_and_returns_empty(self):
        calls = {"n": 0}

        async def fetcher(url, selector, proxy):
            calls["n"] += 1
            raise ConnectionError("always down")

        data = await scrape_data("https://x.example", ".a", retries=2, fetcher=fetcher)
        assert data == []
        assert calls["n"] == 2, "must stop at the retry limit, not loop forever"

    async def test_proxy_is_passed_through(self):
        seen = {}

        async def fetcher(url, selector, proxy):
            seen["proxy"] = proxy
            return []

        await scrape_data("https://x.example", ".a", proxy="http://p:1", fetcher=fetcher)
        assert seen["proxy"] == "http://p:1"
