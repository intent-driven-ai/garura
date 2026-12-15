#!/usr/bin/env python3
"""The practice pages of one run: copied once, at its start, so every skill and agent reads the copies.

Only the context-gatherer agent and these scripts use the context tool (ADR 039, section 3). The pages
a command needs are in its reference/run.yaml, under `context`, and their copies are in <W>/pages/,
under the same path they have in context. <W>/gather.json, which the tool writes, says where each copy
came from, who it is for and why it was chosen.

Usage (from the project's root; <I> is the issue's folder):
    python3 gather.py brief --command <name> --issue-dir <I>
    python3 gather.py add   --command <name> --issue-dir <I> --page <path> [--page ...] --why "<one line>"
    python3 gather.py must  --command <name> --issue-dir <I>

must    copies every must page of the command that applies to this run. run_check.py start does it for
        every run, so no must page depends on an agent.
brief   writes the gatherer's brief (agent_brief.py, job `gather`): the work, the depth, what is there
        already and what it may choose from. It prints the one sentence to start the agent with. No command
        calls it: run_check.py start prints that sentence as `gather`, or, when the work is written later,
        the script that writes it does.
add     copies pages the gatherer chose. A page the command's `may` list does not name is refused,
        and so is one more than a shelf's `at_most`.

It prints one line of JSON. Exit 0 done; 1 when a must page is in no tier of context, or an add was
refused, with "plain" to say to the person; 2 when the manifest or the context tool cannot be read.

The `context` block of reference/run.yaml
-----------------------------------------
    context:
      work: [<product>, "<W>/input"]     what says what the work is; the gatherer reads what is there
      must:
        - {page: standards/rules/test-first.md, for: [author-failing-tests, test-engineer], why: ...}
        - {page: ..., for: [...], why: ..., when: {setting: checks.test-writer, is: separate}}
      may:
        - {page: knowledge/review/observability.md, for: [code-reviewer], when: the change adds an endpoint}
        - {shelf: knowledge/technology/, at_most: 2, for: [author-tech-design], when: it fits the stack,
           unless: {setting: checks.hidden-tests, is: "off"}}
`for` names every skill, agent or command that reads the page. `when` and `unless` of a must page are
conditions a script can check: {setting, is} or {file: <glob>}. A setting is
one of depth.py (checks.fresh-review) or a stop (human.<command>). `when` of a may page is
plain words, which the gatherer judges by the work; its `unless` is a condition a script checks, and a page it
rules out is never offered. A command that reads no page has `context: {must: [], may: []}`. One with no may page
starts no gatherer: there is nothing to choose.

Python 3 with PyYAML.
"""
import argparse
import glob
import hashlib
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import depth as depths  # noqa: E402

TOOL = os.path.join(".garura", "core", "tools", "context", "context.py")
GATHERER = "context-gatherer"
JOB = "gather"
AT_MOST = 2  # pages of one shelf, when the manifest names no number: every page costs reading
# a call of the context tool, or of `add` or `none`, in a shell command: only the gatherer makes one
CALLS = re.compile(r"(?:tools/context/)?\bcontext\.py[\"']?\s+(?:health|find|search|read|gather|propose|updates|decide|apply|"
                   r"cite|citations)\b|=\s*[\"']?\S*tools/context/context\.py|\bgather\.py[\"']?\s+(?:add|none)\b")


class BadGather(Exception):
    pass


class NoWorkYet(BadGather):
    """Nothing says yet what the work is, so no page can be chosen for it."""


# --- the block of the manifest -------------------------------------------------------------------

def as_list(value):
    return value if isinstance(value, list) else [value] if value else []


def block_of(manifest):
    block = manifest.get("context") if isinstance(manifest, dict) else None
    block = block if isinstance(block, dict) else {}
    return {"work": as_list(block.get("work")), "must": as_list(block.get("must")), "may": as_list(block.get("may"))}


def needs_gatherer(manifest):
    """Is there a page to choose? The must pages are copied by the script, so with no may page no gatherer starts."""
    return bool(block_of(manifest)["may"])


