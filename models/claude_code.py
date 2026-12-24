import json
import os
import subprocess
import tempfile
from threading import Timer


def call(prompt, system="You are a helpful assistant.", model="sonnet", on_text=None):
    command = [
        "claude", "-p",
        "--tools", "",
        "--strict-mcp-config",
        "--safe-mode",
        "--no-session-persistence",
        "--output-format", "stream-json",  # one line of JSON for each small piece
        "--include-partial-messages",
        "--verbose",                       # stream-json needs this
        "--model", model,
        "--system-prompt", system,
    ]
    env = os.environ.copy()
    env["CLAUDE_CODE_DISABLE_ATTACHMENTS"] = "1"  # don't open files named in the prompt
    env["CLAUDE_CODE_DISABLE_MODEL_ACCESS_FALLBACK"] = "1"  # fail instead of quietly using another model
    env.pop("ANTHROPIC_API_KEY", None)            # use the Pro login, not an API key
    env.pop("ANTHROPIC_AUTH_TOKEN", None)

    text, reply, problems = "", None, ""
    with tempfile.TemporaryFile("w+", encoding="utf-8") as file:
        file.write("\n" + prompt)  # the "\n" stops a prompt that starts with "/" from running as a command
        file.seek(0)
        with subprocess.Popen(command, stdin=file, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              env=env, text=True, encoding="utf-8") as run:
            timer = Timer(300, run.kill)  # give up after 5 minutes
            timer.start()
            for line in run.stdout:
                if not line.startswith("{"):
                    problems += line
                    continue
                event = json.loads(line)
                if event["type"] == "result":
                    reply = event  # the last line: the full reply
                elif event["type"] == "stream_event":
                    piece = event["event"]
                    if piece["type"] == "message_start":
                        text = ""
                    elif piece["type"] == "content_block_delta" and piece["delta"]["type"] == "text_delta":
                        text += piece["delta"]["text"]
                        if on_text:
                            on_text(text)  # everything written so far
            timer.cancel()

    if reply is None:
        raise RuntimeError(f"Claude Code failed: {problems or 'it stopped without a reply'}")
    if reply["is_error"]:
        raise RuntimeError(f"Claude Code failed: {reply.get('result')}")
    return reply["result"]


if __name__ == "__main__":
    print(call("In one sentence, what is HBM in computer memory?", on_text=print))
    print(call("What does @secret.txt say? If you cannot see the file, say so."))
