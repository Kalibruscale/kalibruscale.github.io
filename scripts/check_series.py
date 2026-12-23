"""Exercise the published HTML and independently check default and preset results."""

from math import isclose
import sys
from playwright.sync_api import sync_playwright

base = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000/"


def _anatomy_active(d, L):
    vocab = 50304 if d <= 1024 else 128256
    tied = 1 if d <= 1024 else 2
    return (tied * vocab * d + L * 10.5 * d * d) / 1e9


expected = {
    # Pretraining
    "budget": (20.0, 10.0),
    "deadline": (120e18 / 400e12 / 3600, 120e18 / 400e12 / 3600 / 6.4),
    "repeat": (4.0, 8.0),
    "anatomy": (_anatomy_active(4096, 32), _anatomy_active(7168, 60)),
    # Optimizers
    "buffers": (16.0, 13.2),
    "batch": (1024.0, 128.0),
    "race": (108.0, 96.0),
    "schedules": (100.0, 100.0),
    # Tokenizers
    "pieces": (10.0, 3.0),
    "width": (2.0, 4.0),
    "table": (38.4, 76.8),
    "patches": (10.0, 6.0),
    # Attention & Kernels
    "pairs": (float(sum(range(17))), float(sum(range(33)))),
    "cache": (4.0, 1.0),
    "window": (65 * 1024.0, 185 * 1024.0),
    "kernels": ((16 * 1024 * 128000 * 8) / 1e9, (32 * 1024 * 256000 * 8) / 1e9),
    # Post-training & Personal LLMs
    "rollouts": (262144.0, 524288.0),
    "odds": (25.0, (1 - 0.75**8) * 100),
    "adapter": (131072.0, 524288.0),
    "personal": (None, None),  # checked for monotonicity & non-NaN below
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
    assert len(urls) == 5, urls
    for width in (1280, 820, 390, 320):
        seen = set()
        page.set_viewport_size({"width": width, "height": 850})
        for url in [base + "manifesto/", base + "by-the-numbers/", *urls]:
            page.goto(url)
            page.evaluate("document.fonts.ready")
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"), (
                width,
                url,
                page.evaluate("document.documentElement.scrollWidth"),
                page.evaluate("innerWidth"),
            )
            assert page.evaluate(
                """[...document.links].every(a=>a.pathname!==location.pathname||!a.hash||document.getElementById(a.hash.slice(1)))"""
            ), url
            if url not in urls:
                continue
            assert "build and verify" in page.inner_text("#verified")
            assert page.locator("#sources li").count() >= 10, url
            assert page.locator(".question").count() == 3, url
            assert page.locator(".tl li").count() >= 5, url
            assert page.locator(".open-card").count() >= 4, url

            # Exercise opening micro-lab
            open_btns = page.locator("[data-opening] [data-open-idx]")
            assert open_btns.count() == 3
            for i in range(3):
                open_btns.nth(i).click()
                assert page.locator("[data-opening] .op-v1").inner_text().strip()

            # Exercise blueprint hero controls & SVG
            hero_svg = page.locator(".hero-svg")
            assert hero_svg.evaluate("el => el.children.length > 0"), url
            for btn in page.locator("[data-hero] [data-hg]").all():
                btn.click()
                assert "NaN" not in page.locator("[data-hero]").inner_text()
                assert "Infinity" not in page.locator("[data-hero]").inner_text()

            # Exercise all deep SVG labs
            for lab in page.locator(".tool.lab").all():
                key = lab.get_attribute("id")
                seen.add(key)
                start, trial = expected[key]
                value = lab.locator(".readout")
                assert lab.locator(".lab-svg").evaluate("el => el.children.length > 0"), key
                v0 = float(value.get_attribute("data-value"))
                if start is not None:
                    assert isclose(v0, start, rel_tol=1e-4), (key, v0, start)
                lab.locator(".try").click()
                v1 = float(value.get_attribute("data-value"))
                if trial is not None:
                    assert isclose(v1, trial, rel_tol=1e-4), (key, v1, trial)
                else:
                    assert v1 > v0, (key, v0, v1)
                for field in lab.locator('input[type="range"]').all():
                    for bound in ("min", "max"):
                        field.fill(field.get_attribute(bound))
                        txt = lab.inner_text()
                        assert "NaN" not in txt and "Infinity" not in txt, (key, bound)
                        assert page.evaluate(
                            "document.documentElement.scrollWidth<=innerWidth"
                        ), (width, key, bound)
                lab.locator(".reset").click()
                v_reset = float(value.get_attribute("data-value"))
                assert isclose(v_reset, v0, rel_tol=1e-4), (key, v_reset, v0)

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
        assert seen == set(expected), (seen, set(expected))
        assert not errors, errors
        print(
            "All 20 SVG labs, 5 heroes, 5 opening micro-labs, credits, quizzes, layout & anchors passed at",
            width,
            flush=True,
        )
    browser.close()
