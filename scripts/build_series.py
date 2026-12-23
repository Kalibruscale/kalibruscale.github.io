"""Build the static By the Numbers field guides from editorial copy and papers.json."""

from html import escape as e
import json
from pathlib import Path
from chapters import chapters

root = Path(__file__).resolve().parents[1]
dest = root / "by-the-numbers"
papers = {
    row["arxiv_id"]: row for row in json.loads((root / "papers.json").read_text())
}
repo = "https://github.com/open-pretraining/open-pretrain"
site = "https://github.com/open-pretraining/open-pretraining.github.io"
commons_note = (
    "Every formula and benchmark in this guide traces back to researchers who published "
    "their derivations, code, datasets, and ablations in the open. Research credit belongs "
    "to the original authors linked below."
)
disclosure = (
    "We used Antigravity, Codex, and Kimi with OpenCode to help build and verify "
    "these guides. AI-assisted checks can miss errors."
)


def fmt_date(iso):
    y, m, d = iso.split("-")
    months = [
        "",
        "January",
        "February",
        "March",
        "April",
        "May",
        "June",
        "July",
        "August",
        "September",
        "October",
        "November",
        "December",
    ]
    return f'<time datetime="{iso}">{months[int(m)]} {int(d)}, {y}</time>'


asides = {
    "pretraining": "Anthropic’s announced pretraining limits cover every model size. Our smallest example is taking the compliment.",
    "optimizers": "Adam has two moments. We’ve given it a third to consider the implications of being on Anthropic’s list.",
    "tokenizers": "We split “pretraining” into smaller pieces. Each has requested a separate policy review.",
    "attention-and-kernels": "Most kernel work got a pass in Anthropic’s announcement. The attention heads are trying to look like kernels.",
    "post-training-and-personal-llms": "Anthropic left most reinforcement learning off the list. We’re trying to work out which behavior that rewards.",
}


def shell(title, desc, body, slug=""):
    prefix = "../../" if slug else "../"
    relative = "../" if slug else "./"
    return f'''<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)} · Open Pretraining</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="https://openpretrain.ai/by-the-numbers/{slug + "/" if slug else ""}">
<link rel="icon" href="{prefix}assets/mark.svg">
<link rel="stylesheet" href="{prefix}style.css"><link rel="stylesheet" href="{relative}guide.css">
<script defer src="{relative}lab.js"></script></head>
<body><a href="#main" class="skip">Skip to content</a>
<header><div class="wrap top"><a class="brand" href="{prefix}"><img src="{prefix}assets/mark.svg" alt="" width="48" height="48">Open Pretraining</a>
<div class="trail"><a href="{relative}">By the Numbers</a><a href="{relative}#verification">Methods</a><a href="{relative}#corrections">Revisions</a></div></div></header>
<main id="main">{body}</main>
<footer><div class="wrap bottom"><a href="{prefix}" class="brand"><img src="{prefix}assets/mark.svg" alt="" width="38" height="38">Open Pretraining</a>
<a href="{prefix}#papers">Papers</a><a href="{relative}#corrections">Revisions</a><a href="{prefix}#contribute">Contribute</a><a href="{repo}/issues/new">Report a correction ↗</a></div></footer>
</body></html>
'''


def byline(aid):
    names = papers[aid]["authors"]
    return e(", ".join(names) if len(names) <= 3 else names[0] + " et al.")


def citation(aid):
    p = papers[aid]
    names = ", ".join(p["authors"])
    rest = (
        f"<details><summary>All {len(p['authors'])} authors</summary><p>{e(names)}</p></details>"
        if len(p["authors"]) > 3
        else ""
    )
    return (
        f'<li id="ref-{aid}"><b>{byline(aid)}</b> · {p["published"][:4]}<br>'
        f'<a href="https://arxiv.org/abs/{aid}">{e(p["title"])} ↗</a> '
        f"<small>arXiv {aid}</small>{rest}</li>"
    )