def block_problems(manifest):
    """What is wrong with a manifest's context block, in plain words."""
    block = manifest.get("context") if isinstance(manifest, dict) else None
    if block is None:
        return []
    if not isinstance(block, dict) or not {"must", "may"} <= set(block) or set(block) - {"work", "must", "may"}:
        return ["its context block needs must and may, with work beside them, and nothing else"]
    out = []
    for kind in ("must", "may"):
        for entry in as_list(block[kind]):
            entry = entry if isinstance(entry, dict) else {}
            name = entry.get("page") or entry.get("shelf")
            known = {"page", "for", "why", "when", "unless"} if kind == "must" else {"page", "shelf", "for", "when", "unless", "at_most"}
            if not name or not entry.get("for") or set(entry) - known:
                out.append("a %s entry of its context block needs a page and who it is for, and knows only %s" % (
                    kind, ", ".join(sorted(known))))
            elif kind == "must" and not entry.get("why"):
                out.append("the must page %s says no why" % name)
            elif kind == "may" and not isinstance(entry.get("when"), str):
                out.append("the may page %s does not say, in words, when it is needed" % name)
    if (block["must"] or block["may"]) and not block.get("work"):
        out.append("its context block does not say what tells the gatherer what the work is (work)")
    return out


# --- what applies to this run --------------------------------------------------------------------

def same(found, wanted):
    say = lambda v: ("on" if v else "off") if isinstance(v, bool) else str(v).strip().lower()  # noqa: E731
    return any(say(found) == say(w) for w in (wanted if isinstance(wanted, list) else [wanted]))


def holds(run, cond):
    if isinstance(cond, list):
        return all(holds(run, c) for c in cond)
    if "setting" in cond:
        return same(setting_of(run, cond["setting"]), cond["is"])
    if "file" in cond:
        return bool(glob.glob(os.path.join(run.root, run.fill(cond["file"])), recursive=True))
    raise BadGather("the condition %s is none a script can check: use setting or file" % json.dumps(cond))


def decision_of(run):
    """What depth.py decided for the run, or None."""
    path = os.path.join(run.root, run.work, "depth.json")
    return depths.load(path) if os.path.exists(path) else None


def setting_of(run, name):
    """A person's stop (human.<command>), or the most any part of the run needs of a setting."""
    if name.startswith("human."):
        return run.setting(name.replace("human.", "", 1))
    return depths.now(decision_of(run), name)


def must_of(run, block=None):
    """The must pages that apply to this run now."""
    out = []
    for entry in (block or block_of(run.manifest()))["must"]:
        if entry.get("when") and not holds(run, entry["when"]):
            continue
        if any(holds(run, c) for c in as_list(entry.get("unless"))):
            continue
        out.append(entry)
    return out


def may_of(run, block=None):
    """The may entries the gatherer can choose from in this run."""
    return [e for e in (block or block_of(run.manifest()))["may"] if not any(holds(run, c) for c in as_list(e.get("unless")))]


# --- the list the tool keeps ---------------------------------------------------------------------

def list_file(work):
    return os.path.join(work, "gather.json")


def read_list(work, root="."):
    """The run's gather.json, or None when it is not there or cannot be read."""
    try:
        with open(os.path.join(root, list_file(work)), encoding="utf-8") as fh:
            data = json.load(fh)
        return data if isinstance(data["pages"], list) and isinstance(data["missing"], list) else None
    except (OSError, ValueError, KeyError, TypeError):
        return None


def shipped_note(pages):
    """One line when pages came with the install, because Phoenix context could not give them; else None."""
    found = [p["version"] for p in pages if str(p.get("version") or "").startswith("shipped-")]
    return "%d of the pages came with this install (%s): the global context cannot be reached, or lacks them." % (
        len(found), ", ".join(dict.fromkeys(found))) if found else None


def copy_of(work, page):
    return os.path.join(work, "pages", page)


def pages_for(work, reader, root="."):
    """[(path of the copy, why)] of the pages gathered for one skill or agent."""
    return [(copy_of(work, p["page"]), p["why"]) for p in (read_list(work, root) or {"pages": []})["pages"] if reader in p["for"]]


