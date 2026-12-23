"""Build the static guide pages from editorial copy and the site's arXiv index."""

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
author = 'Assembled by <a href="https://ashita.ai">Evan Volgas (ashita.ai)</a>'
thanks = "To the researchers who share their work in public, thank you. Every paper here represents people who designed experiments, built datasets, wrote code, and made their findings available for others to question and build on. The research and its credit belong to them."
disclosure = "We used Antigravity, Codex, and Kimi with OpenCode to help build and verify these guides. AI-assisted checks can miss errors."
date = "December 22, 2026"
time = f'<time datetime="2026-12-22">{date}</time>'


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
    return f"""<li id="ref-{aid}"><b>{byline(aid)}</b> · {p["published"][:4]}<br>
    <a href="https://arxiv.org/abs/{aid}">{e(p["title"])} ↗</a> <small>arXiv {aid}</small>{rest}</li>"""


def experiment(i, scene):
    key, title, story, action, fields, formula, limits, aid = scene
    controls = ""
    for j, (label, lo, hi, step, start, unit, trial) in enumerate(fields):
        control = f"{key}-{j}"
        controls += f'''<div><label for="{control}">{e(label)}</label><output for="{control}"></output>
          <input id="{control}" type="range" min="{lo}" max="{hi}" step="{step}" value="{start}" data-unit="{unit}" data-try="{trial}"></div>'''
    return f'''<section class="lab" id="{key}"><div class="wrap">
      <div class="story"><a class="kicker" href="#{key}">Experiment 0{i}</a>
      <h2>{e(title)}</h2><p>{e(story)}</p>
      <div class="fields">{controls}</div><div class="actions"><button class="btn primary try">{e(action)}</button><button class="reset">Reset</button></div></div>
      <div class="display"><strong class="readout" aria-live="polite"></strong><div class="figure"></div><p class="insight"></p></div>
      <div class="model"><div>{e(formula)}</div><p><b>Assumptions.</b> {e(limits)} <a href="#ref-{aid}">{byline(aid)} ↓</a></p></div></div></section>'''


def question(q):
    prompt, answers, correct, why = q
    choices = "".join(
        f'<button class="btn" aria-pressed="false">{e(option)}</button>'
        for option in answers
    )
    return f'''<div class="question" data-answer="{correct}" data-why="{e(why)}"><h3>{e(prompt)}</h3>
    <div class="actions">{choices}</div><p class="answer" role="status"></p></div>'''


def chapter(i, g):
    slug = g["slug"]
    title = g["title"] + " by the Numbers"
    refs = list(dict.fromkeys([s[-1] for s in g["scenes"]] + g.get("extra", [])))
    following = chapters[i % len(chapters)]
    original = "index" if i == 1 else slug
    links = "".join(
        f'<a href="#{s[0]}">0{j} &nbsp;{e(s[1])}</a>'
        for j, s in enumerate(g["scenes"], 1)
    )
    content = f'''<article><div class="wrap lead"><a class="kicker" href="../">← By the Numbers &nbsp; / &nbsp; 0{i} of 05</a>
    <h1>{e(g["title"])} <span>by the Numbers</span></h1>
    <p class="deck">{e(g["hook"])}</p>
    <p>{e(g["lead"])}</p>
    <div class="jump">{links}<a href="#estimates">Try the quiz ↓</a></div>
    <p class="signature">{author} · <a href="#sources">Original authors &amp; papers</a> · <a href="#verified">AI disclosure &amp; checks</a> · <a href="#revisions">Revision log</a></p>
    </div>
    <noscript>Enable JavaScript to change the experiments. The text, equations and citations work without it.</noscript>
    {"".join(experiment(j, s) for j, s in enumerate(g["scenes"], 1))}
    <div class="reading"><section id="estimates"><p class="kicker">Check your intuition</p><h2>Three quick estimates</h2>
    {"".join(question(q) for q in g["quiz"])}</section>
    <section><h2>What the numbers leave open</h2><p>{e(g["takeaway"])}</p>
    <p class="margin-note">{e(asides[slug])} <a href="../../manifesto/#policy">A little context ↗</a></p>
    <div class="actions"><a class="btn" href="../../#calculators/{g["quick"]}">Open the calculator →</a>
    <a class="btn" href="../../#guides/{g["quick"]}">Quick reference →</a></div></section>
    <section id="sources"><h2>Original authors and research</h2><p>{thanks}</p>
    <ol class="references">{"".join(citation(aid) for aid in refs)}</ol>
    <p><a href="{repo}/blob/main/website/{slug}-by-the-numbers.md">Companion notes and extended bibliography ↗</a></p></section>
    <section id="verified"><h2>How this guide was made</h2><p>{author}. {disclosure}</p>
    <p><b>Last verified {time}.</b> {e(g["check"])}</p>
    <p><a href="../#verification">Editorial standards and checks</a> · <a href="{repo}/issues/new">Report an error ↗</a></p></section>
    <section id="revisions"><h2>Revision log</h2><p><b>{time}</b> · {e(g["revision"])}</p>
    <p><a href="../#corrections">Series corrections</a> · <a href="{site}/commits/main/by-the-numbers/{slug}/index.html">Page history</a> · <a href="{site}/commits/main/by-the-numbers/lab.js">Experiment history</a> · <a href="{repo}/commits/main/website/{original}.html">Earlier edition</a></p></section>
    <a class="next" href="../{following["slug"]}/">{"Next" if i < 5 else "Back to the start"} · {e(following["title"])} →</a>
    </div></article>'''
    folder = dest / slug
    folder.mkdir(exist_ok=True)
    (folder / "index.html").write_text(
        shell(title, g["summary"], content, slug), encoding="utf-8"
    )


