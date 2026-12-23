import sys
from pathlib import Path
from tools.read_pdf import read_pdf

SIZE = 200     # words in a chunk
OVERLAP = 40   # words repeated from the previous chunk


def chunk_paper(path):
    chunks = []
    for page in read_pdf(path):
        words = page["text"].split()
        for start in range(0, len(words), SIZE - OVERLAP):
            chunks.append({
                "paper": Path(path).stem,
                "page": page["page"],
                "text": " ".join(words[start:start + SIZE]),
            })
            if start + SIZE >= len(words):
                break  # this chunk reached the end of the page
    return chunks


if __name__ == "__main__":
    chunks = chunk_paper(sys.argv[1])
    print(len(chunks), "chunks")
    for chunk in chunks[:2]:
        print(f"\n--- {chunk['paper']}, page {chunk['page']} ---")
        print(chunk["text"])