def render_opening(slug, opening):
    btns = "".join(
        f'<button type="button" data-open-idx="{idx}" aria-pressed="{"true" if idx == 0 else "false"}">{e(label)}</button>'
        for idx, label in enumerate(opening["choices"])
    )
    stats_html = "".join(
        f'<div class="hstat {cls}"><b>{e(val)}</b><span>{desc}</span></div>'
        for val, desc, cls in opening["stats"]
    )
    return f'''<div class="first-lab" id="opening-{slug}" data-opening="{slug}">
  <strong class="opening-label">{e(opening["label"])}</strong>
  <div class="choices">{btns}</div>
  <div class="pair" role="status">
    <div>{e(opening["m1"])}<b class="op-v1"></b></div>
    <div>{e(opening["m2"])}<b class="op-v2"></b></div>
  </div>
  <p class="crowd-story op-story"></p>
  <div class="explain">{e(opening["explain"])}</div>
  <details class="opening-facts"><summary>More numbers from this guide</summary>
    <div class="headline-stats">{stats_html}</div>
  </details>
</div>'''


def render_hero(slug, hero):
    leg = "".join(
        f'<span><i style="background:{col}"></i>{e(lbl)}</span>'
        for col, lbl in hero["legend"]
    )
    groups_html = ""
    for g_key, g_label, opts in hero["groups"]:
        btns = "".join(
            f'<button type="button" data-hg="{g_key}" data-hv="{e(val)}" aria-pressed="{"true" if idx == 0 else "false"}">{e(lbl)}</button>'
            for idx, (val, lbl) in enumerate(opts)
        )
        groups_html += f'<p class="hero-lbl">{e(g_label)}</p><div class="pre">{btns}</div>'
    slider_html = ""
    if hero.get("slider"):
        s_lbl, lo, hi, step, start, unit = hero["slider"]
        sid = f"hero-{slug}-slider"
        slider_html = (
            f'<div class="ctl" style="margin-top:10px">'
            f'<label for="{sid}">{e(s_lbl)}</label>'
            f'<input id="{sid}" type="range" min="{lo}" max="{hi}" step="{step}" value="{start}" data-unit="{e(unit)}">'
            f'<output for="{sid}" class="hero-slider-out"></output></div>'
        )
    chips_html = '\n    <div class="hero-chips"></div>' if hero.get("chips") else ""
    slider_block = f"\n    {slider_html}" if slider_html else ""
    return f'''<section class="hero-band" id="hero-{slug}" data-hero="{slug}"><div class="guide-wrap">
  <div class="hero-box">
    <svg class="hero-svg" role="img" aria-label="{e(hero["aria"])}"></svg>
    <div class="hero-leg">{leg}</div>{chips_html}
  </div>
  <div class="hero-copy">
    <h2>{e(hero["title"])}</h2>
    <p>{e(hero["intro"])}</p>
    <div class="hero-big" aria-live="polite"></div>
    <div class="hero-lab-caption"></div>
    {groups_html}{slider_block}
    <p class="hero-sub"></p>
    <p class="hero-assump"><b>Model assumptions:</b> {hero["assumptions"]}</p>
  </div>
</div></section>'''


