"""Build the static interactive field guides from editorial copy and papers.json."""

from html import escape as e
import json
from pathlib import Path
from chapters import chapters

root = Path(__file__).resolve().parents[1]
dest = root / "guides"
legacy_dest = root / "by-the-numbers"
papers = {
    row["arxiv_id"]: row for row in json.loads((root / "papers.json").read_text())
}
repo = "https://github.com/open-pretraining/open-pretrain"
site = "https://github.com/open-pretraining/open-pretraining.github.io"
commons_note = (
    "Every formula, benchmark, and ablation in this guide traces back to researchers who "
    "published their methods, derivations, and empirical results in public—with many also "
    "releasing code, weights, datasets, and failure analyses. Research credit belongs to "
    "the original authors linked below."
)
disclosure = (
    'Maintained by <a href="https://tryardent.com">Ardent</a>. '
    "We used Antigravity, Codex, and Kimi with OpenCode to help build and verify "
    "these guides. AI-assisted checks can miss errors."
)

# Map dark neon hex colors from guide modules to high-contrast daylight editorial tokens
LIGHT_COLOR_MAP = {
    "#38bdf8": "var(--c1)",  # deep steel-navy
    "#42dfa9": "var(--c3)",  # emerald
    "#f5a65b": "var(--c2)",  # burnt ochre
    "#b4a0ff": "var(--c4)",  # violet
    "#f26d7d": "var(--c6)",  # crimson
    "#2dd4bf": "var(--c5)",  # teal
    "#2d3c52": "#9aa3b2",
    "#2a3b55": "#9aa3b2",
    "#263854": "#9aa3b2",
}


def map_light_color(col):
    return LIGHT_COLOR_MAP.get(col.lower(), col)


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
    "how-to-pretrain-your-dragon": "An 8 GB consumer GPU is apparently enough to train a small Dragon—and apparently also enough to require a policy fallback.",
}


def shell(title, desc, body, slug=""):
    prefix = "../../" if slug else "../"
    relative = "../" if slug else "./"
    url = f"https://openpretrain.ai/guides/{slug + '/' if slug else ''}"
    og_type = "article" if slug else "website"
    og_img = (
        "https://openpretrain.ai/assets/og-dragon.png"
        if slug == "how-to-pretrain-your-dragon"
        else "https://openpretrain.ai/assets/og-series.png"
    )
    og_alt = (
        "How to Pretrain Your Dragon (LLM) — 214 open papers and an 8.0 GB VRAM ledger to pretrain an 85M Transformer from scratch."
        if slug == "how-to-pretrain-your-dragon"
        else f"{title} — Open Pretraining interactive field guides."
    )
    full_title = f"{title} · Open Pretraining"
    return f'''<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#F5F6F0">
<title>{e(full_title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="Open Pretraining">
<meta property="og:title" content="{e(full_title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{og_img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(og_alt)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(full_title)}">
<meta name="twitter:description" content="{e(desc)}">
<meta name="twitter:image" content="{og_img}">
<meta name="twitter:image:alt" content="{e(og_alt)}">
<link rel="icon" href="{prefix}assets/mark.svg">
<link rel="stylesheet" href="{prefix}style.css"><link rel="stylesheet" href="{relative}guide.css">
<script defer src="{relative}lab.js"></script></head>
<body><a href="#main" class="skip">Skip to content</a>
<header><div class="wrap top"><a class="brand" href="{prefix}"><img src="{prefix}assets/mark.svg" alt="" width="34" height="34">Open Pretraining</a>
<div class="trail"><a href="{relative}">Guides</a><a href="{prefix}#calculators">Calculators</a><a href="{prefix}#papers">Papers</a><a href="{prefix}manifesto/#debate">Debate</a><a href="{relative}#verification">Methods</a></div></div></header>
<main id="main">{body}</main>
<footer><div class="wrap bottom"><a href="{prefix}" class="brand"><img src="{prefix}assets/mark.svg" alt="" width="30" height="30">Open Pretraining</a>
<a href="{prefix}#papers">Papers ({len(papers)})</a><a href="{relative}">Guides</a><a href="{prefix}#calculators">Calculators</a><a href="{prefix}#about">About</a><a href="{prefix}manifesto/">Manifesto</a><a href="{prefix}sitemap/">Site map</a><a href="{relative}#corrections">Revisions</a><a href="{prefix}#contribute">Contribute</a><a href="{repo}/issues/new">Report a correction ↗</a><a href="https://tryardent.com">By Ardent ↗</a></div></footer>
</body></html>
'''


