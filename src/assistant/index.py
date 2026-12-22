import numpy as np
import faiss
import json
from dataclasses import asdict
from pathlib import Path

from .ingest import Chunk
#from ingest file import Chunk class

MODEL_NAME = "BAAI/bge-small-en-v1.5"
# This model works better when questions (not chunks) start with this line.
QUERY_PREFIX = "Represent this sentence for searching relevant passages: "


class Embedder:
    def __init__(self, model_name=MODEL_NAME):
        from sentence_transformers import SentenceTransformer
        self.model = SentenceTransformer(model_name)

    def chunks(self, texts):
        return self._encode(texts)

    def question(self, text):
        return self._encode([QUERY_PREFIX + text])

    # The _ at the start of _encode is a Python convention meaning "used inside this class only".
    def _encode(self, texts):
        vectors = self.model.encode(texts, normalize_embeddings=True)
        return np.asarray(vectors, dtype="float32")

class PaperIndex:
    def __init__(self, chunks, faiss_index, embedder):
        self.chunks = chunks
        self.faiss_index = faiss_index
        self.embedder = embedder

    '''@classmethod means you call it on the class, not on an object:
          PaperIndex.build(...). Python passes the class itself in as cls,
            so here cls is just PaperIndex. We need that because no PaperIndex object exists yet. 
        This method is what creates one.'''
    @classmethod
    def build(cls, chunks, embedder):
        if not chunks:
            raise ValueError("No text to index. Put PDFs in papers/.")
        vectors = embedder.chunks([c.text for c in chunks])
        faiss_index = faiss.IndexFlatIP(vectors.shape[1])
        faiss_index.add(vectors)
        return cls(chunks, faiss_index, embedder)

    def search(self, question, k=5):
        scores, ids = self.faiss_index.search(self.embedder.question(question), k)
        return [(float(s), self.chunks[i])
                for s, i in zip(scores[0], ids[0]) if i != -1]

    # saves it in json format in disk 
    def save(self, folder: Path):
        folder.mkdir(parents=True, exist_ok=True)
        faiss.write_index(self.faiss_index, str(folder / "vectors.faiss"))
        data = [asdict(c) for c in self.chunks]
        (folder / "chunks.json").write_text(json.dumps(data), encoding="utf-8")

    # loads it from disk, from json to chunks again and vector.faiss to faiss_index
    @classmethod
    def load(cls, folder: Path, embedder):
        faiss_index = faiss.read_index(str(folder / "vectors.faiss"))
        data = json.loads((folder / "chunks.json").read_text(encoding="utf-8"))
        return cls([Chunk(**d) for d in data], faiss_index, embedder)