#!/usr/bin/env python3
"""The bookkeeping around one task, in one call: what comes before the first task, and what comes between
the end of a task and the start of the next (S1, S2, S5, S6, S8, S9).

Usage (from the project's root; <I> is the issue's folder):
    python3 task_step.py begin  --issue-dir <I> [--auto]
    python3 task_step.py finish --issue-dir <I> --task <id> --message "<commit message>" [--auto]
                                  [--not-risky "<why>"] [--made <file> ...] [--leave <file> ...]

begin   finds the next open item of <specs>/todo.md (next_task.py) and records where it starts
        (stage_task.py start, in <checkpoint>/build-work-task.json). With --auto it first wants a tree with
        no change outside <specs> and <evidence>, and lists every open item in dependency order. Begun again after a stop, a
        task keeps what was recorded the first time ("resumed": true), so its half-done files stay its own.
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
             task and again by it mixes two works, and stops it. So does a new file the plan does not name and
             that is no test of one it names: `unplanned` lists them, and the command, which knows what it and its
             agents wrote, says with --made which ones are the task's (a file or a folder) and with --leave which
             stay out of the commit. A task, other than a set-up task, with nothing to commit but its tick does
             not end. `left_out` names every changed file that is not in the commit, with why;
          4. no file looks like a secret (secret_check.py);
          5. the tick, and one commit of those files and no other. The message is a conventional one; the
             line "Issue: #<n>" is added. When git refuses the commit, the tick is taken back;
          6. the job of every agent that worked on the task ends (handoff.py end_all): none is woken for the next one.
        A checkpoint ends only when <W>/bar.json and <W>/outside-checks.json are ok and newer than the last commit
        of the work.
        With --auto it then begins the next item, as `begin` does. Without it, it says how many are left.

<T> is <I>/context/build-work/task-<id>. <specs>, <evidence> and <checkpoint> are the issue's places (_shared/places.py). A checkpoint's id is checkpoint-<k>: only its tick is committed.

It prints one line of JSON: {"ok", "committed": {"commit", "files"}, "guard", "outside_plan": [...], "left_out": [...], "start_head",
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
import issue_id  # noqa: E402
import issue_name  # noqa: E402
import places  # noqa: E402
import rollback  # noqa: E402
import secret_check  # noqa: E402
import next_task  # noqa: E402
import stage_task  # noqa: E402
import tasks as tasklist  # noqa: E402

SUBJECT = re.compile(r"^(feat|fix|refactor|test|chore|docs|perf|build|ci|style)(\([^)]+\))?!?: \S.*$")
TRAILER = re.compile(r"(?im)^(co-authored-by|signed-off-by|generated)\b")


CHECKPOINT = ("bar.json", "outside-checks.json")  # the full tests, and the checks of the quality bar


class Stop(Exception):
    """Something the command stops on, in plain words, with what the answer holds beside them."""

    def __init__(self, plain, **more):
        super().__init__(plain)
        self.more = more


def read_json(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return {}


class Step:
    def __init__(self, issue_dir, auto, todo, plan):
        self.dir, self.auto = issue_dir.rstrip("/"), auto
        self.todo, self.plan = todo or tasklist.todo_of(issue_dir=self.dir), plan or tasklist.plan_of(issue_dir=self.dir)
        self.work = os.path.join(places.path("context", issue_dir=self.dir), "build-work")
        self.start_file = os.path.join(places.path("checkpoint", issue_dir=self.dir), "build-work-task.json")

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
        out["resumed"] = self.start_of(item["id"])
        began = read_json(self.start_file)
        out["dirty_at_start"] = sorted(began["dirty_at_start"])
        out.update(section=block["section"] if block else "", start_head=began["head"],
                   revert_flags=rollback.flag_lines(rollback.flags_in(block["files"])) if block else [])
        return out

    def start_of(self, task):
        """Record where a task starts. True when it was begun before and not ended: what was changed before it is
        then what was changed the first time, so its own half-done files never count as older work."""
        old = read_json(self.start_file)
        again = old.get("task") == task and bool(old.get("head")) and not old.get("ended")
        if again and old["head"] == stage_task.git(".", "rev-parse", "HEAD").strip():
            return True
        stage_task.cmd_start(argparse.Namespace(repo=".", out=self.start_file, task=task))
        if again:
            now = read_json(self.start_file)
            now["dirty_at_start"] = {p: f for p, f in old.get("dirty_at_start", {}).items() if p in now["dirty_at_start"]}
            self.write_start(now)
        return again

    def write_start(self, record):
        with open(self.start_file, "w", encoding="utf-8") as fh:
            json.dump(record, fh, indent=2)

    def checked(self):
        """What is missing of a checkpoint's own checks."""
        last = stage_task.git(".", "log", "-1", "--format=%ct", "HEAD", "--", ".", ":(exclude).garura").strip()
        for name in CHECKPOINT:
            path = os.path.join(self.work, name)
            if not read_json(path).get("ok"):
                raise Stop("the checkpoint's checks did not pass, or were not run (%s)" % name)
            if last and os.path.getmtime(path) + 1 < int(last):
                raise Stop("the checkpoint's checks are older than the last commit (%s); run them again" % name)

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

    def own_files(self, task, setup, made, leave):
        """(the files of the task's commit, what stays out of it, the ones the plan does not name)."""
        _, found = stage_task.cmd_files(argparse.Namespace(repo=".", start=self.start_file, plan=self.plan, task=task))
        left_out = [f for f in found["left_out"] if not f["path"].startswith(".garura/")]
        mixed = [f["path"] for f in left_out if "changed again" in f["why"]]
        if mixed:
            raise Stop("%s held changes before the task and was changed again by it; ask the person whose they are" % ", ".join(mixed))
        under = lambda p, named: any(p == n or p.startswith(n.rstrip("/") + "/") for n in named)  # noqa: E731
        tests = read_json(os.path.join(self.work, "task-%s" % task, "red.json")).get("test_files") or {}
        new = [p for p in found["unplanned"] if p not in tests]
        unknown = [p for p in new if not under(p, made) and not under(p, leave)]
        if unknown:
            raise Stop("these new files are not in the plan: %s. Say which ones this task made (--made) and which are somebody "
                       "else's (--leave)" % ", ".join(unknown), unplanned=unknown)
        left_out += [{"path": p, "why": "a new file this task did not make"} for p in new if under(p, leave)]
        files = [f for f in found["stage"] if f != self.todo and f not in [x["path"] for x in left_out]]
        if not files and not setup:
            raise Stop("task %s has nothing to commit but its tick%s" % (task, ". Left out: " + "; ".join(
                "%s (%s)" % (f["path"], f["why"]) for f in left_out) if left_out else ""))
        return files, left_out, found.get("outside_plan") or []

    def finish(self, task, message, not_risky=None, made=(), leave=()):
        began = read_json(self.start_file)
        if not began.get("head") or began.get("task", task) != task:
            raise Stop("task %s was never begun; run task_step.py begin" % task)
        subject = message.strip().splitlines()[0] if message.strip() else ""
        if not SUBJECT.match(subject) or TRAILER.search(message):
            raise Stop("the message must start with a conventional subject, such as feat(booking): book a visit, and hold no trailer")
        items = tasklist.parse_todo(tasklist.read(self.todo))["items"]
        item = next((i for i in items if i["id"] == task and not i["done"]), None)
        if item is None:
            raise Stop("%s holds no open item %s" % (self.todo, task))
        out = {"ok": True, "guard": None, "outside_plan": [], "left_out": []}
        files = [self.todo]
        if item["kind"] == "task":
            block = next((b for b in tasklist.parse_plan(tasklist.read(self.plan))["blocks"] if b["id"] == task), {})
            self.proof(task, block.get("setup"))
            out["not_risky"] = self.risky(task, block, not_risky)
            out["guard"] = self.guard(task, began["head"])
            own, out["left_out"], outside = self.own_files(task, block.get("setup"), made, leave)
            files = own + [self.todo]
            out["outside_plan"] = [p for p in outside if p in own]
        else:
            self.checked()
            out["left_out"] = [{"path": p, "why": "a checkpoint commits its tick alone"} for p in stage_task.changed(".")
                               if not p.startswith(".garura/")]
        out["committed"] = {"commit": self.commit(task, message, files), "files": files}
        self.write_start(dict(began, ended=True))
        self.end_jobs()
        return dict(self.begin(), **out) if self.auto else dict(out, open_left=len(tasklist.open_items(
            tasklist.parse_todo(tasklist.read(self.todo))["items"])))

    def end_jobs(self):
        """The task is committed, so the job of each agent that worked on it is finished: none is woken for the next task."""
        import handoff
        import run_check
        handoff.end_all(run_check.Run("build-work", self.dir))

    def commit(self, task, message, files):
        secret = secret_check.refusal(".", files)
        if secret:
            raise Stop(secret)
        before = tasklist.read(self.todo)
        tasklist.tick(self.todo, task)
        issue = os.path.basename(self.dir)
        message = message.strip()
        named = issue_name.line(issue)
        if named and not re.search(r"(?m)^%s\b" % re.escape(named), message):
            message += "\n\n" + named
        try:
            there = [f for f in files if os.path.lexists(f)]
            gone = stage_task.names_of(".", "--literal-pathspecs", "ls-files", "-z", "--", *files)  # a moved file's old name is out of the index already
            stage_task.git(".", "--literal-pathspecs", "add", "--", *sorted(set(there) | set(gone)))
            stage_task.git(".", "--literal-pathspecs", "commit", "-q", "-m", message, "--", *files)
        except stage_task.CannotRead as exc:
            with open(self.todo, "w", encoding="utf-8") as fh:
                fh.write(before)
            subprocess.run(["git", "--literal-pathspecs", "reset", "-q", "--"] + files, capture_output=True)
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
    p.add_argument("--made", nargs="+", action="extend", default=[])
    p.add_argument("--leave", nargs="+", action="extend", default=[])
    p.add_argument("--todo")
    p.add_argument("--plan")
    a = p.parse_args(argv)
    step = Step(a.issue_dir, a.auto, a.todo, a.plan)
    a.todo, a.plan = step.todo, step.plan
    try:
        if a.do == "finish":
            result = step.finish(str(a.task or ""), a.message, a.not_risky, a.made, a.leave)
        else:
            if a.auto:
                _, tree = stage_task.cmd_tree(argparse.Namespace(repo=".", allow=[places.path("specs", issue_dir=step.dir), places.path("evidence", issue_dir=step.dir)]))
                if not tree["ok"]:
                    raise Stop("these files hold changes nobody committed, and an auto run starts on a clean tree: %s. When they "
                               "are the half-done work of a task, /build-work alone finishes it" % ", ".join(tree["outside_allowed"]))
            result = step.begin()
            if a.auto:
                result["order"] = [dict(id=i, title=t) for i, t in ((i["id"], i["title"]) for i in tasklist.dependency_order(
                    tasklist.join(tasklist.parse_plan(tasklist.read(a.plan)), tasklist.parse_todo(tasklist.read(a.todo)))["items"])
                    if not i["done"])]
        code = 0
    except (Stop, tasklist.Problem) as exc:
        result, code = dict(getattr(exc, "more", {}), ok=False,
                            plain="Stopped, with nothing ticked or committed: %s." % str(exc).rstrip(".")), 1
    except (stage_task.CannotRead, depths.BadDepth, OSError, ValueError, KeyError) as exc:
        result, code = {"ok": False, "cannot_run": str(exc)}, 2
    print(json.dumps(result))
    return code


if __name__ == "__main__":
    sys.exit(main())
