# Quick checks that need no model calls and no papers.
import asyncio
import json
import re
import subprocess
from pathlib import Path

import pytest
from fastapi import HTTPException

import harness.agent as agent
import models.ask_model as saved
from eval.run_eval import score
from tools.build_graph import on_page
from tools.paper_map import build_map
from web import server


def fake_model(monkeypatch, replies):
    replies = iter(replies)
    monkeypatch.setattr(agent, "ask_model", lambda *args, **kwargs: next(replies))
    monkeypatch.setattr(agent, "search_papers", lambda question: [{"paper": "vLLM", "page": 4, "text": "some text"}])


def test_agent_searches_then_answers(monkeypatch):
    fake_model(monkeypatch, ['{"tool": "search_papers", "question": "KV cache"}',
                             '{"answer": "It is big [vLLM, page 4].", "found": true}'])
    assert agent.run_agent("How big is it?")["answer"] == "It is big [vLLM, page 4]."


def test_agent_stops_after_the_last_step(monkeypatch):
    fake_model(monkeypatch, ['{"tool": "search_papers", "question": "again"}'] * agent.MAX_STEPS)
    assert agent.run_agent("A hard question")["found"] is None


def test_answer_can_be_read_while_it_is_written():
    assert agent.partial_answer('{"answer": "It is \\"big\\" and') == 'It is "big" and'


def test_bad_reply_is_not_saved(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(saved, "call", lambda *args: "Sorry, no JSON")
    with pytest.raises(Exception):
        saved.ask_model("question", check=agent.read_reply)
    assert not list(tmp_path.rglob("*.json"))


def test_fact_must_be_on_its_page():
    assert on_page("KV cache", "Mooncake", "Mooncake pools the KVCache.")
    assert not on_page("RRAM", "Mooncake", "Mooncake pools the KVCache.")


def test_answer_needs_the_right_page():
    question = {"must_say": ["16"], "paper": "vLLM", "pages": [12]}
    assert score(question, {"answer": "16 tokens [vLLM, page 12]", "found": True})[:2] == (True, True)
    assert score(question, {"answer": "16 tokens [vLLM, page 3]", "found": True})[:2] == (True, False)


def test_empty_library_gives_an_empty_map(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    assert build_map()["papers"] == []


def test_ask_streams_the_answer(monkeypatch):
    def fake_agent(question, use_graph, tell):
        tell({"step": "Searching"})
        return {"answer": "Yes", "found": True}

    async def read_all(response):
        return [json.loads(line) async for line in response.body_iterator]

    monkeypatch.setattr(server, "run_agent", fake_agent)
    events = asyncio.run(read_all(server.ask(server.Question(question="Does it work?"))))
    assert events == [{"step": "Searching"}, {"answer": "Yes", "found": True}]


def test_files_outside_the_papers_folder_stay_closed():
    with pytest.raises(HTTPException):
        server.paper("../README")


def test_no_private_files_in_git():
    files = subprocess.run(["git", "ls-files"], capture_output=True, text=True, check=True).stdout.splitlines()
    assert files
    assert not [f for f in files if f.startswith(("papers/", "index/", "results/")) or f.endswith((".pdf", ".env"))]


def test_overview_pages_have_all_their_files():
    for page in Path("docs").glob("*.html"):
        for name in re.findall(r'(?:href|src)="([\w.-]+\.(?:css|js|html))"', page.read_text(encoding="utf-8")):
            assert (Path("docs") / name).exists(), f"{page} needs {name}"
