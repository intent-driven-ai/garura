#!/usr/bin/env python3
"""Run test files apart, adding one more at a time only while the machine has room.

It starts one file. Every STEP seconds it reads the 1-minute load and the free memory, and starts one more file only
while the load is under LOAD_SHARE of the cores and at least MIN_FREE percent of the memory is free. It never stops a
running file to make room. Where the load or the free memory cannot be read (Windows, a system with no load average),
it runs the files one at a time and says so.

A file that fails while another file runs beside it is run again alone when the others are done: when it passes alone
it counts as passed and is listed under "fails only beside others"; when it fails alone it is a real failure.

The commands use it through run_files(), where the technical design says `Test files run apart: yes` and the test
command takes paths (pick_tests.run_apart decides). From the command line, for a folder of Python test scripts:

    python3 ramp_tests.py [--command python3] [--repo .] [--log FILE] [--timeout 900] [--find core installer] [file ...]

With no file it finds every test_*.py under the --find folders (core and installer by default), leaving out
node_modules and fixtures. It prints a line each time a file starts, holds or ends, the output of each real failure,
and one last line. Exit 0 when every file passed, 1 when one failed.

Python 3, standard library only.
"""
import argparse
import os
import re
import shlex
import subprocess
import sys
import tempfile
import time

LOAD_SHARE = 0.70  # start another file only while the 1-minute load is under 70% of the cores
MIN_FREE = 30      # ... and at least 30% of the memory is free
STEP = 5           # seconds between two looks at the machine
POLL = 0.2         # seconds between two looks at the running files
SKIP = ("node_modules", "fixtures", ".git", ".garura")


def load_now():
    """The 1-minute load average, or None where the system does not give one."""
    try:
        return os.getloadavg()[0]
    except (AttributeError, OSError):
        return None


def free_now():
    """The percentage of memory free: Linux /proc/meminfo, macOS memory_pressure; None where neither can be read."""
    try:
        with open("/proc/meminfo", encoding="utf-8") as fh:
            info = dict(re.findall(r"^(\w+):\s+(\d+)", fh.read(), re.M))
        if "MemAvailable" in info and int(info.get("MemTotal", 0)):
            return int(100 * int(info["MemAvailable"]) / int(info["MemTotal"]))
    except OSError:
        pass
    try:
        said = subprocess.run(["memory_pressure"], capture_output=True, text=True, timeout=10).stdout
    except (OSError, subprocess.SubprocessError):
        return None
    m = re.search(r"free percentage:\s*(\d+)", said)
    return int(m.group(1)) if m else None


def cores_now():
    return os.cpu_count() or 1


def with_path(command, path):
    """The test command held to one file, the way pick_tests.with_paths appends paths."""
    sep = " -- " if re.match(r"^(npm|pnpm|yarn)\b", command) and " -- " not in command else " "
    return "%s%s%s" % (command, sep, shlex.quote(path))


class _Running(object):
    def __init__(self, entry, command, cwd, clock):
        self.entry, self.started = entry, clock()
        self.out = tempfile.TemporaryFile(mode="w+", encoding="utf-8", errors="replace")
        self.proc = subprocess.Popen(command, shell=True, cwd=cwd, stdout=self.out, stderr=subprocess.STDOUT)

    def finish(self, code, clock, note=""):
        self.out.seek(0)
        self.entry.update(exit=code, output=self.out.read() + note, seconds=round(clock() - self.started, 1))
        self.out.close()


def _run_one(entry, command, cwd, timeout, clock, sleep):
    """Run one file alone, to the end."""
    r = _Running(entry, command, cwd, clock)
    while r.proc.poll() is None:
        if clock() - r.started > timeout:
            r.proc.kill()
            r.proc.wait()
            return r.finish(None, clock, "\n[timed out after %ss]" % timeout)
        sleep(POLL)
    r.finish(r.proc.returncode, clock)


