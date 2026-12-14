import time
from pathlib import Path
from assistant.index import Embedder, PaperIndex

index = PaperIndex.load(Path("data"), Embedder())

start = time.time()
results = index.search("How is the KV cache stored?", k=5)
print(f"Search took {time.time() - start:.3f} s")

for score, c in results:
    print(f"{score:.3f}  {c.paper}, page {c.page}")