import json
import os
import urllib.error
import urllib.request

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "qwen3:8b")


def build_prompt(question, chunks):
    sources = "\n\n".join(
        f"[{n}] ({c.paper}, page {c.page})\n{c.text}"
        for n, c in enumerate(chunks, start=1))
    return (
        "Answer the question using ONLY the sources below.\n"
        "After each claim, cite the source number, like [2].\n"
        "Copy numbers exactly. If the sources do not contain the answer, "
        "say that you could not find it.\n\n"
        f"SOURCES:\n{sources}\n\nQUESTION: {question}\nANSWER:")


def ask_ollama(prompt):
    body = json.dumps({
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "think":False,
        "stream": False,
        "options": {"temperature": 0, "num_ctx": 8192},
    }).encode()
    request = urllib.request.Request(
        f"{OLLAMA_URL}/api/generate", data=body,
        headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=600) as response:
            return json.load(response)["response"].strip()
    except urllib.error.HTTPError as error:
        raise SystemExit(f"Ollama error {error.code}: {error.read().decode()}\n"
                         f"Try: ollama pull {OLLAMA_MODEL}")
    except urllib.error.URLError:
        raise SystemExit(f"Cannot reach Ollama at {OLLAMA_URL}. Is it running?")