def write_redirect(path, target_rel, canonical_url, title):
    path.parent.mkdir(parents=True, exist_ok=True)
    html = f'''<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)} · Open Pretraining</title>
<link rel="canonical" href="{canonical_url}">
<meta http-equiv="refresh" content="0; url={target_rel}">
<script>location.replace("{target_rel}" + location.hash);</script>
</head><body>
<p>Moved to <a href="{target_rel}">{e(title)}</a>.</p>
</body></html>
'''
    path.write_text(html, encoding="utf-8")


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
    slider_block = ""
    if hero.get("slider"):
        s_lbl, lo, hi, step, start, unit = hero["slider"]
        sid = f"hero-{slug}-slider"
        slider_block = (
            f'\n    <div class="ctl" style="margin-top:10px">'
            f'<label for="{sid}">{e(s_lbl)}</label>'
            f'<input id="{sid}" type="range" min="{lo}" max="{hi}" step="{step}" value="{start}" data-unit="{e(unit)}">'
            f'<output for="{sid}" class="hero-slider-out"></output></div>'
        )
    chips_html = '\n    <div class="hero-chips"></div>' if hero.get("chips") else ""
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


def render_part_debate(d):
    if not d:
        return ""
    title = e(d.get("title", "Where researchers disagree"))
    summary = d.get("summary", "")
    positions = d.get("positions", [])
    items = []
    aids = list(d.get("aids") or d.get("citations") or [])
    for item in positions:
        lbl, body = item[0], item[1]
        items.append(f"<li><b>{e(lbl)}:</b> {body}</li>")
        if len(item) > 2 and isinstance(item[2], list):
            aids.extend(item[2])
    list_html = f"<ul>{''.join(items)}</ul>" if items else ""
    sum_html = f"<p>{summary}</p>" if summary else ""
    aids = list(dict.fromkeys(aids))
    cite_html = ""
    if aids:
        links = " &middot; ".join(
            f'<a href="#ref-{aid}">{aid}</a>' for aid in aids if aid in papers
        )
        if links:
            cite_html = f'<p class="db-cites">Primary papers: {links}</p>'
    return f'\n    <div class="debate-box"><p class="db-k">Active debate</p><h3>{title}</h3>{sum_html}{list_html}{cite_html}</div>'


def render_guide_debate_card(d):
    title = e(d["title"])
    q_html = f'<p class="db-q">{d["question"]}</p>' if d.get("question") else ""
    rows = []
    aids = list(d.get("aids") or d.get("citations") or [])
    if d.get("sides"):
        for item in d["sides"]:
            lbl, body = item[0], item[1]
            rows.append(f"<p><b>{e(lbl)}:</b> {body}</p>")
            if len(item) > 2 and isinstance(item[2], list):
                aids.extend(item[2])
    else:
        for pair in (("side_a", "side_b"), ("claim_a", "claim_b"), ("position_a", "position_b"), ("camp_a", "camp_b")):
            if pair[0] in d and pair[1] in d:
                a, b = d[pair[0]], d[pair[1]]
                if isinstance(a, tuple):
                    rows.append(f"<p><b>{e(a[0])}:</b> {a[1]}</p>")
                    rows.append(f"<p><b>{e(b[0])}:</b> {b[1]}</p>")
                else:
                    rows.append(f"<p><b>Case A:</b> {a}</p>")
                    rows.append(f"<p><b>Case B:</b> {b}</p>")
                break
    tail = d.get("verdict") or d.get("synthesis") or d.get("numbers")
    tail_html = f'<p class="db-verdict"><b>Where the numbers land:</b> {tail}</p>' if tail else ""
    aids = list(dict.fromkeys(aids))
    cite_html = ""
    if aids:
        links = " &middot; ".join(
            f'<a href="#ref-{aid}">{aid}</a>' for aid in aids if aid in papers
        )
        if links:
            cite_html = f'<p class="db-cites">Primary papers: {links}</p>'
    return f'<div class="debate-box"><h3>{title}</h3>{q_html}{"".join(rows)}{tail_html}{cite_html}</div>'


