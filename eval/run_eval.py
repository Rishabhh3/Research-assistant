import json
import re
import sys
from pathlib import Path

from harness.agent import run_agent

def score(q, reply):
    if "sources" not in q and q["paper"] is None:  # the right answer is "not in the papers"
        ok = reply.get("found") is False
        return ok, ok, []

    sources = q.get("sources") or {q["paper"]: q["pages"]}
    text = reply["answer"].lower()
    citations = re.findall(r"\[.*?\]", text)
    without_citations = re.sub(r"\[.*?\]", "", text)
    words_ok = reply.get("found") is True and all(
        word.lower() in without_citations for word in q["must_say"])

    # A paper is missing if no citation has its name and one of its right pages.
    missing = [paper for paper, pages in sources.items() if not any(
        paper.lower() in c and str(page) in re.findall(r"\b\d+\b", c)
        for c in citations for page in pages)]
    return words_ok, not missing, missing


if __name__ == "__main__":
    file = "eval/fresh.json" if "--fresh" in sys.argv else "eval/questions.json"
    questions = json.loads(Path(file).read_text(encoding="utf-8"))
    if "--cross" in sys.argv:
        questions = [q for q in questions if "sources" in q]
    right_answers = right_pages = 0

    for q in questions:
        print("\nQ:", q["question"])
        try:
            reply = run_agent(q["question"], use_graph="--graph" in sys.argv)
        except Exception as error:
            reply = {"answer": f"ERROR: {error}", "found": None}
        words_ok, page_ok, missing = score(q, reply)
        if missing:
            print("missing:", ", ".join(missing))
        right_answers += words_ok
        right_pages += page_ok
        print("A:", reply["answer"], "| found:", reply.get("found"))
        print("answer:", "PASS" if words_ok else "FAIL", "| page:", "PASS" if page_ok else "FAIL")

    print(f"\nRight answers: {right_answers}/{len(questions)}")
    print(f"Right pages:   {right_pages}/{len(questions)}")