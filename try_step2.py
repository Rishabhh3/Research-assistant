from pathlib import Path
from assistant.ingest import load_folder

chunks = load_folder(Path("papers"))
print("Total chunks:", len(chunks))
if chunks:
    c = chunks[0]
    print(c.paper, "page", c.page)
    print(c.text[:500])