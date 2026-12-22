import json
from pathlib import Path

import numpy as np
from fastembed import TextEmbedding


def load_model():
    return TextEmbedding("BAAI/bge-small-en-v1.5", cache_dir="index/model")


if __name__ == "__main__":
    chunks = json.loads(Path("index/chunks.json").read_text(encoding="utf-8"))
    texts = [chunk["text"] for chunk in chunks]

    vectors = np.array(list(load_model().embed(texts)))
    np.save("index/vectors.npy", vectors)
    print("Saved vectors:", vectors.shape)