# --- the context tool ----------------------------------------------------------------------------

def ask(root, command, request):
    """One answer of the installed context tool."""
    if not os.path.isfile(os.path.join(root, TOOL)):
        raise BadGather("the context tool is not at %s; install Garura here again" % TOOL)
    run = subprocess.run([sys.executable, TOOL, command, "--request", json.dumps(request)], capture_output=True, text=True,
                         cwd=root)
    try:
        answer = json.loads(run.stdout.splitlines()[-1])
    except (ValueError, IndexError) as exc:
        raise BadGather("the context tool gave no answer: %s" % (run.stderr.strip().splitlines() or ["nothing said why"])[-1]) from exc
    if not answer.get("ok"):
        raise BadGather("the context tool could not %s: %s" % (command, answer["error"]["message"]))
    return answer


def issue_of(run):
    name = os.path.basename(run.dir)
    return int(name) if name.isdigit() else None


def copy_pages(run, asked, fresh=False):
    request = {"for_command": run.command, "pages": asked, "fresh": fresh}
    if issue_of(run) is not None:
        request["issue"] = issue_of(run)
    answer = ask(run.root, "gather", request)
    if read_list(run.work, run.root) is None:
        raise BadGather("the context tool wrote its pages somewhere else than %s; its setting for the issues' folder is wrong" % run.work)
    return answer


def gather_must(run, fresh=False):
    """Copy every must page that applies. {"ok", "pages", "missing", "plain"}"""
    asked = [{"page": e["page"], "for": as_list(e["for"]), "why": e["why"], "must": True} for e in must_of(run)]
    if not asked:
        old = os.path.join(run.root, list_file(run.work))
        if fresh and os.path.exists(old):
            os.remove(old)  # the pages of an earlier run are not this one's
        return {"ok": True, "pages": 0, "missing": []}
    answer = copy_pages(run, asked, fresh)
    out = {"ok": answer["complete"], "pages": len(answer["pages"]), "missing": [m["page"] for m in answer["missing"]],
           "note": shipped_note(answer["pages"])}
    if answer["missing"]:
        out["plain"] = ("/%s stops here. It must have %s, and no tier of the context holds %s. Put the page into this project's "
                        "context, under the same path (the folder core/context inside .garura), or into the global context, and run the "
                        "command again." % (
                            run.command, " and ".join("%s (%s)" % (m["page"], m["why"]) for m in answer["missing"]),
                            "it" if len(answer["missing"]) == 1 else "them"))
    return out


# --- the gatherer --------------------------------------------------------------------------------

def of_list(page, entry):
    return page == entry.get("page") or bool(entry.get("shelf")) and page.startswith(entry["shelf"].rstrip("/") + "/") \
        and not os.path.basename(page).startswith("_")


def add(run, pages, why):
    """Copy the pages the gatherer chose, when the command's may list has them."""
    may, refused, asked = may_of(run), [], []
    there = {p["page"]: p for p in (read_list(run.work, run.root) or {"pages": []})["pages"]}
    if not (why or "").strip() or "\n" in why.strip():
        return {"ok": False, "plain": "Say why the work needs the page, in one line."}
    for page in dict.fromkeys(pages):
        mine = [e for e in may if of_list(page, e)]
        if not mine:
            refused.append("%s is not on the list of pages /%s may have" % (page, run.command))
            continue
        for e in (e for e in mine if e.get("shelf")):
            most = e.get("at_most", AT_MOST)
            have = {p for p in list(there) + [a["page"] for a in asked] if of_list(p, e)
                    and not there.get(p, {}).get("must")} - {page}
            if len(have) >= most:
                refused.append("%s would be more than %d of %s; keep the ones that fit the work best" % (page, most, e["shelf"]))
                break
        else:
            asked.append({"page": page, "for": sorted({r for e in mine for r in as_list(e["for"])}), "why": why.strip()})
    if refused:
        return {"ok": False, "refused": refused, "plain": "Nothing was copied: %s." % "; ".join(refused)}
    answer = copy_pages(run, asked)
    out = {"ok": not answer["missing"], "copied": [copy_of(run.work, p["page"]) for p in answer["pages"]], "missing": [m["page"] for m in answer["missing"]]}
    if answer["missing"]:
        out["plain"] = "No tier of the context holds %s; use a path that find or search gave." % ", ".join(out["missing"])
    return out


