import json
import sys
from pathlib import Path
from tools.embed import load_model

import numpy as np


def search_papers(question, top_k=5):
    chunks = json.loads(Path("index/chunks.json").read_text(encoding="utf-8"))
    vectors = np.load("index/vectors.npy")

    question_vector = next(iter(load_model().query_embed(question)))
    scores = vectors @ question_vector           # one score per chunk
    best = np.argsort(scores)[::-1][:top_k]      # highest scores first

    return [{**chunks[i], "score": float(scores[i])} for i in best]


if __name__ == "__main__":
    for result in search_papers(sys.argv[1]):
        print(f"\n{result['score']:.2f}  {result['paper']}, page {result['page']}")
        print(result["text"][:200])