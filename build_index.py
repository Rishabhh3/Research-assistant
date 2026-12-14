from pathlib import Path
from assistant.ingest import load_folder
from assistant.index import Embedder, PaperIndex

chunks = load_folder(Path("papers"))
PaperIndex.build(chunks, Embedder()).save(Path("data"))
print("Saved", len(chunks), "chunks")

'''
FAISS only knows positions. If the order got mixed up,
 FAISS would correctly find "vector 7 is closest", 
 but chunk 7 in the JSON would be some other text. 
 You'd get wrong pages and wrong citations, with no error message. 
 That's why we always save and load both files together and rebuild 
 both when papers change.
'''