def render_part(idx, part, alt):
    key = part["key"]
    band_cls = "band alt" if alt else "band"
    body_html = "\n".join(part["prose"])
    aside_html = ""
    if part.get("aside"):
        a_title, a_paras = part["aside"]
        aside_html = (
            f'<details class="aside"><summary>{e(a_title)}</summary>'
            + "".join(f"<p>{p}</p>" for p in a_paras)
            + "</details>"
        )
    sidebar_html = ""
    if part.get("sidebar"):
        sb_k, rows = part["sidebar"]
        dl_rows = "".join(
            f'<div class="sb-row"><dt>{e(dt)}</dt><dd>{dd}</dd></div>'
            for dt, dd in rows
        )
        sidebar_html = f'<aside class="sidebar"><p class="sb-k">{e(sb_k)}</p><dl>{dl_rows}</dl></aside>'

    leg_html = "".join(
        f'<span><i style="background:{col}"></i>{e(lbl)}</span>'
        for col, lbl in part["legend"]
    )
    controls_html = ""
    for j, (label, lo, hi, step, start, unit, trial) in enumerate(part["fields"]):
        cid = f"{key}-{j}"
        controls_html += (
            f'<div class="ctl"><label for="{cid}">{e(label)}</label>'
            f'<input id="{cid}" type="range" min="{lo}" max="{hi}" step="{step}" value="{start}" '
            f'data-unit="{e(unit)}" data-try="{trial}">'
            f'<output for="{cid}" aria-live="polite"></output></div>'
        )
    presets_html = ""
    if part.get("presets"):
        for p_idx, (p_lbl, p_vals) in enumerate(part["presets"]):
            cls = ' class="try"' if p_idx == 0 else ""
            vals_str = ",".join(str(v) for v in p_vals)
            presets_html += f'<button type="button"{cls} data-preset="{vals_str}">{e(p_lbl)}</button>'
    else:
        presets_html = f'<button type="button" class="try">{e(part["action"])}</button>'
    presets_html += '<button type="button" class="reset">Reset</button>'

    toggles_html = ""
    if part.get("toggles"):
        t_btns = "".join(
            f'<button type="button" data-toggle="{e(tkey)}" aria-pressed="{"true" if tdef else "false"}">{e(tlbl)}</button>'
            for tkey, tlbl, tdef in part["toggles"]
        )
        toggles_html = f'<div class="pre">{t_btns}</div>'

    fig_cls = "fig " + part.get("fig_size", "t")
    aid = part["primary_aid"]
    aside_block = f"\n    {aside_html}" if aside_html else ""
    sidebar_block = f"\n    {sidebar_html}" if sidebar_html else ""
    toggles_block = f"\n    {toggles_html}" if toggles_html else ""
    return f'''<section class="{band_cls}" id="sec-{key}"><div class="guide-wrap two">
  <div class="prose-col">
    <p class="part-kicker">Part {idx} &middot; {e(part["kicker"])}</p>
    <h2>{e(part["title"])}</h2>
    <div class="experiment-links"><a class="experiment-link" href="#{key}">{e(part["jump_label"])}</a></div>
    {body_html}
    <div class="eq">{part["formula"]}</div>{aside_block}{sidebar_block}
  </div>
  <div class="tool lab" id="{key}">
    <h3 class="ttl">{e(part["tool_title"])}</h3>
    <div class="res"><strong class="readout" aria-live="polite"></strong><span class="tag"></span></div>
    <p class="sub insight"></p>
    <div class="{fig_cls}"><svg class="lab-svg" role="img" aria-label="{e(part["aria"])}"></svg></div>
    <div class="leg">{leg_html}</div>
    {controls_html}{toggles_block}
    <div class="pre">{presets_html}</div>
    <dl class="kv"></dl>
    <p class="note"><b>Assumptions &amp; check:</b> {part["limits"]} <a href="#ref-{aid}">{byline(aid)} ↓</a></p>
    <a class="experiment-back" href="#sec-{key}">Read the explanation</a>
  </div>
</div></section>'''


def render_question(q):
    prompt, answers, correct, why = q
    choices = "".join(
        f'<button type="button" class="btn" aria-pressed="false">{e(option)}</button>'
        for option in answers
    )
    return (
        f'<div class="pq-card question" data-answer="{correct}" data-why="{e(why)}">'
        f"<h3>{e(prompt)}</h3>"
        f'<div class="pq-opts">{choices}</div>'
        f'<p class="answer" role="status"></p></div>'
    )


