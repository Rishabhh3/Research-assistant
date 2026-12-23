import json
import sys
import math
import re
from collections import Counter
from pathlib import Path
from tools.embed import load_model

import numpy as np

def find_words(text):
    return re.findall(r"\w+", text.lower())


def keyword_scores(question, chunks):
    counts = [Counter(find_words(chunk["text"])) for chunk in chunks]
    scores = np.zeros(len(chunks))
    for word in set(find_words(question)):
        found_in = sum(word in c for c in counts)
        rarity = math.log(1 + len(chunks) / (1 + found_in))   # rare words count more
        for i, c in enumerate(counts):
            scores[i] += rarity * c[word] / (c[word] + 1.5)   # repeats help less and less
    return scores


def search_papers(question, top_k=5):
    chunks = json.loads(Path("index/chunks.json").read_text(encoding="utf-8"))
    vectors = np.load("index/vectors.npy")

    question_vector = next(iter(load_model().query_embed(question)))
    meaning = vectors @ question_vector
    keywords = keyword_scores(question, chunks)

    # A chunk gets points for its place in each list, so a high place in both wins.
    combined = np.zeros(len(chunks))
    for scores in (meaning, keywords):
        for place, i in enumerate(np.argsort(scores)[::-1]):
            if scores[i] > 0:
                combined[i] += 1 / (60 + place)

    best = np.argsort(combined)[::-1][:top_k]
    return [{**chunks[i], "score": float(combined[i])} for i in best]

if __name__ == "__main__":
    for result in search_papers(sys.argv[1]):
        print(f"\n{result['score']:.3f}  {result['paper']}, page {result['page']}")
        print(result["text"][:200])