def none_more(run, why):
    """Keep the gatherer's decision that the work needs no page beyond the ones it must have. A choice
    of nothing is still a choice: without it, nobody can tell it from a gatherer that never looked."""
    if not (why or "").strip() or "\n" in why.strip():
        return {"ok": False, "plain": "Say why the work needs no other page, in one line."}
    path = os.path.join(run.root, list_file(run.work))
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except FileNotFoundError:
        data = {"issue": issue_of(run), "for_command": run.command, "pages": [], "missing": []}
    data["nothing_more"] = why.strip()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
    return {"ok": True, "nothing_more": why.strip()}


def words_for_gatherer(run, block):
    there = (read_list(run.work, run.root) or {"pages": []})["pages"]
    issue = "--issue %s " % issue_of(run) if issue_of(run) is not None else ""
    decided = decision_of(run)
    lines = ["Choose the practice pages this run of /%s needs beside the ones it must have. The depth is %s." % (
        run.command, decided["depth"] if decided else "standard"), "",
        "There already, copied by the script; leave them: " + (", ".join(p["page"] for p in there) or "none") + ".", "",
        "You may choose from these, each only when its condition holds for this work:", ""]
    may = may_of(run, block)
    for e in may:
        name = "the page `%s`" % e["page"] if e.get("page") else "the shelf `%s`, at most %d of its pages" % (
            e["shelf"], e.get("at_most", AT_MOST))
        lines.append("- %s, for %s: %s" % (name, " and ".join(as_list(e["for"])), e["when"]))
    if not may:
        lines.append("- none: every page of this command is there. Say so with `none` and stop.")
    lines += ["", "Look and gather with these, and no other way:", "", "```",
              "python3 %s find %s--glob \"<shelf>/*.md\"" % (TOOL, issue),
              "python3 %s search %s--pattern \"<words of the work>\" --ignore-case --glob \"<shelf>/*.md\"" % (TOOL, issue),
              "python3 %s add --command %s --issue-dir %s --page <path> --why \"<one line>\"" % (
                  os.path.relpath(os.path.join(HERE, "gather.py"), os.path.realpath(run.root)) if HERE.startswith(os.path.realpath(run.root) + os.sep)
                  else ".claude/skills/_shared/gather.py", run.command, run.dir), "```", "",
              "When the work needs none of them, run the last command with `none` in place of `add` and no `--page`: "
              "`--why` says in one line why not. End with one of the two, so the run shows that you chose."]
    return "\n".join(lines)


def brief(run):
    """The brief the gatherer starts from, written by agent_brief.py."""
    import agent_brief
    block = block_of(run.manifest())
    if not needs_gatherer(run.manifest()):
        return {"ok": True, "brief": None, "prompt": None, "plain": "/%s reads no practice page, so no gatherer starts." % run.command}
    if read_list(run.work, run.root) is None and must_of(run, block):
        raise BadGather("the must pages are not there; run run_check.py start first")
    work = work_of(run, block)
    said = words_for_gatherer(run, block)
    there = standing_brief(run, work, said)
    if there:
        return {"ok": True, "brief": there, "prompt": "Read %s and do what it says." % there, **({"effort": agent_brief.own_effort(GATHERER)} if agent_brief.own_effort(GATHERER) else {})}
    argv = argparse.Namespace(agent=GATHERER, job=JOB, run=run.work, input=["what the work is=" + w for w in work], text=None,
                              say=[said], plain=None, task=None, plan=None, base=None,
                              limits=agent_brief.LIMITS, manifest=run.manifest_file)
    return agent_brief.write_brief(argv, run.root)


