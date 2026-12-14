from dataclasses import dataclass
from pathlib import Path

from pypdf import PdfReader

@dataclass
class Chunk:
    paper : str     # file name without .pdf
    page : int      # page number, used in citations
    text : str


def split_words(text, size = 200, overlap = 40):
        if not 0 <= overlap < size:
            raise ValueError("Overlap must be >=0 and < size ")

        words = text.split()

        pieces = []

        for start in range(0, len(words), size-overlap):
            pieces.append(" ".join(words[start : start+size]))

            if start + size > len(words):
                break

        return pieces
'''Each new piece starts 180 words (220 − 40) after the previous one. 
    The break stops us from making an extra piece that only repeats the end.'''


def load_pdf(path):
        chunks = []

        for page_no, page in enumerate(PdfReader(path).pages, start = 1):
            for piece in split_words(page.extract_text() or ""):
                chunks.append(Chunk(path.stem, page_no, piece))
                # It wraps it with the paper name and page number:
                # That's how every chunk knows where it came from, and it's what makes citations possible later.

        return chunks

def load_folder(folder : Path):
        chunks = []

        for path in sorted(folder.glob("*.pdf")):
            try:
                found = load_pdf(path)
            except Exception as error:
                print(f"Skipped {path.name} : {error}")
                continue

            if not found:
                print(f"skipped {path.name}: no text found (scanned PDF?)")

            chunks.extend(found)

        return chunks
    