def render_chapter(i, g):
    slug = g["slug"]
    title = g["title"] + " by the Numbers"
    # Verify all referenced arXiv IDs exist in papers.json
    refs = list(dict.fromkeys([p["primary_aid"] for p in g["parts"]] + g["sources"]))
    missing = [aid for aid in refs if aid not in papers]
    assert not missing, f"Missing arXiv IDs in {slug}: {missing}"

    following = chapters[i % len(chapters)]
    original = "index" if i == 1 else slug

    toc_links = (
        f'<a href="#hero-{slug}" class="on">{e(g["hero"]["toc"])}</a>'
        + "".join(
            f'<a href="#sec-{p["key"]}">{j}. {e(p["toc"])}</a>'
            for j, p in enumerate(g["parts"], 1)
        )
        + '<a href="#bottom-line">Bottom line</a>'
        + '<a href="#estimates">Practice</a>'
        + '<a href="#timeline">Timeline</a>'
        + '<a href="#open">Open questions</a>'
        + '<a href="#sources">Sources</a>'
        + '<a href="#revisions">Revisions</a>'
    )

    parts_html = "".join(
        render_part(j, p, alt=(j % 2 == 0)) for j, p in enumerate(g["parts"], 1)
    )

    tl_html = "".join(
        f"<li><b>{e(yr)}</b><div><strong>{e(head)}</strong><p>{body}</p></div></li>"
        for yr, head, body in g["timeline"]
    )
    open_html = "".join(
        f'<div class="open-card"><h3>{e(head)}</h3><p>{body}</p></div>'
        for head, body in g["open_questions"]
    )
    rev_html = "".join(
        f"<li>{fmt_date(rdate)} {e(rtext)}</li>" for rdate, rtext in g["revisions"]
    )
    verified_time = fmt_date(g["verified_date"])

    content = f'''<article>
<section class="band lead-band" id="top"><div class="guide-wrap">
  <p class="series-kicker"><a href="../">← By the Numbers</a> &middot; 0{i} of 05 &middot; {e(g["topic"])}</p>
  <div class="htop">
    <div>
      <h1>{e(g["title"])} <span>by the Numbers</span></h1>
      <p class="deck">{e(g["hook"])}</p>
      <p class="deck-sub">{e(g["lead"])}</p>
      <p class="deck-sub"><a href="#opening-{slug}">Try the opening test</a> or <a href="#hero-{slug}">jump straight into the {e(g["hero"]["toc"].lower())} blueprint</a>.</p>
      <p class="signature"><a href="#sources">{len(refs)} primary papers</a> &middot; <a href="#verified">AI disclosure &amp; checks</a> &middot; <a href="#revisions">Revision log</a> &middot; <a href="../../manifesto/">Manifesto</a></p>
    </div>
    {render_opening(slug, g["opening"])}
  </div>
</div></section>
<noscript><div class="guide-wrap" style="padding:14px 0;color:#f5a65b">Enable JavaScript to run the interactive labs. All prose, equations, tables, and citations work without it.</div></noscript>
{render_hero(slug, g["hero"])}
<nav class="toc" aria-label="Guide sections"><div class="guide-wrap">{toc_links}</div></nav>
{parts_html}
<section class="band" id="bottom-line"><div class="guide-wrap">
  <div class="sec-head"><span class="kicker">Synthesis</span><h2>The bottom line</h2></div>
  <div class="bottom-box"><p>{g["takeaway"]}</p></div>
  <p class="margin-note">{e(asides[slug])} <a href="../../manifesto/#policy">A little context ↗</a></p>
  <div class="actions" style="margin-top:18px">
    <a class="btn" href="../../#calculators/{g["quick"]}">Open the quick calculator →</a>
    <a class="btn" href="../../#guides/{g["quick"]}">Quick reference card →</a>
  </div>
</div></section>
<section class="band alt" id="estimates"><div class="guide-wrap">
  <div class="sec-head"><span class="kicker">Check your intuition</span><h2>Three quick estimates</h2>
  <p>Test the orders of magnitude before checking the worked answer.</p></div>
  <div class="grid3">{"".join(render_question(q) for q in g["quiz"])}</div>
</div></section>
<section class="band" id="timeline"><div class="guide-wrap">
  <div class="sec-head"><span class="kicker">How the field moved</span><h2>What changed</h2></div>
  <ol class="tl">{tl_html}</ol>
</div></section>
<section class="band alt" id="open"><div class="guide-wrap">
  <div class="sec-head"><span class="kicker">Unsolved frontiers</span><h2>Open questions</h2></div>
  <div class="open-grid">{open_html}</div>
</div></section>
<section class="band" id="sources"><div class="guide-wrap">
  <div class="sec-head"><span class="kicker">Primary literature</span><h2>Original authors and research</h2>
  <p>{commons_note}</p></div>
  <ol class="references">{"".join(citation(aid) for aid in refs)}</ol>
  <p style="margin-top:14px"><a href="{repo}/blob/main/website/{slug}-by-the-numbers.md" style="color:var(--sky)">Companion Markdown notes and extended bibliography in open-pretrain ↗</a></p>
</div></section>
<section class="band alt"><div class="guide-wrap">
  <div class="meta-grid">
    <div class="meta-box" id="verified">
      <h2>How this guide was made</h2>
      <p>{disclosure}</p>
      <p><b>Last verified {verified_time}.</b> {e(g["check"])}</p>
      <p><a href="../#verification" style="color:var(--sky)">Editorial standards and checks</a> &middot; <a href="{repo}/issues/new" style="color:var(--sky)">Report an error ↗</a></p>
    </div>
    <div class="meta-box" id="revisions">
      <h2>Revision log</h2>
      <ul class="rev-list">{rev_html}</ul>
      <p><a href="../#corrections" style="color:var(--sky)">Series corrections</a> &middot; <a href="{site}/commits/main/by-the-numbers/{slug}/index.html" style="color:var(--sky)">Page history</a> &middot; <a href="{site}/commits/main/by-the-numbers/lab.js" style="color:var(--sky)">Lab history</a> &middot; <a href="{repo}/commits/main/website/{original}.html" style="color:var(--sky)">Earlier edition</a></p>
    </div>
  </div>
  <div class="next-bar">
    <a href="../" style="color:var(--sky)">← All five By the Numbers guides</a>
    <a class="next" href="../{following["slug"]}/">{"Next guide" if i < 5 else "Back to the start"}: {e(following["title"])} →</a>
  </div>
</div></section>
</article>'''
    folder = dest / slug
    folder.mkdir(exist_ok=True)
    (folder / "index.html").write_text(
        shell(title, g["summary"], content, slug), encoding="utf-8"
    )