def work_of(run, block):
    """What says what the work is, as it stands for this run. What the command writes just before it starts
    (`before` in its manifest) counts from the end of the run before; what it writes later has to be
    there first, so the gatherer is never started on half of the work."""
    before, began = as_list(run.manifest().get("before")), run.data.get("started") or 0
    out, missing, first = [], [], []
    for w in block["work"]:
        path = os.path.join(run.root, run.fill(w))
        since = (run.data.get("since", 0) if w in before else began) if w.startswith("<W>") else 0
        there = os.path.exists(path) and max([os.path.getmtime(path)] + [os.path.getmtime(f) for f in glob.glob(path + "/*")]) + 1 >= since
        (out if there else missing).append(run.fill(w))
        if w in before:
            first.append(there)
    if not out or first and not any(first) or any(w.startswith("<W>") and w not in before and run.fill(w) in missing for w in block["work"]):
        raise NoWorkYet("nothing says what the work is yet; not there for this run: %s" % ", ".join(missing))
    return out


def standing_brief(run, work, said):
    """The gatherer's brief this run already wrote for the same work, so asking twice starts one agent."""
    import agent_brief
    for path in sorted(glob.glob(os.path.join(run.root, agent_brief.folder_of(run.work), GATHERER + "-*.md")), reverse=True):
        if os.path.getmtime(path) + 1 < (run.data.get("started") or 0):
            continue
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        label = agent_brief.read_brief(path, root=run.root)
        if not label["problems"] and [i["path"] for i in label.get("inputs") or []] == work and said in text:
            return os.path.relpath(path, run.root)
    return None


def prompt_for(command, issue_dir, root="."):
    """For a script that has just written what the work is: the sentence to start the gatherer with, when
    a run of the command is open and it has a page to choose; else None."""
    import agent_brief
    import run_check
    try:
        run = run_check.Run(command, issue_dir, root)
        return run_check.gatherer(run)["prompt"] if run.data.get("started") else None
    except (BadGather, run_check.BadManifest, agent_brief.BadLimits, depths.BadDepth, OSError):
        return None


# --- what the run did with the pages -------------------------------------------------------------

def standing(run, since=0.0):
    """What is wrong with the run's pages, in plain words: [] when every must page that applies is
    there, from this run and unchanged."""
    path, data = os.path.join(run.root, list_file(run.work)), read_list(run.work, run.root)
    if data is None and not os.path.exists(path) and not must_of(run):
        return []  # nothing had to be gathered; the gatherer's own step asks for the list when it applies
    if data is None or os.path.getmtime(path) < since:
        return ["%s, the list of the pages gathered for this run; run run_check.py start again" % list_file(run.work)]
    out, there = [], {p["page"]: p for p in data["pages"]}
    for entry in must_of(run):
        page = entry["page"]
        if page not in there:
            out.append("the page %s, which %s must have; run run_check.py start again" % (page, " and ".join(as_list(entry["for"]))))
    for page, p in there.items():
        try:
            with open(os.path.join(run.root, copy_of(run.work, page)), encoding="utf-8", newline="") as fh:
                text = fh.read()
        except OSError:
            text = None
        if text is None or fingerprint(text) != p["fingerprint"]:
            out.append("the copy of %s as it was gathered; it is %s" % (page, "gone" if text is None else "changed"))
    return out


def marks_of(path):
    """The five longest lines of a page: words that are in no other file, so whoever was shown two of
    them was shown the page."""
    try:
        with open(path, encoding="utf-8") as fh:
            lines = {line.strip() for line in fh}
    except OSError:
        return []
    return sorted((l for l in lines if len(l) > 30), key=lambda l: (-len(l), l))[:5]


def opened_by(run, readers):
    """{page: [who read it]} from [(name, its opened paths, the texts it was shown)]. A page counts as
    read when its path was opened or its words were shown, because `cat $W/pages/*.md` names no path. A
    name that was only listed was not read."""
    data = read_list(run.work, run.root) or {"pages": []}
    out = {p["page"]: [] for p in data["pages"]}
    copies = {p: os.path.realpath(os.path.join(run.root, copy_of(run.work, p))) for p in out}
    by_path, marks = {c: p for p, c in copies.items()}, {p: marks_of(c) for p, c in copies.items()}
    for name, opened, shown in readers:
        read = {by_path.get(os.path.realpath(os.path.join(cwd or run.root, os.path.expanduser(path))))
                for path, cwd, _tool, listed in opened if not listed}
        words = "\n".join(shown)
        read |= {p for p, m in marks.items() if m and sum(l in words for l in m) >= min(2, len(m))}
        for page in out:
            if page in read and name not in out[page]:
                out[page].append(name)
    return out


