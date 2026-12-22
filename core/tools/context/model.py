#!/usr/bin/env python3
"""
model.py — run one question to a small model through Claude Code, with nothing else loaded.

ask_model(system, prompt, ...) starts `claude -p` once and gives back (the JSON object it answered, what it cost).
The shape is asked for in the system text and not with a schema flag, which costs a second turn; the caller checks it.
The run has no tools, no settings, no project or personal instructions, no connected servers and keeps no
session, so it can do nothing but answer, and it starts cheap: about 700 tokens of its own (measured
2026-12-14). A run started from inside another session of Claude Code inherits that session's variables and
then carries about 12,000 tokens more, so those variables are left out (clean_env); the ones that say who is
logged in stay.

A model that cannot be run is never "nothing found": every failure is a Refusal, finder_unavailable, with the
reason in plain words. The finder then answers from the plain word search (local_finder.py) and says so. Standard library only.
"""

import json
import os
import signal
import subprocess
import tempfile
import time

from pull import Refusal

SIGNED_IN = ("CLAUDE_CONFIG_DIR", "CLAUDE_CODE_OAUTH_TOKEN", "CLAUDE_CODE_USE_BEDROCK", "CLAUDE_CODE_USE_VERTEX",
             "CLAUDE_CODE_USE_FOUNDRY", "CLAUDE_CODE_SKIP_BEDROCK_AUTH", "CLAUDE_CODE_SKIP_VERTEX_AUTH")
PROGRAM = "claude"
EFFORT = "low"  # how long the model thinks; a caller that wants none says so in its system text


def unavailable(why):
    """The refusal of a model that cannot be run; `why` keeps the reason alone, for the note of an answer the plain search gave instead."""
    refusal = Refusal("finder_unavailable", f"The finder could not be run, so nobody looked: {why} This does not mean that "
                      "nothing was found.")
    refusal.why = why
    return refusal


def clean_env(env=None):
    """The environment without the variables of the session this was started from."""
    env = os.environ if env is None else env
    return {k: v for k, v in env.items() if not k.startswith("CLAUDE") or k in SIGNED_IN}


def command(model, budget, system_file, effort=EFFORT):
    return [PROGRAM, "-p", "--model", model, "--output-format", "json", "--system-prompt-file", system_file, "--tools", "", "--setting-sources", "", "--strict-mcp-config",
            "--disable-slash-commands", "--effort", effort, "--no-session-persistence", "--max-budget-usd", str(budget)]


def start(args, prompt, seconds, folder, env):
    """Run the program for at most `seconds`; returns (exit code, stdout, stderr). At the limit it is stopped with
    every process it started."""
    proc = subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                            cwd=folder, env=env, start_new_session=True)
    try:
        out, err = proc.communicate(prompt, timeout=seconds)
        return proc.returncode, out, err
    except subprocess.TimeoutExpired:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except OSError:
            pass
        proc.communicate()
        raise


def reason(answer, err):
    """Why a run failed, in the program's own words, in one line."""
    said = answer.get("result") or "; ".join(str(e) for e in answer.get("errors") or []) or err.strip()
    if answer.get("subtype") == "error_max_budget_usd":
        said = "the run reached its budget cap"
    return (str(said).strip().splitlines() or ["the claude command gave no reason"])[-1][:300].rstrip(".") + "."


def first_object(text):
    """The first JSON object in a text, or None. A model may put a word or a fence around it."""
    start = str(text or "").find("{")
    try:
        said = json.JSONDecoder().raw_decode(str(text)[start:])[0] if start >= 0 else None
    except ValueError:
        return None
    return said if isinstance(said, dict) else None


def ask_model(system, prompt, model, seconds, budget, folder, effort=EFFORT, again=True):
    """One question, one answer, a JSON object. `folder` is an empty working folder: always the same one, so
    the same system text is read from the model's cache the next time. `again` is False for a text that nobody sends a second
    time: it is not put in that cache, which costs more than reading it once (2.6 and not 4.5 cents for a short list, 2026-12-14)."""
    os.makedirs(folder, exist_ok=True)
    handle, system_file = tempfile.mkstemp(prefix="system-", suffix=".txt")
    began = time.time()
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as fh:
            fh.write(system)
        code, out, err = start(command(model, budget, system_file, effort), prompt, seconds, folder, {**clean_env(), **({} if again else {"DISABLE_PROMPT_CACHING": "1"})})
    except FileNotFoundError as exc:
        raise unavailable("there is no claude command on this machine.") from exc
    except subprocess.TimeoutExpired as exc:
        raise unavailable(f"the model gave no answer within {seconds} seconds.") from exc
    finally:
        os.remove(system_file)
    try:
        answer = json.loads(out)
        answer = answer if isinstance(answer, dict) else {}
    except ValueError:
        answer = {}
    if code != 0 or answer.get("is_error") or not answer:
        raise unavailable(reason(answer, err))
    said = first_object(answer.get("result"))
    if said is None:
        raise unavailable("the model gave an answer that does not have the shape asked for.")
    usage = answer.get("usage") or {}
    return said, {"usd": float(answer.get("total_cost_usd") or 0), "seconds": round(time.time() - began, 1),
                  "tokens_in": sum(int(usage.get(k) or 0) for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")),
                  "tokens_out": int(usage.get("output_tokens") or 0)}
