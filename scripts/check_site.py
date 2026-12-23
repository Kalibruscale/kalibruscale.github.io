"""Smoke-test a preview or deployment with Playwright and local Chrome."""

import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000/"
root = Path(__file__).resolve().parents[1]
records = json.loads((root / "papers.json").read_text())
corpus = [
    json.loads(line) for line in (root / "abstracts.jsonl").read_text().splitlines()
]
assert len(records) == len(corpus) > 0
ids = {row["arxiv_id"] for row in records}
assert len(ids) == len(records)
text = (root / "abstracts.txt").read_text()
for record, item in zip(records, corpus):
    assert record["arxiv_id"] == item["arxiv_id"]
    assert record["abstract"] == item["abstract"] and item["abstract"] in text
    assert item["abs_url"] == "https://arxiv.org/abs/" + item["arxiv_id"]
    assert item["abs_url"] in text
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome", headless=True)
    page = browser.new_page(permissions=["clipboard-read", "clipboard-write"])
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on(
        "response",
        lambda response: (
            errors.append(response.url) if response.status >= 400 else None
        ),
    )
    page.goto(url, wait_until="networkidle")
    page.wait_for_selector(".paper-row")
    assert int(page.inner_text("#count")) == len(records)
    page.keyboard.press("/")
    assert page.evaluate("document.activeElement.id") == "query"
    page.fill("#query", "2203.15556")
    assert page.inner_text("#count") == "1"
    page.click(".paper-row")
    assert page.get_attribute("#paper a", "href") == "https://arxiv.org/abs/2203.15556"
    page.click("#cite")
    page.wait_for_function("document.querySelector('#cite').textContent==='Copied'")
    page.keyboard.press("Escape")
    page.fill("#query", "no_such_article_12345")
    page.click("#reset")
    page.select_option("#sort", "new")
    for i in range(9):
        page.select_option("#topic", str(i))
        assert int(page.inner_text("#count")) == sum(p["topic"] == i for p in records)
    page.select_option("#topic", "")
    page.click('[data-step="1"]')
    assert "11–20" in page.inner_text("#pages")
    for ext in ("txt", "jsonl"):
        with page.expect_download() as result:
            page.click(f'a[download][href="abstracts.{ext}"]')
        assert (
            result.value.path().read_bytes()
            == (root / ("abstracts." + ext)).read_bytes()
        )
    routes = [
        "compute",
        "optimizer",
        "tokenizer",
        "attention",
        "rollouts",
        "personal",
        "dragon",
    ]
    for width in (1440, 1280, 1120, 820, 390, 320):
        page.set_viewport_size({"width": width, "height": 850})
        for route in [
            "",
            "about",
            "contribute",
            "guides",
            *["guides/" + slug for slug in routes],
            *["calculators/" + slug for slug in routes],
        ]:
            page.goto(url + "#" + route)
            page.wait_for_timeout(110)
            assert page.evaluate(
                "document.documentElement.scrollWidth <= innerWidth"
            ), (width, route)
            if width >= 1120 and route == "":
                tops = page.locator("nav a").evaluate_all(
                    "els => els.map(a => Math.round(a.getBoundingClientRect().top))"
                )
                assert len(tops) == 6 and len(set(tops)) == 1, (width, tops)
            if route == "guides":
                assert page.locator('#page a[href$=".md"]').count() == 0
                assert page.locator('#page .cards a[href^="#guides/"]').count() == len(
                    routes
                )
            if route.startswith(("guides/", "calculators/")):
                assert page.locator('#page a[href$=".md"]').count() == 0
                links = page.locator(
                    '#page a[href^="https://arxiv.org/abs/"]'
                ).evaluate_all("els=>els.map(a=>a.href)")
                assert links and all(link.rsplit("/", 1)[1] in ids for link in links)
            if route.startswith("calculators/"):
                before = page.inner_text(".stats")
                assert "NaN" not in before and "Infinity" not in before
                page.locator(".inputs input").first.fill("0")
                assert "allowed range" in page.inner_text(".stats")
                page.click("#defaults")
                assert before == page.inner_text(".stats")
        print("Layout and calculator checks passed", width)
    page.goto(url + "#calculators/tokenizer")
    page.locator(".inputs input").first.fill("65536")
    assert "uint16" in page.inner_text(".stats")
    page.locator(".inputs input").first.fill("65537")
    assert "uint32" in page.inner_text(".stats")
    page.click(".hamburger")
    page.click('nav a[href="#contribute"]')
    page.wait_for_selector("#page h1:text('Contribute')")
    assert not errors, errors
    browser.close()
print("Catalog, sources, downloads, dialogs and navigation passed")