cards = ""
log = ""
for i, g in enumerate(chapters, 1):
    chapter(i, g)
    slug = g["slug"]
    cards += f'''<a class="chapter" href="{slug}/"><div class="kicker">0{i} / {e(g["topic"])}</div>
    <h2>{e(g["title"])}</h2><p>{e(g["hook"])}</p><span>{e(g["scenes"][0][3])} →</span></a>'''
    log += (
        f'<li><a href="{slug}/#revisions">{e(g["title"])}</a> · {e(g["revision"])}</li>'
    )
body = f'''<div class="wrap lead"><div class="kicker">Five interactive field guides</div>
<h1>By the <span>Numbers</span></h1>
<p class="deck">How much can a model read before morning? What makes a file double in size? Make a prediction, then move one slider.</p>
<p class="margin-note">For anyone who prefers <a href="../manifesto/#policy">an earlier model</a>, the equations also run on a napkin.</p>
<p class="signature">{author} · Developed with AI · <a href="#verification">How we check the guides</a> · <a href="#corrections">Public revisions</a></p></div>
<div class="wrap chapters">{cards}<div class="chapter gratitude"><div class="kicker">Acknowledgments</div><h2>Thank you, researchers.</h2><p>{thanks}</p>
<a href="../#papers">Explore the papers →</a></div></div>
<div class="reading"><section id="verification"><h2>Editorial standards and verification</h2>
<p>{author}. {disclosure} The series follows the <a href="https://ashita.ai/by-the-numbers/#verification">By the Numbers editorial approach at Ashita</a>. The researchers cited in each guide created the underlying work. We designed the simplified teaching examples here.</p>
<p>Antigravity is a Google product, Codex is an OpenAI product, and Kimi comes from Moonshot AI. The library includes work by those organizations. Their inclusion does not imply endorsement or independent review.</p>
<ol class="standards">
<li><b>Recalculate examples.</b> We compare selected browser outputs with separately calculated values. Each guide names the specific checks and the limits of the model.</li>
<li><b>Credit the research.</b> Each experiment points to the original authors and paper. The rates, prompts, and budgets in a teaching example are illustrative unless attributed to a study.</li>
<li><b>Exercise the controls.</b> We test sliders, reset buttons, quizzes, navigation, and page widths in Chrome. Those checks cannot reproduce a training study.</li>
<li><b>Publish corrections.</b> We record substantive changes here and in the <a href="{repo}/blob/main/CHANGELOG.md">research changelog</a> and <a href="{site}/blob/main/CHANGELOG.md">website changelog</a>. <a href="{repo}/issues/new">Tell us what we missed.</a></li></ol>
<h3>Privacy and scope</h3><p>Experiments and quizzes run locally in your browser. Their inputs stay in the page. The calculations help you plan measurements. Prices and throughput depend on your hardware and workload.</p></section>
<section id="corrections"><h2>Public revision log</h2><p><b>{time}</b> · Published the five interactive editions with explicit assumptions, author credits, and reproducible checks. Changes from the earlier reference pages are listed below.</p>
<ul class="standards">{log}</ul>
<p><a href="{site}/commits/main/">Website history ↗</a> · <a href="{repo}/commits/main/">Research history ↗</a></p>
</section></div>'''
(dest / "index.html").write_text(
    shell(
        "By the Numbers",
        "Explore five interactive guides to training language models.",
        body,
    ),
    encoding="utf-8",
)
