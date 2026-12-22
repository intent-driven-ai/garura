#!/usr/bin/env python3
"""Tests of ramp_tests.py: the test files start one at a time and one more is added only while the machine has room.

The machine is never read: every test gives the runner a fake load, a fake free memory and a fake clock.
"""
import os
import shutil
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ramp_tests  # noqa: E402

PY = sys.executable


class FakeClock(object):
    """A clock that moves only when the runner sleeps, by what it asked for, while a little real time passes."""

    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now

    def sleep(self, seconds):
        self.now += seconds
        time.sleep(0.01)


class RampTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="ramp-")
        self.clock = FakeClock()
        self.said = []

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def write(self, name, body):
        with open(os.path.join(self.dir, name), "w", encoding="utf-8") as fh:
            fh.write("import os, sys, time\n" + body + "\n")
        return name

    def run_them(self, files, load, free, cores=8):
        return ramp_tests.run_files(files, lambda f: "%s %s" % (PY, f), cwd=self.dir, load=load, free=free,
                                    cores=lambda: cores, clock=self.clock, sleep=self.clock.sleep, say=self.said.append)

    def slow(self, n, seconds=1.0):
        return [self.write("test_%d.py" % i, "time.sleep(%s)" % seconds) for i in range(n)]

    def test_it_adds_files_while_the_load_and_the_memory_leave_room(self):
        out = self.run_them(self.slow(3), load=lambda: 1.0, free=lambda: 80)
        self.assertGreaterEqual(out["most"], 2)
        self.assertEqual(out["failed"], [])
        self.assertIn("at a time while the machine had room", out["plain"])

    def test_it_holds_at_one_file_while_the_load_is_70_percent_of_the_cores_or_more(self):
        out = self.run_them(self.slow(2, 0.5), load=lambda: 5.6, free=lambda: 80, cores=8)
        self.assertEqual(out["most"], 1)
        self.assertTrue(any(line.startswith("hold") for line in self.said))

    def test_it_holds_at_one_file_while_less_than_30_percent_of_memory_is_free(self):
        out = self.run_them(self.slow(2, 0.5), load=lambda: 0.5, free=lambda: 29)
        self.assertEqual(out["most"], 1)

    def test_it_adds_a_second_file_once_the_machine_has_room_again(self):
        looks = iter([1.0, 9.0])  # the first look at the start, then busy, then room again
        out = self.run_them(self.slow(2, 1.5), load=lambda: next(looks, 1.0), free=lambda: 80)
        self.assertEqual(out["most"], 2)
        self.assertTrue(any(line.startswith("hold") for line in self.said))

    def test_where_the_machine_cannot_be_read_the_files_run_one_at_a_time_and_it_says_so(self):
        out = self.run_them(self.slow(2, 0.3), load=lambda: None, free=lambda: 80)
        self.assertEqual(out["most"], 1)
        self.assertIn("one at a time: this machine does not say its load or free memory", out["plain"])

    def test_a_file_that_fails_beside_others_and_passes_alone_counts_as_passed_and_is_listed(self):
        busy = os.path.join(self.dir, "busy")
        holder = self.write("test_a.py", "open(%r, 'w').close()\ntime.sleep(1.5)\nos.remove(%r)" % (busy, busy))
        shy = self.write("test_b.py", "time.sleep(0.2)\nsys.exit(1 if os.path.exists(%r) else 0)" % busy)
        out = self.run_them([holder, shy], load=lambda: 0.5, free=lambda: 80)
        self.assertEqual(out["most"], 2)
        self.assertEqual(out["failed"], [])
        self.assertEqual(out["only_beside"], [shy])
        self.assertIn("1 failed only beside others and passed alone", out["plain"])

    def test_a_file_that_fails_alone_too_is_a_real_failure(self):
        bad = self.write("test_bad.py", "time.sleep(0.5)\nprint('fn-book-visit criterion-2 broke')\nsys.exit(1)")
        out = self.run_them(self.slow(1) + [bad], load=lambda: 0.5, free=lambda: 80)
        self.assertEqual(out["failed"], [bad])
        self.assertEqual(out["only_beside"], [])
        entry = [e for e in out["files"] if e["file"] == bad][0]
        self.assertTrue(entry["alone"])
        self.assertIn("fn-book-visit criterion-2", entry["output"])

    def test_the_command_line_finds_garura_test_files_outside_node_modules_and_fixtures(self):
        for folder in ("core/a", "core/node_modules/x", "core/fixtures", "installer"):
            os.makedirs(os.path.join(self.dir, folder), exist_ok=True)
            self.write(os.path.join(folder, "test_one.py"), "pass")
        self.assertEqual(ramp_tests.find(self.dir, ["core", "installer"]),
                         [os.path.join("core", "a", "test_one.py"), os.path.join("installer", "test_one.py")])

    def test_an_npm_command_takes_its_file_after_two_dashes(self):
        self.assertEqual(ramp_tests.with_path("npm test", "a.test.js"), "npm test -- a.test.js")
        self.assertEqual(ramp_tests.with_path("pytest -q", "t x.py"), "pytest -q 't x.py'")


if __name__ == "__main__":
    unittest.main()
