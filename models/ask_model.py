import hashlib
import json
from pathlib import Path

from models.claude_code import call

def ask_model(prompt, system="You are a helpful assistant.", model="sonnet", check=None, on_text=None):
    question = {"prompt": prompt, "system": system, "model": model}
    name = hashlib.sha256(json.dumps(question).encode()).hexdigest()
    file = Path("results") / f"{name}.json"

    if file.exists():
        print("[saved answer]")
        return json.loads(file.read_text(encoding="utf-8"))["answer"]

    print("[model call]")
    answer = call(prompt, system, model, on_text)

    if check:
        check(answer)  # a badly formatted reply gives an error here, so it is never saved

    file.parent.mkdir(exist_ok=True)
    file.write_text(json.dumps({**question, "answer": answer}, indent=2), encoding="utf-8")
    return answer


if __name__ == "__main__":
    question = "In one sentence, what is a KV cache in an LLM?"
    print(ask_model(question))
    print(ask_model(question))