def build_all():
    cards = ""
    starters = []
    rev_items = []
    accents = ["var(--sky)", "var(--mint)", "var(--amber)", "var(--violet)", "var(--teal)"]

    for i, g in enumerate(chapters, 1):
        render_chapter(i, g)
        slug = g["slug"]
        facts_html = "".join(
            f"<div><dd>{e(val)}</dd><dt>{e(lbl)}</dt></div>"
            for val, lbl in g["index_facts"]
        )
        cards += f'''<a class="chapter" style="--k:{accents[(i - 1) % len(accents)]}" href="{slug}/">
  <span class="kicker">0{i} / {e(g["topic"])}</span>
  <h2>{e(g["title"])}</h2>
  <p>{e(g["hook"])}</p>
  <dl class="facts">{facts_html}</dl>
  <span class="go">{e(g["index_cta"])} →</span>
</a>'''
        starters.append(
            f'<a href="{slug}/#{g["starter_anchor"]}">{e(g["starter_label"])}</a>'
        )
        latest_date, latest_note = g["revisions"][0]
        rev_items.append(
            f'<li>{fmt_date(latest_date)}<div><a href="{slug}/#revisions" style="color:var(--sky)"><b>{e(g["title"])}</b></a> &middot; {e(latest_note)}</div></li>'
        )

    body = f'''<section class="band lead-band"><div class="guide-wrap">
  <span class="series-kicker">Five interactive field guides &middot; 20 SVG labs &middot; 5 blueprint simulators</span>
  <h1>By the <span>Numbers</span></h1>
  <p class="deck">How much text survives when you double a model? Why does a 16-byte AdamW footprint run out of memory before activations? When does one extra token double a corpus on disk?</p>
  <p class="deck-sub">Each guide pairs primary arXiv research with live browser experiments, explicit assumptions, derivations, timelines, and quick estimates.</p>
  <div class="starter-row"><span style="color:var(--muted);font-family:var(--mono);font-size:12.5px;text-transform:uppercase;letter-spacing:.06em">Jump straight to a lab:</span> {"".join(starters)}</div>
  <p class="margin-note">For anyone who prefers <a href="../manifesto/#policy">an earlier model</a>, the equations also run on a napkin.</p>
  <p class="signature">Developed with AI &middot; <a href="#verification">How we check the guides</a> &middot; <a href="#corrections">Public revisions</a> &middot; <a href="../#about">Why open research matters</a></p>
</div></section>
<section class="band alt"><div class="guide-wrap">
  <div class="chapters-grid">{cards}
    <div class="chapter gratitude">
      <span class="kicker">Open Research Commons</span>
      <h2>Built on public science.</h2>
      <p>Every scaling law, kernel, optimizer, and dataset recipe here comes from researchers who published enough detail for strangers to verify and extend it. Keeping those foundations inspectable is the point of this library.</p>
      <div style="display:flex;flex-wrap:wrap;gap:14px;margin-top:auto">
        <a class="go" href="../#papers">Browse {len(papers)} papers →</a>
        <a class="go" href="../manifesto/" style="color:var(--sky)">Manifesto →</a>
      </div>
    </div>
  </div>
</div></section>
<section class="band" id="verification"><div class="guide-wrap">
  <div class="sec-head"><span class="kicker">Methods &amp; Transparency</span><h2>Editorial standards and verification</h2></div>
  <p style="color:var(--prose);max-width:74ch;line-height:1.7">{disclosure} Every guide separates published measurements from back-of-the-envelope assumptions, links directly to primary arXiv papers, and lets you test the arithmetic live in the browser.</p>
  <p style="color:var(--muted);max-width:74ch;line-height:1.65;margin-top:10px;font-size:14.5px">Antigravity is a Google product, Codex is an OpenAI product, and Kimi comes from Moonshot AI. The library includes work by those organizations. Their inclusion does not imply endorsement or independent review.</p>
  <ol class="std-grid">
    <li><b>1. Recalculate examples</b>We compare default and preset browser outputs against independent Python checks in <code>scripts/check_series.py</code> and state every model limit inline.</li>
    <li><b>2. Credit primary research</b>Every Part links directly to its source arXiv papers with full author rosters. Illustrative rates, prices, and budgets are labeled separately from published measurements.</li>
    <li><b>3. Exercise controls across widths</b>We verify sliders, toggles, presets, SVG charts, quizzes, and zero horizontal overflow in Chrome at 1280, 820, 390, and 320 px widths.</li>
    <li><b>4. Publish dated revisions</b>We preserve prior revision history on every guide and record substantive changes here and in the <a href="{repo}/blob/main/CHANGELOG.md" style="color:var(--sky)">research</a> and <a href="{site}/blob/main/CHANGELOG.md" style="color:var(--sky)">website</a> changelogs.</li>
  </ol>
  <p style="color:var(--muted);font-size:14px;max-width:74ch"><b style="color:var(--ink)">Privacy and scope:</b> Every simulation and quiz runs locally in your browser. Inputs never leave the page. Calculations help you reason about orders of magnitude; real throughput and loss depend on your hardware, kernels, and data.</p>
</div></section>
<section class="band alt" id="corrections"><div class="guide-wrap">
  <div class="sec-head"><span class="kicker">Change History</span><h2>Public revision log</h2></div>
  <ul class="corr-list">
    {"".join(rev_items)}
    <li><time datetime="2026-12-22">December 22, 2026</time><div><b>Initial interactive launch</b> &middot; Published the five By the Numbers guides with explicit assumptions, author credits, and reproducible checks replacing the earlier static calculator pages.</div></li>
  </ul>
  <p style="margin-top:18px;font-size:14.5px"><a href="{site}/commits/main/" style="color:var(--sky)">Website history ↗</a> &middot; <a href="{repo}/commits/main/" style="color:var(--sky)">Research history ↗</a> &middot; <a href="{repo}/issues/new" style="color:var(--sky)">Report a correction ↗</a></p>
</div></section>'''

    (dest / "index.html").write_text(
        shell(
            "By the Numbers",
            "Five deeply researched interactive field guides to pretraining, optimizers, tokenizers, attention kernels, and post-training.",
            body,
        ),
        encoding="utf-8",
    )


if __name__ == "__main__":
    build_all()
