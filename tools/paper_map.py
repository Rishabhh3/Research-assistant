import json
import math
import re
from itertools import combinations
from pathlib import Path

import numpy as np
from tools.build_graph import squash

DULL = {"capacity", "bandwidth", "latency", "throughput", "inference", "yield", "energy",
        "endurance", "cost", "performance", "memory", "gpu", "cpu", "dram", "hbm", "ssd"}

def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8")) if Path(path).exists() else []


def paper_vectors(chunks, vectors):
    names = sorted({chunk["paper"] for chunk in chunks})
    rows = []
    for name in names:
        mine = [i for i, chunk in enumerate(chunks) if chunk["paper"] == name]
        average = vectors[mine].mean(axis=0)
        rows.append(average / np.linalg.norm(average))
    return names, np.array(rows)


def squeeze_to_2d(rows):
    centred = rows - rows.mean(axis=0)
    u, s, _ = np.linalg.svd(centred, full_matrices=False)  # this is PCA
    points = np.zeros((len(rows), 2))
    points[:, :len(s)] = (u * s)[:, :2]  # a single paper has only one direction
    return points


def find_links(names, facts):
    found = {name: {} for name in names}  # paper -> {thing: page}
    for f in facts:
        for thing in (f["from"], f["to"]):
            if squash(thing) in DULL or re.match(r"(figure|fig\.|table|section)\s*\d", thing.lower()):
                continue
            found[f["paper"]].setdefault(squash(thing), (thing, f["page"]))

    links = []
    for a, b in combinations(names, 2):
        shared = []
        for key in found[a].keys() & found[b].keys():
            papers_with_it = sum(key in things for things in found.values())
            shared.append({"thing": found[a][key][0],
                           "weight": round(math.log(len(names) / papers_with_it), 2),
                           "pages": [found[a][key][1], found[b][key][1]]})
        shared.sort(key=lambda s: -s["weight"])
        strength = sum(s["weight"] for s in shared)
        if strength > 0:
            links.append({"a": a, "b": b, "strength": round(strength, 2), "shared": shared})
    return sorted(links, key=lambda link: -link["strength"])


def build_map():
    chunks = load("index/chunks.json")
    if not chunks:
        return {"papers": [], "links": [], "relations": []}
    names, rows = paper_vectors(chunks, np.load("index/vectors.npy"))
    points = squeeze_to_2d(rows)
    special = rows - rows.mean(axis=0)  # what makes each paper different from the average one
    special /= np.linalg.norm(special, axis=1, keepdims=True) + 1e-9  # never divide by zero
    similar = special @ special.T

    papers = []
    for i, name in enumerate(names):
        order = [j for j in np.argsort(similar[i])[::-1] if j != i]
        papers.append({"name": name, "x": float(points[i, 0]), "y": float(points[i, 1]),
                       "closest": [names[j] for j in order[:3]]})
    judged = Path("index/relations.json")
    relations = [r for r in load(judged) if r["checked"]] if judged.exists() else []
    return {"papers": papers, "links": find_links(names, load("index/graph.json")), "relations": relations}


if __name__ == "__main__":
    data = build_map()
    for paper in data["papers"]:
        print(f"{paper['name']}: closest are {', '.join(paper['closest'])}")
    print("\nStrongest links:")
    for link in data["links"][:8]:
        things = ", ".join(s["thing"] for s in link["shared"][:4])
        print(f"{link['strength']:.1f}  {link['a']} - {link['b']}: {things}")