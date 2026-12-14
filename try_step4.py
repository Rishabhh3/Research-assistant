from pathlib import Path
from assistant.index import Embedder, PaperIndex
from assistant.answer import build_prompt, ask_ollama

index = PaperIndex.load(Path("data"), Embedder())
question = "How is the KV cache stored?"    # change to fit your papers

results = index.search(question, k=5)
chunks = [c for _, c in results]
print(ask_ollama(build_prompt(question, chunks)))

print("\nSources:")
for n, c in enumerate(chunks, start=1):
    print(f"  [{n}] {c.paper}, page {c.page}")