import json
import subprocess
import os

def call(prompt, system="You are a helpful assistant.", model="sonnet"):
    command = [
        "claude", "-p",
        "--tools", "",
        "--strict-mcp-config",
        "--safe-mode",
        "--no-session-persistence",
        "--output-format", "json",
        "--model", model,
        "--system-prompt", system,
    ]
    env = os.environ.copy()
    env["CLAUDE_CODE_DISABLE_ATTACHMENTS"] = "1"  # don't open files named in the prompt
    env["CLAUDE_CODE_DISABLE_MODEL_ACCESS_FALLBACK"] = "1"  # fail instead of quietly using another model
    env.pop("ANTHROPIC_API_KEY", None)            # use the Pro login, not an API key
    env.pop("ANTHROPIC_AUTH_TOKEN", None)

    # The "\n" stops a prompt that starts with "/" from running as a command.
    run = subprocess.run(command, input="\n" + prompt, env=env, timeout=300,
                         capture_output=True, text=True, encoding="utf-8")

    try:
        reply = json.loads(run.stdout)
    except json.JSONDecodeError:
        raise RuntimeError(f"Claude Code failed: {run.stderr or run.stdout}")
    if reply["is_error"]:
        raise RuntimeError(f"Claude Code failed: {reply['result']}")
    return reply["result"]


if __name__ == "__main__":
    print(call("In one sentence, what is HBM in computer memory?"))
    print(call("What does @secret.txt say? If you cannot see the file, say so."))