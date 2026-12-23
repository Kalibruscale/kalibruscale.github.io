"""Exercise the published HTML and independently check default and preset results."""

from math import exp, isclose, log, sqrt
from pathlib import Path
import sys
import xml.etree.ElementTree as ET
from playwright.sync_api import sync_playwright

base = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000/"


def _anatomy_active(d, L):
    vocab = 50304 if d <= 1024 else 128256
    tied = 1 if d <= 1024 else 2
    return (tied * vocab * d + L * 10.5 * d * d) / 1e9


def _testtime_cents(R, K):
    B, Lp, to = 32, 1000, 200 + R
    Wg, kvB, bw, rate = 16, 131072, 3350, 2.5
    hbm_gb = K * to * (Wg / B + ((Lp + 0.5 * to) * kvB) / 1e9)
    return (hbm_gb / bw / 3600) * rate * 100


def _dragon_vocab_emb_share(V, d, tied=True):
    backbone = 122 * d * d + 25 * d
    emb = (1 if tied else 2) * V * d
    return (100 * emb) / (backbone + emb)


def _dragon_vram_peak(B, S, vK, muon=True, ckpt=True, chunk_ce=True):
    V, L, d = vK * 1024, 12, 768
    muonN, normsN, embN = 71958528, 20736, V * d
    adamN = embN + normsN
    static_gb = (muonN * 12 + adamN * 16) / 1e9 if muon else ((muonN + adamN) * 16) / 1e9
    act_gb = (L * B * S * d * 2 + 34 * B * S * d) / 1e9 if ckpt else (L * 34 * B * S * d) / 1e9
    logit_rows = min(B * S, 512) if chunk_ce else B * S
    logits_gb = (logit_rows * V * 8) / 1e9
    return static_gb + act_gb + logits_gb + 0.65


expected = {
    # Pretraining
    "budget": (20.0, 10.0),
    "deadline": (120e18 / 400e12 / 3600, 120e18 / 400e12 / 3600 / 6.4),
    "repeat": (4.0, 8.0),
    "anatomy": (_anatomy_active(4096, 32), _anatomy_active(7168, 60)),
    "precision": (8.0 * (1 - exp(-16 / 2.0)), 16.0 * (1 - exp(-8 / 2.0))),
    # Optimizers
    "buffers": (16.0, 13.2),
    "batch": (1024.0, 128.0),
    "race": (108.0, 96.0),
    "schedules": (100.0, 100.0),
    "stability": (sqrt(100.0 / 180.0), sqrt(100.0 / 360.0)),
    # Tokenizers
    "pieces": (10.0, 3.0),
    "width": (2.0, 4.0),
    "table": (38.4, 76.8),
    "patches": (10.0, 6.0),
    "fertility": (1.0, 4.2),
    # Attention & Kernels
    "pairs": (float(sum(range(17))), float(sum(range(33)))),
    "cache": (4.0, 1.0),
    "window": (65 * 1024.0, 185 * 1024.0),
    "kernels": ((16 * 1024 * 128000 * 8) / 1e9, (32 * 1024 * 256000 * 8) / 1e9),
    "roofline": (3.35, 214.4),
    # Post-training & Personal LLMs
    "rollouts": (262144.0, 524288.0),
    "odds": (25.0, (1 - 0.75**8) * 100),
    "adapter": (131072.0, 524288.0),
    "personal": (None, None),  # checked for monotonicity & non-NaN below
    "testtime": (_testtime_cents(1800, 1), _testtime_cents(15800, 1)),
    # How to Pretrain Your Dragon
    "dragon_corpus": ((20 * 85.0) / (5.73 + 1500.0), (20 * 45.0) / 0.09),
    "dragon_vocab": (_dragon_vocab_emb_share(16384, 768), _dragon_vocab_emb_share(128000, 768)),
    "dragon_vram": (_dragon_vram_peak(4, 1024, 16), _dragon_vram_peak(16, 2048, 56)),
    "dragon_loop": (float(4 * 16 * 1024), float(2 * 64 * 1024)),
    "dragon_eval": ((2.4 / log(2)) / 3.6, (2.3 / log(2)) / 3.25),
}

with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome")
    page = browser.new_page()
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("response", lambda r: errors.append(r.url) if r.status >= 400 else None)
    page.goto(base)
    page.click('nav a[href="guides/"]')
    urls = page.locator("a.chapter").evaluate_all("links=>links.map(a=>a.href)")
    assert len(urls) == 6, urls
    # Verify legacy /by-the-numbers/ redirects cleanly to /guides/
    page.goto(base + "by-the-numbers/optimizers/")
    page.wait_for_url("**/guides/optimizers/**")
    # Verify XML sitemap and robots.txt
    repo_root = Path(__file__).resolve().parents[1]
    sm_root = ET.fromstring((repo_root / "sitemap.xml").read_text(encoding="utf-8"))
    sm_locs = [el.text for el in sm_root.iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
    assert len(sm_locs) == 10, sm_locs
    assert "https://openpretrain.ai/guides/" in sm_locs
    assert "https://openpretrain.ai/sitemap/" in sm_locs
    assert "Sitemap: https://openpretrain.ai/sitemap.xml" in (repo_root / "robots.txt").read_text(encoding="utf-8")

    for width in (1280, 820, 390, 320):
        seen = set()
        page.set_viewport_size({"width": width, "height": 850})
        for url in [base + "manifesto/", base + "guides/", base + "sitemap/", *urls]:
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
            assert page.locator("#sources li").count() >= 14, url
            assert page.locator(".question").count() >= 3, url
            assert page.locator(".debate-box").count() >= 3, url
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
            if url.endswith("/how-to-pretrain-your-dragon/"):
                hero_cap = page.locator("[data-hero] .hero-lab-caption").inner_text()
                assert "18.6h Chinchilla" in hero_cap, hero_cap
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
                for toggle in lab.locator("[data-toggle]").all():
                    toggle.click()
                    txt = lab.inner_text()
                    assert "NaN" not in txt and "Infinity" not in txt, (key, "toggle")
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
            "All 30 SVG labs, 6 heroes, 6 opening micro-labs, debates, quizzes, layout & anchors passed at",
            width,
            flush=True,
        )
    browser.close()