def run_files(files, command_for, cwd=".", timeout=900, load=None, free=None, cores=None,
              clock=time.monotonic, sleep=time.sleep, say=None, step=None):
    """Run each file with command_for(file) (a shell command), adding files while the machine has room.

    Returns {"files": [{"file", "exit", "output", "seconds", "beside", "alone"}], "most": the most files that ran at once,
    "seconds", "one_at_a_time": why the files ran one at a time, or None, "only_beside": the files that failed beside
    others and passed alone, "failed": the files that failed (alone, when they were run again), "plain": one line}.
    exit is None when the file ran past the timeout. The machine's readers default to load_now, free_now and cores_now,
    looked up when it is called, so a test can put fakes in their place."""
    say = say or (lambda line: None)
    load, free, cores, step = load or load_now, free or free_now, cores or cores_now, STEP if step is None else step
    t0 = clock()
    queue = [{"file": f, "exit": None, "output": "", "seconds": 0, "beside": False, "alone": False} for f in files]
    entries, running, most, last_look = list(queue), [], 0, None
    blind = load() is None or free() is None
    why = "this machine does not say its load or free memory" if blind else None
    if blind:
        say("one at a time: %s" % why)
    while queue or running:
        for r in list(running):
            code = r.proc.poll()
            if code is None and clock() - r.started > timeout:
                r.proc.kill()
                r.proc.wait()
                r.finish(None, clock, "\n[timed out after %ss]" % timeout)
            elif code is not None:
                r.finish(code, clock)
            else:
                continue
            running.remove(r)
            say("%s %.0fs %s" % ("ok" if r.entry["exit"] == 0 else "FAILED", r.entry["seconds"], r.entry["file"]))
        if queue:
            start = not running
            if running and not blind and (last_look is None or clock() - last_look >= step):
                last_look = clock()
                now_load, now_free = load(), free()
                room = (now_load is not None and now_free is not None
                        and now_load < LOAD_SHARE * cores() and now_free >= MIN_FREE)
                start = room
                if not room:
                    say("hold (%d running, load %s, free %s%%)" % (len(running), now_load, now_free))
            if start:
                entry = queue.pop(0)
                if running:
                    entry["beside"] = True
                    for r in running:
                        r.entry["beside"] = True
                running.append(_Running(entry, command_for(entry["file"]), cwd, clock))
                last_look = clock()
                most = max(most, len(running))
                say("start (%d running) %s" % (len(running), entry["file"]))
                continue
        sleep(POLL)
    only_beside = []
    for e in entries:
        if e["exit"] != 0 and e["beside"]:
            say("again alone %s" % e["file"])
            e["alone"] = True
            _run_one(e, command_for(e["file"]), cwd, timeout, clock, sleep)
            if e["exit"] == 0:
                only_beside.append(e["file"])
    out = {"files": entries, "most": most, "seconds": round(clock() - t0, 1), "one_at_a_time": why,
           "only_beside": only_beside, "failed": [e["file"] for e in entries if e["exit"] != 0]}
    out["plain"] = plain(out)
    return out


def plain(out):
    """'9 files, run up to 4 at a time while the machine had room, in 48s.'"""
    n = len(out["files"])
    if out["one_at_a_time"]:
        how = "run one at a time: %s" % out["one_at_a_time"]
    elif out["most"] > 1:
        how = "run up to %d at a time while the machine had room" % out["most"]
    else:
        how = "run one at a time: the machine had no room for more"
    text = "%d files, %s, in %.0fs." % (n, how, out["seconds"])
    if out["only_beside"]:
        text += " %d failed only beside others and passed alone." % len(out["only_beside"])
    return text


def find(repo, tops):
    """Every test_*.py under the folders tops, outside node_modules and fixtures."""
    found = []
    for top in tops:
        for d, dirs, names in os.walk(os.path.join(repo, top)):
            dirs[:] = [x for x in dirs if x not in SKIP]
            found += [os.path.relpath(os.path.join(d, n), repo) for n in names if n.startswith("test_") and n.endswith(".py")]
    return sorted(found)


def main(argv=None):
    p = argparse.ArgumentParser(description="Run test files apart, adding one only while the machine has room.")
    p.add_argument("files", nargs="*")
    p.add_argument("--command", default="python3", help="the command each file is appended to")
    p.add_argument("--repo", default=".")
    p.add_argument("--find", nargs="+", default=["core", "installer"])
    p.add_argument("--log")
    p.add_argument("--timeout", type=int, default=900)
    a = p.parse_args(argv)
    files = a.files or find(a.repo, a.find)
    log = open(a.log, "w", encoding="utf-8") if a.log else None

    def say(line):
        print(line, flush=True)
        if log:
            log.write(line + "\n")
            log.flush()
    say("%d files, %d cores" % (len(files), cores_now()))
    out = run_files(files, lambda f: with_path(a.command, f), cwd=a.repo, timeout=a.timeout, say=say)
    for e in out["files"]:
        if e["exit"] != 0:
            say("---- FAILED %s\n%s" % (e["file"], e["output"].rstrip()))
    if out["only_beside"]:
        say("fails only beside others: %s" % ", ".join(out["only_beside"]))
    say("DONE %d ok, %d failed. %s" % (len(files) - len(out["failed"]), len(out["failed"]), out["plain"]))
    if log:
        log.close()
    return 1 if out["failed"] else 0


if __name__ == "__main__":
    sys.exit(main())
