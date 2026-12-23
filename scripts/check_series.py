"""Exercise the published HTML and independently check default and preset results."""

from math import isclose
import sys
from playwright.sync_api import sync_playwright

base = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000/"
expected = {
    "budget": (20, 10),
    "deadline": (120e18 / 400e12 / 3600, 120e18 / 400e12 / 3600 / 6.4),
    "repeat": (4, 8),
    "buffers": (16, 13.2),
    "batch": (1024, 128),
    "race": (108, 96),
    "pieces": (10, 3),
    "width": (2, 4),
    "table": (38.4, 76.8),
    "pairs": (sum(range(17)), sum(range(33))),
    "cache": (4, 1),
    "window": (65 * 1024, 185 * 1024),
    "rollouts": (262144, 524288),
    "odds": (25, (1 - 0.75**8) * 100),
    "adapter": (131072, 524288),
}
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome")
    page = browser.new_page()
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("response", lambda r: errors.append(r.url) if r.status >= 400 else None)
    page.goto(base)
    page.click('nav a[href="by-the-numbers/"]')
    urls = page.locator("a.chapter").evaluate_all("links=>links.map(a=>a.href)")
    assert len(urls) == 5
    for width in (1280, 390, 320, 820):
        seen = set()
        page.set_viewport_size({"width": width, "height": 850})
        for url in [base + "manifesto/", base + "by-the-numbers/", *urls]:
            page.goto(url)
            page.evaluate("document.fonts.ready")
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"), (
                width,
                url,
            )
            assert page.evaluate(
                """[...document.links].every(a=>a.pathname!==location.pathname||!a.hash||document.getElementById(a.hash.slice(1)))"""
            ), url
            if url not in urls:
                continue
            assert "build and verify" in page.inner_text("#verified")
            assert page.locator("#sources li").count() >= 3
            assert page.locator(".question").count() == 3
            for lab in page.locator(".lab").all():
                key = lab.get_attribute("id")
                seen.add(key)
                start, trial = expected[key]
                value = lab.locator(".readout")
                assert isclose(float(value.get_attribute("data-value")), start), key
                lab.locator(".try").click()
                assert isclose(float(value.get_attribute("data-value")), trial), key
                for field in lab.locator("input").all():
                    for bound in ("min", "max"):
                        field.fill(field.get_attribute(bound))
                        assert (
                            "NaN" not in lab.inner_text()
                            and "Infinity" not in lab.inner_text()
                        )
                        assert page.evaluate(
                            "document.documentElement.scrollWidth<=innerWidth"
                        ), (width, key, bound)
                lab.locator(".reset").click()
                assert isclose(float(value.get_attribute("data-value")), start), key
            for q in page.locator(".question").all():
                choices = q.locator("button")
                answer = int(q.get_attribute("data-answer"))
                for i in ((answer + 1) % choices.count(), answer):
                    choices.nth(i).click()
                    assert (
                        q.locator(".answer")
                        .inner_text()
                        .startswith("Correct." if i == answer else "The answer is ")
                    )
                    assert q.locator(".correct").count() == 1
        assert seen == set(expected)
        assert not errors, errors
        print(
            "All experiments, credits, quiz feedback, layout and anchors passed at",
            width,
            flush=True,
        )
    browser.close()
