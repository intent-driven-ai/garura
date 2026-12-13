#!/usr/bin/env python3
"""The bookkeeping around one task, in one call: what comes before the first task, and what comes between
the end of a task and the start of the next (S1, S2, S5, S6, S8, S9).

Usage (from the project's root; <I> is the issue's folder):
    python3 task_step.py begin  --issue-dir <I> [--auto]
    python3 task_step.py finish --issue-dir <I> --task <id> --message "<commit message>" [--auto]
                                  [--not-risky "<why>"]

begin   finds the next open item of tasks/todo.md (next_task.py) and records where it starts
        (stage_task.py start, in <I>/status/build-work-task.json). With --auto it first wants a tree with
        no change outside tasks/, and lists every open item in dependency order.
finish  ends the task that was begun, in this order, and stops at the first thing that is wrong with
        nothing ticked and nothing committed:
          1. the proof: <T>/red.json and <T>/green.json are ok, and, when one session wrote the tests and
             the code, the tests did not change between; with checks.quality-bar on every-task,
             <T>/outside.json is ok too (a set-up task and a checkpoint have none);
             A task whose words mark it as risky also needs the person's yes to its approach, when
             checks.doubt-check is on (doubt.py); --not-risky says why its words do not mean it;
          2. the floor guard reads what the task changed and keeps its answer in <T>/floor.json, unless
             checks.quality-guard is off: then `guard` is "off", and it stays owed;
          3. the files to stage: the task's own (stage_task.py files). A file that was changed before the
             task and again by it mixes two works, and stops it;
          4. the tick, and one commit of those files and no other. The message is a conventional one; the
             line "Issue: #<n>" is added. When git refuses the commit, the tick is taken back.
        With --auto it then begins the next item, as `begin` does. Without it, it says how many are left.

<T> is <I>/context/build-work/task-<id>. A checkpoint's id is checkpoint-<k>: only its tick is committed.

It prints one line of JSON: {"ok", "committed": {"commit", "files"}, "guard", "outside_plan": [...], "start_head",
"next": {"id", "kind", "title"}, "section": the plan's block of the next item, "risk_words", "revert_flags" (what a revert of its files would
leave behind, rollback.py), "setup",
"setup_checks", "open_left", "all_done", "plain"}. Exit 0 done, 1 something to stop on, 2 a file or git
cannot be read.

Python 3 with PyYAML.
"""
import argparse
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SHARED = os.path.join(HERE, "..", "..", "_shared")
sys.path.insert(0, SHARED)
sys.path.insert(0, HERE)
import depth as depths  # noqa: E402
import doubt  # noqa: E402
import rollback  # noqa: E402
import next_task  # noqa: E402
import stage_task  # noqa: E402
import tasks as tasklist  # noqa: E402

SUBJECT = re.compile(r"^(feat|fix|refactor|test|chore|docs|perf|build|ci|style)(\([^)]+\))?!?: \S.*$")
TRAILER = re.compile(r"(?im)^(co-authored-by|signed-off-by|generated)\b")


class Stop(Exception):
    """Something the command stops on, in plain words."""