def render_part(idx, part, alt):
    key = part["key"]
    band_cls = "band alt" if alt else "band"
    body_html = "\n".join(part["prose"])
    aside_block = ""
    if part.get("aside"):
        a_title, a_paras = part["aside"]
        aside_block = (
            f'\n    <details class="aside"><summary>{e(a_title)}</summary>'
            + "".join(f"<p>{p}</p>" for p in a_paras)
            + "</details>"
        )
    sidebar_block = ""
    if part.get("sidebar"):
        sb_k, rows = part["sidebar"]
        dl_rows = "".join(
            f'<div class="sb-row"><dt>{e(dt)}</dt><dd>{dd}</dd></div>'
            for dt, dd in rows
        )
        sidebar_block = f'\n    <aside class="sidebar"><p class="sb-k">{e(sb_k)}</p><dl>{dl_rows}</dl></aside>'

    part_debate_block = render_part_debate(part.get("debate"))

    leg_html = "".join(
        f'<span><i style="background:{map_light_color(col)}"></i>{e(lbl)}</span>'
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

    toggles_block = ""
    if part.get("toggles"):
        t_btns = "".join(
            f'<button type="button" data-toggle="{e(tkey)}" data-default="{"true" if tdef else "false"}" aria-pressed="{"true" if tdef else "false"}">{e(tlbl)}</button>'
            for tkey, tlbl, tdef in part["toggles"]
        )
        toggles_block = f'\n    <div class="pre">{t_btns}</div>'

    fig_cls = "fig " + part.get("fig_size", "t")
    aid = part["primary_aid"]
    return f'''<section class="{band_cls}" id="sec-{key}"><div class="guide-wrap two">
  <div class="prose-col">
    <p class="part-kicker">Part {idx} &middot; {e(part["kicker"])}</p>
    <h2>{e(part["title"])}</h2>
    <div class="experiment-links"><a class="experiment-link" href="#{key}">{e(part["jump_label"])}</a></div>
    {body_html}
    <div class="eq">{part["formula"]}</div>{aside_block}{sidebar_block}{part_debate_block}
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
    title = g["title"]
    h1_html = g.get(
        "h1_html",
        'How to Pretrain Your <span>Dragon (LLM)</span>'
        if "Dragon" in g["title"]
        else f'<span>{e(g["title"])}</span>',
    )
    refs = list(dict.fromkeys([p["primary_aid"] for p in g["parts"]] + g["sources"]))
    missing = [aid for aid in refs if aid not in papers]
    assert not missing, f"Missing arXiv IDs in {slug}: {missing}"

    total_ch = len(chapters)
    following = chapters[i % total_ch]
    original = "index" if i == 1 else slug
    has_debates = bool(g.get("debates"))

    toc_links = (
        f'<a href="#hero-{slug}" class="on">{e(g["hero"]["toc"])}</a>'
        + "".join(
            f'<a href="#sec-{p["key"]}">{j}. {e(p["toc"])}</a>'
            for j, p in enumerate(g["parts"], 1)
        )
        + '<a href="#bottom-line">Bottom line</a>'
        + ('<a href="#debates">Debates</a>' if has_debates else "")
        + '<a href="#estimates">Practice</a>'
        + '<a href="#timeline">Timeline</a>'
        + '<a href="#open">Open questions</a>'
        + '<a href="#sources">Sources</a>'
        + '<a href="#revisions">Revisions</a>'
    )

    parts_html = "".join(
        render_part(j, p, alt=(j % 2 == 0)) for j, p in enumerate(g["parts"], 1)
    )
    debates_section = ""
    if has_debates:
        dcards = "".join(render_guide_debate_card(d) for d in g["debates"])
        debates_section = f'''<section class="band alt" id="debates"><div class="guide-wrap">
  <div class="sec-head"><span class="kicker">Join the debate</span><h2>Where researchers disagree</h2>
  <p>Open science moves forward by arguing with primary numbers, not slogans. <a href="../../manifesto/#debate">Read the broader open-research debate →</a></p></div>
  <div class="open-grid">{dcards}</div>
</div></section>'''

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
    quick_id = "dragon" if slug == "how-to-pretrain-your-dragon" else g["quick"]
    if slug == "how-to-pretrain-your-dragon":
        companion_link = (
            f'<p style="margin-top:14px"><a href="../../#calculators/dragon">Open the 8 GB VRAM Calculator →</a>'
            f' &middot; <a href="{repo}/blob/main/scripts/dragon_train.py">Runnable PyTorch trainer (<code>scripts/dragon_train.py</code>) ↗</a></p>'
        )
    elif slug == "post-training-and-personal-llms":
        companion_link = (
            f'<p style="margin-top:14px"><a href="../../#calculators/rollouts">Rollouts Calculator →</a>'
            f' &middot; <a href="../../#calculators/personal">Personalization Calculator →</a>'
            f' &middot; <a href="{repo}/blob/main/website/{slug}-by-the-numbers.md">Repository source notes ↗</a></p>'
        )
    else:
        companion_link = (
            f'<p style="margin-top:14px"><a href="../../#calculators/{quick_id}">Open the {e(g["title"])} Calculator →</a>'
            f' &middot; <a href="{repo}/blob/main/website/{slug}-by-the-numbers.md">Repository source notes ↗</a></p>'
        )
    earlier_link = (
        ""
        if slug == "how-to-pretrain-your-dragon"
        else f' &middot; <a href="{repo}/commits/main/website/{original}.html">Earlier edition</a>'
    )

    content = f'''<article>
<section class="band lead-band" id="top"><div class="guide-wrap">
  <p class="series-kicker"><a href="../">← Guides</a> &middot; 0{i} of 0{total_ch} &middot; {e(g["topic"])}</p>
  <div class="htop">
    <div>
      <h1>{h1_html}</h1>
      <p class="deck">{e(g["hook"])}</p>
      <p class="deck-sub">{e(g["lead"])}</p>
      <p class="deck-sub"><a href="#opening-{slug}">Try the opening intuition check</a> or <a href="#hero-{slug}">jump straight into the {e(g["hero"]["toc"].lower())} lab</a>.</p>
      <p class="signature"><a href="#sources">{len(refs)} primary papers</a> &middot; <a href="#debates">Research debates</a> &middot; <a href="#verified">Methods &amp; checks</a> &middot; <a href="#revisions">Revision log</a> &middot; <a href="../../manifesto/">Manifesto</a></p>
    </div>
    {render_opening(slug, g["opening"])}
  </div>
</div></section>
<noscript><div class="guide-wrap" style="padding:14px 0;color:var(--amber-t)">Enable JavaScript to run the interactive labs. All prose, equations, tables, and citations work without it.</div></noscript>
{render_hero(slug, g["hero"])}
<nav class="toc" aria-label="Guide sections"><div class="guide-wrap">{toc_links}</div></nav>
{parts_html}
<section class="band" id="bottom-line"><div class="guide-wrap">
  <div class="sec-head"><span class="kicker">Synthesis</span><h2>The bottom line</h2></div>
  <div class="bottom-box"><p>{g["takeaway"]}</p></div>
  <p class="margin-note">{e(asides[slug])} <a href="../../manifesto/#policy">Read the open-research context ↗</a></p>
  <div class="actions" style="margin-top:18px">
    <a class="btn" href="../../#calculators/{quick_id}">Open the standalone calculator →</a>
    <a class="btn" href="../">All {total_ch} guides →</a>
  </div>
</div></section>
{debates_section}
<section class="band" id="estimates"><div class="guide-wrap">
  <div class="sec-head"><span class="kicker">Check your intuition</span><h2>Quick estimates</h2>
  <p>Test the orders of magnitude before checking the worked answer.</p></div>
  <div class="grid3">{"".join(render_question(q) for q in g["quiz"])}</div>
</div></section>
<section class="band alt" id="timeline"><div class="guide-wrap">
  <div class="sec-head"><span class="kicker">How the field moved</span><h2>What changed</h2></div>
  <ol class="tl">{tl_html}</ol>
</div></section>
<section class="band" id="open"><div class="guide-wrap">
  <div class="sec-head"><span class="kicker">Unsolved frontiers</span><h2>Open questions</h2></div>
  <div class="open-grid">{open_html}</div>
</div></section>
<section class="band alt" id="sources"><div class="guide-wrap">
  <div class="sec-head"><span class="kicker">Primary literature</span><h2>Original authors and research</h2>
  <p>{commons_note}</p></div>
  <ol class="references">{"".join(citation(aid) for aid in refs)}</ol>
  {companion_link}
</div></section>
<section class="band"><div class="guide-wrap">
  <div class="meta-grid">
    <div class="meta-box" id="verified">
      <h2>How this guide was made</h2>
      <p>{disclosure}</p>
      <p><b>Last verified {verified_time}.</b> {e(g["check"])}</p>
      <p><a href="../#verification">Editorial standards and checks</a> &middot; <a href="{repo}/issues/new">Report an error ↗</a></p>
    </div>
    <div class="meta-box" id="revisions">
      <h2>Revision log</h2>
      <ul class="rev-list">{rev_html}</ul>
      <p><a href="../#corrections">Series corrections</a> &middot; <a href="{site}/commits/main/guides/{slug}/index.html">Page history</a> &middot; <a href="{site}/commits/main/guides/lab.js">Lab history</a>{earlier_link}</p>
    </div>
  </div>
  <div class="next-bar">
    <a href="../">← All {total_ch} Guides</a>
    <a class="next" href="../{following["slug"]}/">{"Next guide" if i < total_ch else "Back to the start"}: {e(following["title"])} →</a>
  </div>
</div></section>
</article>'''
    folder = dest / slug
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "index.html").write_text(
        shell(title, g["summary"], content, slug), encoding="utf-8"
    )
    write_redirect(
        legacy_dest / slug / "index.html",
        f"../../guides/{slug}/",
        f"https://openpretrain.ai/guides/{slug}/",
        title,
    )


def build_all():
    cards = ""
    starters = []
    rev_items = []
    accents = [
        "var(--c1)",
        "var(--c3)",
        "var(--c2)",
        "var(--c4)",
        "var(--c5)",
        "var(--c6)",
    ]
    total_labs = sum(len(g["parts"]) for g in chapters)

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
            f'<li>{fmt_date(latest_date)}<div><a href="{slug}/#revisions"><b>{e(g["title"])}</b></a> &middot; {e(latest_note)}</div></li>'
        )

    body = f'''<section class="band lead-band"><div class="guide-wrap">
  <span class="series-kicker">{len(chapters)} interactive field guides &middot; {total_labs} SVG labs &middot; {len(chapters)} interactive blueprints</span>
  <h1>Interactive <span>Guides</span></h1>
  <p class="deck">Why does a rotated loss valley trip up AdamW, how does online softmax fit attention in SRAM, and how do you pretrain a real LLM inside 8.0 GB of VRAM?</p>
  <p class="deck-sub">Each guide pairs geometric intuition and analytical derivations with interactive browser visualizations, primary arXiv citations, research debates, and concrete scale arithmetic.</p>
  <div class="starter-row"><span class="starter-lbl">Jump to a lab:</span> {"".join(starters)}</div>
  <p class="margin-note">For anyone who prefers <a href="../manifesto/#policy">an earlier model</a>, the equations also run on a napkin.</p>
  <p class="signature">Developed with AI &middot; <a href="#verification">How we check the guides</a> &middot; <a href="#corrections">Public revisions</a> &middot; <a href="../#about">Why open research matters</a> &middot; <a href="../manifesto/#debate">Join the debate</a></p>
</div></section>
<section class="band alt"><div class="guide-wrap">
  <div class="chapters-grid">{cards}</div>
  <div class="chapter gratitude" style="margin-top:20px">
    <span class="kicker">Open Research Commons · {len(papers)} Verified Papers</span>
    <h2>Built on public science.</h2>
    <p>Every scaling law, kernel, optimizer, compute multiplier, and 8 GB recipe here traces back to researchers who published enough detail for strangers to verify and extend it. Keeping those foundations inspectable is the point of this library.</p>
    <div style="display:flex;flex-wrap:wrap;gap:16px;margin-top:6px">
      <a class="go" href="../#papers">Browse all {len(papers)} papers →</a>
      <a class="go" href="../manifesto/#debate">Join the open-research debate →</a>
      <a class="go" href="../#about">Read about reciprocal norms (MITNC / NROPL) →</a>
    </div>
  </div>
</div></section>
<section class="band" id="verification"><div class="guide-wrap">
  <div class="sec-head"><span class="kicker">Methods &amp; Transparency</span><h2>Editorial standards and verification</h2></div>
  <p style="max-width:74ch">{disclosure} Every guide separates published measurements from back-of-the-envelope assumptions, links directly to primary arXiv papers, and lets you test the arithmetic live in the browser.</p>
  <p style="color:var(--muted);max-width:74ch;margin-top:10px;font-size:14.5px">Antigravity is a Google product, Codex is an OpenAI product, and Kimi comes from Moonshot AI. The library includes work by those organizations. Their inclusion does not imply endorsement or independent review.</p>
  <ol class="std-grid">
    <li><b>1. Recalculate examples</b>We compare default and preset browser outputs against independent Python checks in <code>scripts/check_series.py</code> and state every model limit inline.</li>
    <li><b>2. Credit primary research</b>Every Part links directly to its source arXiv papers with full author rosters. Illustrative rates, prices, and budgets are labeled separately from published measurements.</li>
    <li><b>3. Exercise controls across widths</b>We verify sliders, toggles, presets, SVG charts, quizzes, and zero horizontal overflow in Chrome at 1280, 820, 390, and 320 px widths.</li>
    <li><b>4. Publish dated revisions</b>We preserve prior revision history on every guide and record substantive changes here and in the <a href="{repo}/blob/main/CHANGELOG.md">research</a> and <a href="{site}/blob/main/CHANGELOG.md">website</a> changelogs.</li>
  </ol>
  <p style="color:var(--muted);font-size:14px;max-width:74ch"><b style="color:var(--ink)">Privacy and scope:</b> Every simulation and quiz runs locally in your browser. Inputs never leave the page. Calculations help you reason about orders of magnitude; real throughput and loss depend on your hardware, kernels, and data.</p>
</div></section>
<section class="band alt" id="corrections"><div class="guide-wrap">
  <div class="sec-head"><span class="kicker">Change History</span><h2>Public revision log</h2></div>
  <ul class="corr-list">
    {"".join(rev_items)}
    <li><time datetime="2026-12-22">December 22, 2026</time><div><b>Initial interactive launch</b> &middot; Published the original By the Numbers guides with explicit assumptions, author credits, and reproducible checks replacing the earlier static calculator pages.</div></li>
  </ul>
  <p style="margin-top:18px;font-size:14.5px"><a href="{site}/commits/main/">Website history ↗</a> &middot; <a href="{repo}/commits/main/">Research history ↗</a> &middot; <a href="{repo}/issues/new">Report a correction ↗</a></p>
</div></section>'''

    dest.mkdir(parents=True, exist_ok=True)
    (dest / "index.html").write_text(
        shell(
            "Guides",
            "Six interactive field guides to the intuition, mathematics, and systems reality of pretraining, optimizers, tokenizers, attention kernels, post-training, and pretraining Dragon in 8 GB VRAM.",
            body,
        ),
        encoding="utf-8",
    )
    write_redirect(
        legacy_dest / "index.html",
        "../guides/",
        "https://openpretrain.ai/guides/",
        "Guides",
    )
    build_sitemaps()


def build_sitemaps():
    """Generate sitemap.xml, robots.txt, and the human-readable /sitemap/ page."""
    latest_date = max(g["verified_date"] for g in chapters)
    xml_entries = [
        ("https://openpretrain.ai/", latest_date, "1.0"),
        ("https://openpretrain.ai/guides/", latest_date, "0.9"),
        *[
            (f'https://openpretrain.ai/guides/{g["slug"]}/', g["verified_date"], "0.9")
            for g in chapters
        ],
        ("https://openpretrain.ai/manifesto/", latest_date, "0.8"),
        ("https://openpretrain.ai/sitemap/", latest_date, "0.5"),
    ]
    xml_lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for loc, lastmod, prio in xml_entries:
        xml_lines.append(
            f"  <url><loc>{loc}</loc><lastmod>{lastmod}</lastmod><priority>{prio}</priority></url>"
        )
    xml_lines.append("</urlset>\n")
    (root / "sitemap.xml").write_text("\n".join(xml_lines), encoding="utf-8")

    robots = (
        "User-agent: *\n"
        "Allow: /\n\n"
        "Sitemap: https://openpretrain.ai/sitemap.xml\n"
    )
    (root / "robots.txt").write_text(robots, encoding="utf-8")

    total_labs = sum(len(g["parts"]) for g in chapters)
    guide_cards = []
    for i, g in enumerate(chapters, 1):
        slug = g["slug"]
        part_items = []
        for j, p in enumerate(g["parts"], 1):
            part_items.append(
                f'<li><a href="../guides/{slug}/#sec-{p["key"]}">{j}. {e(p["title"])}</a>'
                f'<a class="sm-lab" href="../guides/{slug}/#{p["key"]}">Lab →</a></li>'
            )
        guide_cards.append(
            f'''<div class="sitemap-card">
  <span class="kicker">0{i} / {e(g["topic"])}</span>
  <h3><a href="../guides/{slug}/">{e(g["title"])}</a></h3>
  <p class="sm-desc">{e(g["summary"])}</p>
  <ul class="sitemap-list">
    <li><a href="../guides/{slug}/#hero-{slug}">Interactive blueprint: {e(g["hero"]["toc"])}</a><a class="sm-lab" href="../guides/{slug}/#opening-{slug}">Warm-up →</a></li>
    {"".join(part_items)}
  </ul>
  <div class="sitemap-pills">
    <a href="../guides/{slug}/#bottom-line">Bottom line</a>
    <a href="../guides/{slug}/#debates">Debates</a>
    <a href="../guides/{slug}/#estimates">Practice quiz</a>
    <a href="../guides/{slug}/#timeline">Timeline</a>
    <a href="../guides/{slug}/#open">Open questions</a>
    <a href="../guides/{slug}/#sources">Sources</a>
  </div>
</div>'''
        )

    calculators = [
        ("compute", "Training Compute & Scaling", "Parameters, tokens, FLOPs, hardware utilization, runtime, and cost."),
        ("optimizer", "Optimizer Memory Ledger", "Static BF16 + FP32 parameter, gradient, and moment memory across AdamW, SOAP, and Muon."),
        ("tokenizer", "Vocabulary & Shard Budget", "Embedding share, uint16 vs. uint32 disk cliff, and multilingual fertility."),
        ("attention", "Context Window & KV Cache", "MHA, GQA, and MLA key-value cache memory across sequence lengths and batch sizes."),
        ("rollouts", "RL Rollout Token Budget", "Prompts, group size, completion length, and RLVR generation volume."),
        ("personal", "Personalization Strategy", "Prompting, RAG, LoRA adapters, and continual pretraining trade-offs."),
        ("dragon", "Dragon 8 GB VRAM Budget", "Exact static, activation, logit, and CUDA memory slices for an 8 GB consumer GPU."),
    ]
    calc_items = "".join(
        f'<li><a href="../#calculators/{cid}"><b>{e(ctitle)}</b> — {e(cdesc)}</a>'
        f'<a class="sm-lab" href="../#calculators/{cid}">Open →</a></li>'
        for cid, ctitle, cdesc in calculators
    )

    sm_title = "Site Map · Open Pretraining"
    sm_desc = (
        f"Complete directory of Open Pretraining: {len(papers)} curated arXiv papers, "
        f"{len(chapters)} interactive field guides, {total_labs} SVG labs, 7 standalone calculators, "
        f"manifesto, CC0 corpus downloads, and XML sitemap."
    )
    sm_html = f'''<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#F5F6F0">
<title>{e(sm_title)}</title>
<meta name="description" content="{e(sm_desc)}">
<link rel="canonical" href="https://openpretrain.ai/sitemap/">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Open Pretraining">
<meta property="og:title" content="{e(sm_title)}">
<meta property="og:description" content="{e(sm_desc)}">
<meta property="og:url" content="https://openpretrain.ai/sitemap/">
<meta property="og:image" content="https://openpretrain.ai/assets/og-series.png">
<link rel="icon" href="../assets/mark.svg">
<link rel="stylesheet" href="../style.css"><link rel="stylesheet" href="../guides/guide.css">
</head>
<body><a href="#main" class="skip">Skip to content</a>
<header><div class="wrap top"><a class="brand" href="../"><img src="../assets/mark.svg" alt="" width="34" height="34">Open Pretraining</a>
<div class="trail"><a href="../guides/">Guides</a><a href="../#calculators">Calculators</a><a href="../#papers">Papers</a><a href="../manifesto/#debate">Debate</a><a href="./" aria-current="page">Site map</a></div></div></header>
<main id="main">
<section class="band lead-band"><div class="guide-wrap">
  <span class="series-kicker">Directory &middot; {len(papers)} papers &middot; {len(chapters)} guides &middot; {total_labs} SVG labs &middot; {len(calculators)} calculators</span>
  <h1>Site <span>Map</span></h1>
  <p class="deck">Every page, interactive guide, mathematical lab, standalone calculator, and corpus download on Open Pretraining in one place.</p>
  <p class="signature"><a href="#core">Core pages</a> &middot; <a href="#guides-map">All {len(chapters)} guides</a> &middot; <a href="#calculators-map">{len(calculators)} calculators</a> &middot; <a href="#downloads">Corpus &amp; repos</a> &middot; <a href="../sitemap.xml">XML sitemap</a></p>
</div></section>
<section class="band alt" id="core"><div class="guide-wrap">
  <div class="sec-head"><span class="kicker">Navigation</span><h2>Core pages &amp; reference</h2></div>
  <div class="sitemap-grid">
    <div class="sitemap-card">
      <span class="kicker">Main site</span>
      <h3><a href="../">Home &amp; {len(papers)}-Paper Catalog</a></h3>
      <ul class="sitemap-list">
        <li><a href="../#papers">Searchable {len(papers)}-paper arXiv catalog</a><a class="sm-lab" href="../#papers">Browse →</a></li>
        <li><a href="../guides/">Interactive Guides overview</a><a class="sm-lab" href="../guides/">Explore →</a></li>
        <li><a href="../#calculators">Standalone quick calculators</a><a class="sm-lab" href="../#calculators">Open →</a></li>
        <li><a href="../#about">About, editorial scope &amp; reciprocal norms (NROPL)</a><a class="sm-lab" href="../#about">Read →</a></li>
        <li><a href="../#contribute">Contribute papers, corrections, or ablations</a><a class="sm-lab" href="../#contribute">Join →</a></li>
      </ul>
    </div>
    <div class="sitemap-card">
      <span class="kicker">Policy, methods &amp; transparency</span>
      <h3><a href="../manifesto/">Manifesto &amp; Public Record</a></h3>
      <ul class="sitemap-list">
        <li><a href="../manifesto/">Manifesto for open pretraining research</a><a class="sm-lab" href="../manifesto/">Read →</a></li>
        <li><a href="../manifesto/#policy">Policy timeline &amp; compute multipliers</a><a class="sm-lab" href="../manifesto/#policy">Section →</a></li>
        <li><a href="../manifesto/#debate">Open-research debate &amp; primary reading room</a><a class="sm-lab" href="../manifesto/#debate">Debate →</a></li>
        <li><a href="../guides/#verification">Editorial standards, AI disclosure &amp; checks</a><a class="sm-lab" href="../guides/#verification">Methods →</a></li>
        <li><a href="../guides/#corrections">Public revision log across all guides</a><a class="sm-lab" href="../guides/#corrections">Revisions →</a></li>
      </ul>
    </div>
  </div>
</div></section>
<section class="band" id="guides-map"><div class="guide-wrap">
  <div class="sec-head"><span class="kicker">Interactive curriculum</span><h2>{len(chapters)} Interactive Guides &middot; {total_labs} SVG Labs</h2>
  <p>Each guide pairs conceptual geometry and approachable step-by-step math with interactive browser labs, debates, practice checks, and primary arXiv references.</p></div>
  <div class="sitemap-grid">{"".join(guide_cards)}</div>
</div></section>
<section class="band alt" id="calculators-map"><div class="guide-wrap">
  <div class="sec-head"><span class="kicker">Back-of-the-envelope tools</span><h2>{len(calculators)} Standalone Calculators</h2></div>
  <div class="sitemap-card">
    <ul class="sitemap-list" style="margin-top:0">{calc_items}</ul>
  </div>
</div></section>
<section class="band" id="downloads"><div class="guide-wrap">
  <div class="sec-head"><span class="kicker">Data, code &amp; crawlers</span><h2>Downloads, repositories &amp; feeds</h2></div>
  <div class="sitemap-grid">
    <div class="sitemap-card">
      <span class="kicker">CC0 metadata &amp; machine feeds</span>
      <h3>Open data &amp; sitemaps</h3>
      <ul class="sitemap-list">
        <li><a href="../abstracts.txt" download>CC0 Abstract Corpus (plain text)</a><a class="sm-lab" href="../abstracts.txt" download>TXT →</a></li>
        <li><a href="../abstracts.jsonl" download>CC0 Abstract Corpus (JSON Lines)</a><a class="sm-lab" href="../abstracts.jsonl" download>JSONL →</a></li>
        <li><a href="../papers.json">Structured catalog metadata (JSON)</a><a class="sm-lab" href="../papers.json">JSON →</a></li>
        <li><a href="../sitemap.xml">XML Sitemap for search engines</a><a class="sm-lab" href="../sitemap.xml">XML →</a></li>
        <li><a href="../robots.txt">Robots crawler policy</a><a class="sm-lab" href="../robots.txt">TXT →</a></li>
      </ul>
    </div>
    <div class="sitemap-card">
      <span class="kicker">Source code &amp; legacy links</span>
      <h3>GitHub repositories</h3>
      <ul class="sitemap-list">
        <li><a href="{repo}">Research catalog &amp; PyTorch trainer (open-pretrain) ↗</a><a class="sm-lab" href="{repo}">GitHub →</a></li>
        <li><a href="{repo}/blob/main/scripts/dragon_train.py">Standalone Dragon 8 GB trainer (scripts/dragon_train.py) ↗</a><a class="sm-lab" href="{repo}/blob/main/scripts/dragon_train.py">Code →</a></li>
        <li><a href="{site}">Website &amp; interactive lab source (open-pretraining.github.io) ↗</a><a class="sm-lab" href="{site}">GitHub →</a></li>
        <li><a href="{repo}/issues/new">Report an error or suggest a paper ↗</a><a class="sm-lab" href="{repo}/issues/new">Issue →</a></li>
      </ul>
      <p class="sm-desc" style="margin-top:6px">Legacy <code>/by-the-numbers/</code> URLs remain live as redirects to <code>/guides/</code> so existing links and bookmarks keep working.</p>
    </div>
  </div>
</div></section>
</main>
<footer><div class="wrap bottom"><a href="../" class="brand"><img src="../assets/mark.svg" alt="" width="30" height="30">Open Pretraining</a>
<a href="../#papers">Papers ({len(papers)})</a><a href="../guides/">Guides</a><a href="../#calculators">Calculators</a><a href="../#about">About</a><a href="../manifesto/">Manifesto</a><a href="./">Site map</a><a href="../guides/#corrections">Revisions</a><a href="../#contribute">Contribute</a><a href="{repo}/issues/new">Report a correction ↗</a><a href="https://tryardent.com">By Ardent ↗</a></div></footer>
</body></html>
'''
    sm_dir = root / "sitemap"
    sm_dir.mkdir(parents=True, exist_ok=True)
    (sm_dir / "index.html").write_text(sm_html, encoding="utf-8")


if __name__ == "__main__":
    build_all()
