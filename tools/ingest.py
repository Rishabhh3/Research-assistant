import json
from pathlib import Path

from chunk import chunk_paper

all_chunks = []
for path in sorted(Path("papers").glob("*.pdf")):
    chunks = chunk_paper(path)
    print(f"{path.name}: {len(chunks)} chunks")
    all_chunks.extend(chunks)

Path("index").mkdir(exist_ok=True)
Path("index/chunks.json").write_text(
    json.dumps(all_chunks, indent=2, ensure_ascii=False), encoding="utf-8")
print(f"Saved {len(all_chunks)} chunks to index/chunks.json")