def read_json(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return {}


class Step:
    def __init__(self, issue_dir, auto, todo, plan):
        self.dir, self.auto, self.todo, self.plan = issue_dir.rstrip("/"), auto, todo, plan
        self.work = os.path.join(self.dir, "context", "build-work")
        self.start_file = os.path.join(self.dir, "status", "build-work-task.json")

    def ask(self, command, **more):
        return next_task.COMMANDS[command][0](dict({"todo": self.todo, "plan": self.plan}, **more))

    def begin(self):
        found = self.ask("next")
        out = dict(found, ok=True)
        item = found["next"]
        if item is None:
            out["plain"] = "Every item is done." if found["all_done"] else "Nothing can start: %s waits on %s." % (
                found.get("blocked"), ", ".join(map(str, found.get("waits_on") or [])))
            return out
        plan = tasklist.parse_plan(tasklist.read(self.plan))
        block = next((b for b in plan["blocks"] if b["id"] == item["id"]), None)
        _, began = stage_task.cmd_start(argparse.Namespace(repo=".", out=self.start_file))
        out.update(section=block["section"] if block else "", start_head=began["head"],
                   revert_flags=rollback.flag_lines(rollback.flags_in(block["files"])) if block else [])
        return out

    def proof(self, task, setup):
        """What is missing of a task's red and green results."""
        if setup:
            return
        folder = os.path.join(self.work, "task-%s" % task)
        red, green = read_json(os.path.join(folder, "red.json")), read_json(os.path.join(folder, "green.json"))
        if not red.get("ok"):
            raise Stop("no failing test was seen for task %s before its code (red.json)" % task)
        if not green.get("ok"):
            raise Stop("the tests of task %s do not pass (green.json)" % task)
        if depths.value(self.decided(), "checks.test-writer", task) == "same" and not green.get("tests_unchanged"):
            raise Stop("a test of task %s changed after it was seen to fail, or green was checked without --since-red" % task)

        if depths.value(self.decided(), "checks.quality-bar", task) == "every-task" and \
                not read_json(os.path.join(folder, "outside.json")).get("ok"):
            raise Stop("the full quality bar did not pass for task %s (outside.json)" % task)

    def decided(self):
        path = os.path.join(self.work, "depth.json")
        return depths.load(path) if os.path.exists(path) else None

    def guard(self, task, head):
        if depths.now(self.decided(), "checks.quality-guard") == "off":
            return "off"
        out = os.path.join(self.work, "task-%s" % task, "floor.json")
        p = subprocess.run([sys.executable, os.path.join(SHARED, "floor_guard.py"), "--base", head, "--out", out],
                           capture_output=True, text=True)
        if p.returncode == 0:
            return "clean"
        found = read_json(out)
        raise Stop("the floor guard %s" % ("could not run, so the task is not clean: %s" % (found.get("cannot_run") or p.stderr[-200:])
                                           if p.returncode != 1 else "found a weakened quality bar: " + "; ".join(
                                               "%s, %s:%s %s" % (f["name"], f["file"], f["line"], f["text"]) for f in found["findings"])))

    def risky(self, task, block, why):
        """Stop when the task is risky and nobody said yes to its approach; else why its words do not mean it."""
        open_still = doubt.unanswered(self.work, depths.ask_words(block.get("section", "")), self.decided(), task, why)
        if open_still:
            raise Stop(open_still)
        return (why or "").strip() or None

    def finish(self, task, message, not_risky=None):
        began = read_json(self.start_file)
        if not began.get("head"):
            raise Stop("task %s was never begun; run task_step.py begin" % task)
        subject = message.strip().splitlines()[0] if message.strip() else ""
        if not SUBJECT.match(subject) or TRAILER.search(message):
            raise Stop("the message must start with a conventional subject, such as feat(booking): book a visit, and hold no trailer")
        items = tasklist.parse_todo(tasklist.read(self.todo))["items"]
        item = next((i for i in items if i["id"] == task and not i["done"]), None)
        if item is None:
            raise Stop("%s holds no open item %s" % (self.todo, task))
        out = {"ok": True, "guard": None, "outside_plan": []}
        files = [self.todo]
        if item["kind"] == "task":
            block = next((b for b in tasklist.parse_plan(tasklist.read(self.plan))["blocks"] if b["id"] == task), {})
            self.proof(task, block.get("setup"))
            out["not_risky"] = self.risky(task, block, not_risky)
            out["guard"] = self.guard(task, began["head"])
            _, found = stage_task.cmd_files(argparse.Namespace(repo=".", start=self.start_file, plan=self.plan, task=task))
            mixed = [f["path"] for f in found["left_out"] if "changed again" in f["why"]]
            if mixed:
                raise Stop("%s held changes before the task and was changed again by it; ask the person whose they are" % ", ".join(mixed))
            files = [f for f in found["stage"] if f != self.todo] + [self.todo]
            out["outside_plan"] = found.get("outside_plan") or []
        out["committed"] = {"commit": self.commit(task, message, files), "files": files}
        return dict(self.begin(), **out) if self.auto else dict(out, open_left=len(tasklist.open_items(
            tasklist.parse_todo(tasklist.read(self.todo))["items"])))

    def commit(self, task, message, files):
        before = tasklist.read(self.todo)
        tasklist.tick(self.todo, task)
        issue = os.path.basename(self.dir)
        message = message.strip()
        if issue.isdigit() and not re.search(r"(?m)^Issue: #%s\b" % issue, message):
            message += "\n\nIssue: #%s" % issue
        try:
            stage_task.git(".", "add", "--", *files)
            stage_task.git(".", "commit", "-q", "-m", message, "--", *files)
        except stage_task.CannotRead as exc:
            with open(self.todo, "w", encoding="utf-8") as fh:
                fh.write(before)
            subprocess.run(["git", "reset", "-q", "--"] + files, capture_output=True)
            raise Stop("git refused the commit, so nothing was ticked: %s" % exc) from exc
        return stage_task.git(".", "rev-parse", "--short", "HEAD").strip()


def main(argv=None):
    p = argparse.ArgumentParser(description="Begin a task, or finish it and begin the next.")
    p.add_argument("do", choices=("begin", "finish"))
    p.add_argument("--issue-dir", required=True)
    p.add_argument("--auto", action="store_true")
    p.add_argument("--task")
    p.add_argument("--message", default="")
    p.add_argument("--not-risky")
    p.add_argument("--todo", default=tasklist.TODO)
    p.add_argument("--plan", default=tasklist.PLAN)
    a = p.parse_args(argv)
    step = Step(a.issue_dir, a.auto, a.todo, a.plan)
    try:
        if a.do == "finish":
            result = step.finish(str(a.task or ""), a.message, a.not_risky)
        else:
            if a.auto:
                _, tree = stage_task.cmd_tree(argparse.Namespace(repo=".", allow=["tasks/", step.dir + "/runs/"]))
                if not tree["ok"]:
                    raise Stop("these files hold changes nobody committed, and an auto run starts on a clean tree: %s"
                               % ", ".join(tree["outside_allowed"]))
            result = step.begin()
            if a.auto:
                result["order"] = [dict(id=i, title=t) for i, t in ((i["id"], i["title"]) for i in tasklist.dependency_order(
                    tasklist.join(tasklist.parse_plan(tasklist.read(a.plan)), tasklist.parse_todo(tasklist.read(a.todo)))["items"])
                    if not i["done"])]
        code = 0
    except (Stop, tasklist.Problem) as exc:
        result, code = {"ok": False, "plain": "Stopped, with nothing ticked or committed: %s." % str(exc).rstrip(".")}, 1
    except (stage_task.CannotRead, depths.BadDepth, OSError, ValueError, KeyError) as exc:
        result, code = {"ok": False, "cannot_run": str(exc)}, 2
    print(json.dumps(result))
    return code


if __name__ == "__main__":
    sys.exit(main())
