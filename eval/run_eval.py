import json
import re
from pathlib import Path

from harness.agent import run_agent

def score(q, reply):
    if q["paper"] is None:  # the right answer is "not in the papers"
        ok = reply.get("found") is False
        return ok, ok

    text = reply["answer"].lower()
    citations = re.findall(r"\[.*?\]", text)
    without_citations = re.sub(r"\[.*?\]", "", text)
    words_ok = reply.get("found") is True and all(
        word.lower() in without_citations for word in q["must_say"])
    page_ok = any(
        q["paper"].lower() in c and str(page) in re.findall(r"\d+", c)
        for c in citations for page in q["pages"]
    )
    return words_ok, page_ok


if __name__ == "__main__":
    questions = json.loads(Path("eval/questions.json").read_text(encoding="utf-8"))
    right_answers = right_pages = 0

    for q in questions:
        print("\nQ:", q["question"])
        try:
            reply = run_agent(q["question"])
        except Exception as error:
            reply = {"answer": f"ERROR: {error}", "found": None}
        words_ok, page_ok = score(q, reply)
        right_answers += words_ok
        right_pages += page_ok
        print("A:", reply["answer"], "| found:", reply.get("found"))
        print("answer:", "PASS" if words_ok else "FAIL", "| page:", "PASS" if page_ok else "FAIL")

    print(f"\nRight answers: {right_answers}/{len(questions)}")
    print(f"Right pages:   {right_pages}/{len(questions)}")