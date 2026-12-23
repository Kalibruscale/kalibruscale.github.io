# Open Pretraining

[Website](https://openpretrain.ai) · [Research repository](https://github.com/open-pretraining/open-pretrain) · [Contribute](CONTRIBUTING.md)

A searchable 214-paper literature library, six interactive field guides, and calculators for language model training. GitHub Pages serves the static site from the root of `main`.

Read [By the Numbers](https://openpretrain.ai/by-the-numbers/) (including [*How to Pretrain Your Dragon (LLM)*](https://openpretrain.ai/by-the-numbers/how-to-pretrain-your-dragon/)), [the manifesto](https://openpretrain.ai/manifesto/), the [verification notes](https://openpretrain.ai/by-the-numbers/#verification), and [public revisions](CHANGELOG.md).

## Run locally

```bash
python3 -m http.server 8000
```

Open http://localhost:8000. The library loads its index from `papers.json`. No external scripts, tracking, or build step are required.

## Research sources and credits

Every formula, benchmark, and paper in this library traces back to researchers who published their methods, derivations, and empirical results in public—with many also releasing code, weights, datasets, and ablations. Research credit belongs to the original authors. Maintained by [Ardent](https://tryardent.com). We used Antigravity, Codex, and Kimi with OpenCode to help build and verify these guides.

[arXiv descriptive metadata](https://info.arxiv.org/help/api/tou.html), including abstracts, is available under CC0. The [plain text](abstracts.txt) and [JSON Lines](abstracts.jsonl) downloads contain bibliographic information and abstracts. We link to the original papers on arXiv. Each paper retains its own license.

Run `python3 scripts/sync.py` with the [research repository](https://github.com/open-pretraining/open-pretrain) checked out alongside this repo as `../open-pretrain`. This refreshes the search index, corpus exports, mark and the static guide pages. Paper selections live in [catalog/papers.csv](https://github.com/open-pretraining/open-pretrain/blob/main/catalog/papers.csv).

## Contribute

We welcome pull requests for guides, calculators, papers, and the text corpus. Read [CONTRIBUTING.md](CONTRIBUTING.md) and [AGENTS.md](AGENTS.md) for where to send each contribution and how to credit it.

Original site materials use [NROPL v1.0](LICENSE). Manrope is distributed under the [SIL Open Font License](assets/manrope-license.txt).

Test search, calculators, corpus downloads, and responsive layouts with local Chrome and `uv run --no-project --with playwright python scripts/check_site.py` while the server runs.

Run `uv run --no-project --with playwright python scripts/check_series.py` to test all 30 SVG labs, 6 blueprint simulators, 6 opening micro-labs, quizzes, and page layouts. Both scripts accept a preview base URL as their first argument.
