#!/bin/bash
# Double-click to start the assistant. The first time, it also installs what it needs.
cd "$(dirname "$0")" || exit 1
URL=http://127.0.0.1:8000

stop() { echo; echo "$1"; read -r -p "Press Enter to close. "; exit 1; }

if curl -s -o /dev/null "$URL"; then  # already running
  open "$URL"
  exit
fi

command -v claude > /dev/null || stop "Claude Code is missing. Install it from https://code.claude.com and sign in, then try again."

if ! .venv/bin/python -c "import fastapi, fastembed, mcp" 2> /dev/null; then
  python3 -c "import sys; sys.exit(sys.version_info < (3, 12))" 2> /dev/null ||
    stop "This needs Python 3.12 or newer. Install it from https://www.python.org, then try again."
  echo "Setting up. This happens only once and takes a few minutes..."
  python3 -m venv .venv && .venv/bin/pip install -r requirements.txt || stop "The setup failed. The reason is above."
fi

# Open the page as soon as the server answers.
(for _ in $(seq 60); do curl -s -o /dev/null "$URL" && open "$URL" && break; sleep 1; done) &

echo "The assistant is running. Keep this window open, and close it to stop."
.venv/bin/python -m uvicorn web.server:app --port 8000 || stop "The server stopped. The reason is above."