# Open Pretraining

[Website](https://openpretrain.ai) · [Research repository](https://github.com/open-pretraining/open-pretrain) · [Contribute](CONTRIBUTING.md)

A searchable literature library, five practical field guides, and interactive calculators for language model training. GitHub Pages serves the static site from the root of `main`.

## Run locally

```bash
python3 -m http.server 8000
```

Open http://localhost:8000. The library loads its index from `papers.json`. No external scripts, tracking, or build step are required.

## Research sources and credits

Guides and calculators cite their research directly. We used Antigravity, Codex, and Kimi with OpenCode to help write and build these guides.

[arXiv descriptive metadata](https://info.arxiv.org/help/api/tou.html), including abstracts, is available under CC0. The [plain text](abstracts.txt) and [JSON Lines](abstracts.jsonl) downloads contain bibliographic information and abstracts. We link to the original papers on arXiv. Each paper retains its own license.

Run `python3 scripts/sync.py` with the [research repository](https://github.com/open-pretraining/open-pretrain) checked out alongside this repo as `../open-pretrain`. This refreshes the search index, corpus exports and mark.

## Contribute

We welcome pull requests for guides, calculators, papers, and the text corpus. Read [CONTRIBUTING.md](CONTRIBUTING.md) and [AGENTS.md](AGENTS.md) for where to send each contribution and how to credit it.

Original site materials use [NROPL v1.0](LICENSE). Manrope is distributed under the [SIL Open Font License](assets/manrope-license.txt).

Test search, calculators, corpus downloads, and responsive layouts with local Chrome and `uv run --no-project --with playwright python scripts/check_site.py` while the server runs.
