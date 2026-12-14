from pathlib import Path
from assistant.ingest import load_folder
from assistant.index import Embedder, PaperIndex

chunks = load_folder(Path("papers"))
print("Embedding", len(chunks), "chunks...")
index = PaperIndex.build(chunks, Embedder())

question = "How is the KV cache stored?"   # change to fit your papers
for score, c in index.search(question, k=5):
    print(f"\n{score:.3f}  {c.paper}, page {c.page}")
    print(c.text[:200])