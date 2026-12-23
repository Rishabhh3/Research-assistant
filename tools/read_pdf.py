import re
import sys
import unicodedata

from pypdf import PdfReader


def clean(text):
    text = unicodedata.normalize("NFKC", text)  # joined "fl" -> normal "fl"
    text = re.sub(r"([a-z])-\n([a-z])", r"\1\2", text)  # "How-\never" -> "However"
    text = re.sub(r"\s+", " ", text)                    # line breaks -> one space
    return text.strip()


def read_pdf(path):
    pages = []
    for number, page in enumerate(PdfReader(path).pages, start=1):
        pages.append({"page": number, "text": clean(page.extract_text())})
    return pages


if __name__ == "__main__":
    for page in read_pdf(sys.argv[1]):
        print(f"--- page {page['page']}: {len(page['text'])} characters ---")
        print(page["text"][:300])