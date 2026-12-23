import json
import re
import sys
from pathlib import Path


def load_facts():
    return json.loads(Path("index/graph.json").read_text(encoding="utf-8"))


def lookup_graph(name):
    whole_word = re.compile(rf"(?<!\w){re.escape(name)}(?!\w)", re.IGNORECASE)
    return [f for f in load_facts()
            if whole_word.search(f["from"]) or whole_word.search(f["to"])]


def shared_names():
    papers = {}
    for f in load_facts():
        for name in (f["from"], f["to"]):
            papers.setdefault(name, set()).add(f["paper"])
    return {name: sorted(p) for name, p in papers.items() if len(p) > 1}


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for f in lookup_graph(sys.argv[1]):
            print(f"{f['from']} -> {f['relation']} -> {f['to']}   [{f['paper']}, page {f['page']}]")
    else:
        for name, papers in shared_names().items():
            print(f"{name}: {', '.join(papers)}")