# Research assistant for computer-architecture papers

Ask questions over your own collection of papers and get answers with the paper and page.
If the papers don't contain the answer, it says so.

It runs on your computer and uses your own Claude Code login. No API key needed.

## How it works

1. **Search:** papers are split into 200-word chunks. Hybrid search combines meaning (a small local embedding model) with exact keywords.
2. **Knowledge graph:** Claude turns each paper into facts such as `HBF Sucks -> cites -> H3`. A fact is kept only if both names are on the page it gives.
3. **Agent loop:** plain Python, no framework. Claude picks a tool, my code runs it, for at most 5 steps.
4. **Web page:** a chat with live answers, follow-up questions and citations that open the paper at the right page. It also has a map of all papers, shows how they relate, and lets you add papers and choose a model for each job.

## Results

Nine questions never used for tuning, over 12 papers, one run each, with Claude Sonnet:

|                                               | Search only | With graph |
| --------------------------------------------- | ----------- | ---------- |
| Right answers                                 | 8/9         | 9/9        |
| Every expected paper cited, with a right page | 5/9         | 6/9        |
| Papers cited on the 5 cross-paper questions   | 8 of 18     | 14 of 18   |

This is a small test. The graph helped with questions that need several papers. On single-paper questions both versions did equally well.

## Setup

You need Python 3.12 or newer and [Claude Code](https://code.claude.com/docs/en/setup), signed in with your own account.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Put at least 3 PDFs in `papers/`. File names are used in citations, so keep them short and clear. Then:

```bash
python -m tools.add_papers    # about 1 model call per paper
python -m tools.relate        # at most 1 model call per paper
python -m uvicorn web.server:app --port 8000
```

Open http://127.0.0.1:8000, or ask from the terminal:

```bash
python -m harness.agent "Which of my papers cite H3?" --graph
```

## Use it from other AI apps

`mcp_server.py` is an MCP server, a standard way to share tools with other AI apps. It offers paper search, graph lookup and a list of your papers. To add it to Claude Code, run this in the project folder:

```bash
claude mcp add --scope user research-papers -- "$PWD/.venv/bin/python" "$PWD/mcp_server.py"
```

Type `/mcp` in Claude Code to check it. The results above don't cover answers given this way, because the other app runs its own loop.

## Learn more

The `docs/` folder explains the project: `index.html` is an overview, `how.html` walks through the code, and `why.html` gives the reason behind each choice.

## Evaluation

```bash
python -m eval.run_eval --fresh --graph
```

The questions need the same 12 papers, which are not included for copyright reasons.

## Limits

- PDFs must have selectable text. Scans don't work.
- Text inside figures is read as loose words.
- The graph keeps about 40 facts per paper, so it can miss some links.
- A follow-up is rewritten into a full question first. If "Understood as" on the page looks wrong, ask again in full.
- A right page doesn't guarantee that every word of an answer is right. Check important claims in the paper.

## Privacy

Your papers, index, chats and saved answers stay on your computer, but the text needed to answer goes to Claude, or to the app you connect through MCP.
This project never reads or stores your Claude login.
