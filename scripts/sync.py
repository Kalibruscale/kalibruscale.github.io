"""Publish an allowlisted subset of the sibling research repo. No full texts."""

import json
import shutil
import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
library = root.parent / "open-pretrain"
records = json.loads((library / "manifest.json").read_text())
papers = []
for record in records:
    item = {
        k: record[k]
        for k in (
            "arxiv_id",
            "title",
            "authors",
            "abstract",
            "published",
            "short_label",
        )
    }
    item["topic"] = int(record["category"][:2]) - 1
    assert 0 <= item["topic"] < 9
    papers.append(item)
assert len({p["arxiv_id"] for p in papers}) == len(papers)
(root / "papers.json").write_text(
    json.dumps(papers, ensure_ascii=False, indent=1) + "\n"
)
for name in ("abstracts.txt", "abstracts.jsonl"):
    shutil.copyfile(library / "corpus" / name, root / name)
shutil.copyfile(library / "assets" / "open-pretrain.svg", root / "assets" / "mark.svg")

subprocess.run([sys.executable, str(root / "scripts/build_series.py")], check=True)
