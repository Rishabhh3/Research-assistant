import json
from pathlib import Path

import numpy as np

from tools.build_graph import paper_facts
from tools.chunk import chunk_paper
from tools.embed import load_model

CHUNKS = Path("index/chunks.json")
VECTORS = Path("index/vectors.npy")
GRAPH = Path("index/graph.json")


def load(path):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else []


def save(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def not_in(items, papers):
    done = {item["paper"] for item in items}
    return [path for path in papers if path.stem not in done]


def add_to_search(papers):
    new = []
    for path in papers:
        chunks = chunk_paper(path)
        print(f"{path.stem}: {len(chunks)} chunks")
        new.extend(chunks)
    if new:
        vectors = [np.load(VECTORS)] if VECTORS.exists() else []
        vectors.append(np.array(list(load_model().embed([c["text"] for c in new]))))
        np.save(VECTORS, np.vstack(vectors))
        save(CHUNKS, load(CHUNKS) + new)


def add_to_graph(papers):
    for path in papers:
        facts = load(GRAPH)
        names = {f[side] for f in facts for side in ("from", "to")}
        try:
            save(GRAPH, facts + paper_facts(path, names))  # saved after every paper
        except Exception as error:
            print(f"{path.stem}: FAILED, {error}")


if __name__ == "__main__":
    Path("index").mkdir(exist_ok=True)
    papers = sorted(Path("papers").glob("*.pdf"))
    for_search = not_in(load(CHUNKS), papers)
    for_graph = not_in(load(GRAPH), papers)

    print("New for search:", [p.stem for p in for_search])
    print("New for the graph:", [p.stem for p in for_graph])
    if input(f"This needs about {len(for_graph)} model calls. Continue? (y/n) ") == "y":
        add_to_search(for_search)
        add_to_graph(for_graph)