def fingerprint(text):
    return "sha256:" + hashlib.sha256(text.encode("utf-8")).hexdigest()


def record_rests(run):
    """Record, through the tool's cite, each decision a skill or an agent said rests on a page. They
    are in <W>/rests-on/<who>.json: [{"question", "answer", "page", "lines": "12-14"}, ...].
    Returns ([each decision recorded in this run, in a line], [what could not be])."""
    done, problems = run.data.setdefault("cited", {}), []
    if issue_of(run) is None:  # a decision record belongs to an issue, and this run has none yet
        kept = glob.glob(os.path.join(run.root, run.work, "rests-on", "*.json"))
        return [], ["the run has no issue yet, so what its decisions rest on stays in %s/rests-on/" % run.work] if kept else []
    there = {p["page"]: p for p in (read_list(run.work, run.root) or {"pages": []})["pages"]}
    for path in sorted(glob.glob(os.path.join(run.root, run.work, "rests-on", "*.json"))):
        who = os.path.splitext(os.path.basename(path))[0]
        try:
            with open(path, encoding="utf-8") as fh:
                rows = json.load(fh)
            rows = rows.get("rests_on") if isinstance(rows, dict) else rows
            assert isinstance(rows, list)
        except (OSError, ValueError, AssertionError):
            problems.append("%s is not a list of decisions" % os.path.basename(path))
            continue
        for row in rows:
            key = fingerprint(who + json.dumps(row, sort_keys=True))
            if key in done:
                continue
            try:
                cite(run, who, row, there)
                done[key] = "%s %s (%s, %s, lines %s)" % (row["question"], row["answer"], who, row["page"], row["lines"])
            except (BadGather, KeyError, TypeError, ValueError, OSError) as exc:
                problems.append("%s: %s" % (who, exc))
    return list(done.values()), problems


def cite(run, who, row, there):
    entry = there.get(row["page"])
    if entry is None:
        raise BadGather("%s was not gathered for this run" % row["page"])
    start, _, end = str(row["lines"]).partition("-")
    start, end = int(start), int(end or start)
    with open(os.path.join(run.root, copy_of(run.work, row["page"])), encoding="utf-8", newline="") as fh:
        lines = fh.read().split("\n")
    if not 1 <= start <= end <= len(lines):
        raise BadGather("%s has no lines %s" % (row["page"], row["lines"]))
    said = "\n".join(lines[start - 1:end])
    ask(run.root, "cite", {"issue": issue_of(run), "play": "/" + run.command, "question": row["question"], "answer": row["answer"],
                           "decided_by": who, "trace": [{"asked": row["question"], "found": row["answer"], "source": {
                               "tier": entry["tier"], "path": entry["path"], "start": start, "end": end, "fingerprint": fingerprint(said)}}]})


def main(argv=None):
    import agent_brief
    import run_check
    p = argparse.ArgumentParser(description="Gather the practice pages of one run.")
    p.add_argument("do", choices=("must", "brief", "add", "none"))
    p.add_argument("--command", required=True)
    p.add_argument("--issue-dir", required=True)
    p.add_argument("--page", action="append", default=[])
    p.add_argument("--why")
    p.add_argument("--manifest")
    a = p.parse_args(argv)
    run = run_check.Run(a.command, a.issue_dir, manifest=a.manifest)
    try:
        out = gather_must(run) if a.do == "must" else brief(run) if a.do == "brief" \
            else none_more(run, a.why) if a.do == "none" else add(run, a.page, a.why)
    except (BadGather, run_check.BadManifest, agent_brief.BadLimits, depths.BadDepth, OSError) as exc:
        print(json.dumps({"ok": False, "cannot_run": str(exc)}))
        return 2
    print(json.dumps(out))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
