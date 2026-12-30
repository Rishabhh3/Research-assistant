import re
from pathlib import Path
from typing import Annotated
import json
from queue import Queue
from threading import Thread

from fastapi import Body, FastAPI, Header, HTTPException
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel
from harness.chat import full_question

from harness.agent import run_agent
from tools.add_papers import GRAPH, add_to_graph, add_to_search, load
from tools.chunk import chunk_paper
from tools.paper_map import build_map
from tools.relate import relate

from models.settings import Models, load_models, save_models

app = FastAPI()


class Question(BaseModel):
    question: str
    earlier: list[dict[str, str]] = []  # questions and answers from the same chat


@app.get("/")
def page():
    return FileResponse("web/index.html")

@app.get("/paper/{name}")
def paper(name: str):
    for path in Path("papers").glob("*.pdf"):
        if path.stem == name:  # only files already in papers/ can be opened
            return FileResponse(path, media_type="application/pdf")
    raise HTTPException(404)

@app.get("/models")
def get_models():
    return load_models()


@app.post("/models")
def set_models(models: Models):
    save_models(models)
    return models

@app.get("/map")
def paper_map():
    return build_map()

@app.post("/ask")
def ask(q: Question):
    events = Queue()

    def work():
        try:
            question = full_question(q.question, q.earlier)
            if question != q.question:
                events.put({"asked": question})  # show how the follow-up was understood
            events.put(run_agent(question, use_graph=True, tell=events.put))
        except Exception as error:
            events.put({"answer": f"Something went wrong: {error}", "found": None})
        events.put(None)  # the end

    Thread(target=work, daemon=True).start()
    lines = (json.dumps(event) + "\n" for event in iter(events.get, None))
    return StreamingResponse(lines, media_type="application/x-ndjson")

@app.post("/add")
def add(name: str, pdf: Annotated[bytes, Body()], content_type: Annotated[str, Header()]):
    name = re.sub(r"[^\w .-]", "", name).strip(" .")  # no slashes, so the file stays inside papers/
    if content_type != "application/pdf" or not name:
        raise HTTPException(400)

    path = Path("papers") / f"{name}.pdf"
    if path.exists():
        return {"error": f"You already have a paper called {name}."}

    path.write_bytes(pdf)
    try:
        if not chunk_paper(path):
            raise ValueError("no text found, it may be a scan")
        add_to_search([path])
    except Exception as error:
        path.unlink()  # leave nothing behind if the PDF can't be read
        return {"error": f"Could not read this PDF: {error}"}

    add_to_graph([path])                                     # 1 model call
    if name not in {f["paper"] for f in load(GRAPH)}:
        return {"name": name, "error": "Added to search, but not to the graph. Run tools.add_papers to try again."}
    try:
        relate(name, build_map())                            # 1 model call
    except Exception as error:
        return {"name": name, "error": f"Added, but not compared with other papers: {error}"}
    return {"name": name}

for folder in ("papers", "index"):
    Path(folder).mkdir(exist_ok=True)  # a new user has neither yet


@app.get("/graph.js")
def graph_code():
    return FileResponse("web/graph.js")


@app.get("/graph")
def graph():
    return load(GRAPH)