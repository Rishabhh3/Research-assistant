import argparse
from pathlib import Path

from .answer import ask_ollama, build_prompt
from .index import Embedder, PaperIndex
from .ingest import load_folder

STORE = Path("data")


def main():
    parser = argparse.ArgumentParser(prog="assistant")
    commands = parser.add_subparsers(dest="command", required=True)

    index_cmd = commands.add_parser("index", help="read PDFs and build the index")
    index_cmd.add_argument("--papers", type=Path, default=Path("papers"))

    for name in ["search", "ask"]:
        cmd = commands.add_parser(name)
        cmd.add_argument("question")
        cmd.add_argument("-k", type=int, default=5, help="chunks to use")

    args = parser.parse_args()

    if args.command == "index":
        chunks = load_folder(args.papers)
        if not chunks:
            raise SystemExit(f"No readable PDFs in {args.papers}/")
        PaperIndex.build(chunks, Embedder()).save(STORE)
        papers = len({c.paper for c in chunks})
        print(f"Indexed {len(chunks)} chunks from {papers} papers.")
        return

    if not (STORE / "vectors.faiss").exists():
        raise SystemExit("No index yet. Run: python -m assistant index")
    index = PaperIndex.load(STORE, Embedder())
    results = index.search(args.question, k=args.k)

    if args.command == "search":
        for score, c in results:
            print(f"{score:.3f}  {c.paper} p.{c.page}: {c.text[:150]}...")
        return

    chunks = [c for _, c in results]
    print(ask_ollama(build_prompt(args.question, chunks)))
    print("\nSources:")
    for n, c in enumerate(chunks, start=1):
        print(f"  [{n}] {c.paper}, page {c.page}")


if __name__ == "__main__":
    main()