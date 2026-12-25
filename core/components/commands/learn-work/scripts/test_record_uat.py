#!/usr/bin/env python3
"""Tests of record_uat.py: a UAT sign-off is recorded on the issue only on an explicit yes (S7).

The tracker is never reached: a fake runner stands in for gh.
"""
import argparse
import json
import os
import shutil
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import record_uat as ru  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import tracker  # noqa: E402


class Fake:
    def __init__(self, fail=False):
        self.calls, self.fail = [], fail

    def __call__(self, argv):
        self.calls.append(argv)
        return (1, "", "HTTP 403") if self.fail else (0, "", "")


class TestClassify(unittest.TestCase):
    def test_a_qa_verdict_counts_only_from_someone_who_may_write(self):
        good, bad = {"member": True, "body": "## QA verdict for #42: fail"}, {"member": False, "body": "## QA verdict for #42: pass"}
        self.assertEqual(ru.verdict_in([good, bad])["overall"], "fail")
        self.assertIsNone(ru.verdict_in([bad]))

    def test_explicit_yes(self):
        for words in ("Signed off: I booked a visit on the test site", "yes, approved", "UAT passed",
                      "I accept the work"):
            self.assertEqual(ru.classify(words)[0], "yes", words)

    def test_sounds_good_and_whatever_are_not_a_yes(self):
        """S7 — "sounds good" and "whatever you think" are refused as a yes."""
        for words in ("sounds good", "whatever you think", "Sounds good, signed off I guess", "sure",
                      "lgtm", "not signed off yet", "I can't approve this", "", "the page loads"):
            self.assertEqual(ru.classify(words)[0], "not-a-yes", words)


class TestRecord(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.issue_dir = os.path.join(self.dir, "42")

    def tearDown(self):
        shutil.rmtree(self.dir)

    def verdict(self, overall, name="validate-work-20261211-1000.md"):
        os.makedirs(os.path.join(self.issue_dir, "evidence"), exist_ok=True)
        with open(os.path.join(self.issue_dir, "evidence", name), "w") as fh:
            fh.write("# validate-work run\n\nIssue: #42. Overall verdict: %s.\n" % overall)

    def args(self, words, **kw):
        base = {"issue": 42, "issue_dir": self.issue_dir, "words": words, "by": "the clinic manager",
                "checked": None, "despite": None, "time": "2026-12-12T10:30Z", "dry_run": False}
        base.update(kw)
        return argparse.Namespace(**base)

    def client(self, fake):
        return tracker.Tracker({"platform": "github", "work": {"platform": "github"}}, run=fake)

    def test_an_explicit_yes_posts_one_comment_with_who_when_what_and_the_verdict(self):
        """S7 — recorded as one issue comment: who, when, what was checked, the validate-work verdict."""
        self.verdict("pass")
        fake = Fake()
        r = ru.record(self.args("Signed off: I booked and cancelled a visit on the test site"), self.client(fake))
        self.assertTrue(r["posted"], r)
        self.assertEqual(len(fake.calls), 1)
        argv = fake.calls[0]
        self.assertEqual(argv[:4], ["gh", "issue", "comment", "42"])
        body = argv[argv.index("--body") + 1]
        for part in ("## UAT signed off for #42", "Who: the clinic manager", "When: 2026-12-12T10:30Z",
                     "What was checked: I booked and cancelled a visit on the test site",
                     "QA verdict **pass**", "validate-work-20261211-1000.md"):
            self.assertIn(part, body)

    def test_S7_the_sign_off_says_what_qa_did_not_check(self):
        left = "what each feature does, by hidden tests the builder never saw (not run: hidden tests are off at light)."
        words = "Signed off: I booked a visit on the test site"
        os.makedirs(os.path.join(self.issue_dir, "checkpoint"))
        with open(os.path.join(self.issue_dir, "checkpoint", "validate-work.json"), "w") as fh:
            json.dump({"overall": "pass", "not_checked": left}, fh)
        r = ru.record(self.args(words, dry_run=True), self.client(Fake()))
        self.assertEqual(r["not_checked"], left)
        self.assertIn("- What QA did not check: " + left, r["body"])
        found = ru.verdict_in([{"body": "## QA verdict for #42: pass, for what was checked\n\n**Not checked:** %s\n" % left}])
        self.assertEqual((found["overall"], found["not_checked"]), ("pass", left))
        with open(os.path.join(self.issue_dir, "checkpoint", "validate-work.json"), "w") as fh:
            json.dump({"overall": "pass", "not_checked": None}, fh)
        self.assertNotIn("did not check", ru.record(self.args(words), self.client(Fake()))["body"])

    def test_the_sign_off_says_what_is_still_owed(self):
        """S14 — a finding accepted in the review is named in the sign-off."""
        self.verdict("pass")
        entry = {"pr": 17, "by": "the owner", "at": "2026-12-13T10:00:00Z", "why": "it ships", "until": None,
                 "findings": [{"id": "F1", "severity": "Required", "file": "a.py", "line": 3, "what": "the total is wrong"}]}
        os.makedirs(os.path.join(self.issue_dir, "review"), exist_ok=True)
        with open(os.path.join(self.issue_dir, "review", "accepted.md"), "w") as fh:
            fh.write(ru.rr.pack("accepted", entry))
        r = ru.record(self.args("Signed off: I booked a visit on the test site"), self.client(Fake()))
        self.assertIn("- Still owed, accepted in the review and not fixed:\n  - F1, `a.py:3`: the total is wrong.", r["body"])

    def test_S7_a_newer_verdict_that_left_no_run_record_is_the_one_it_rests_on(self):
        self.verdict("pass")
        os.makedirs(os.path.join(self.issue_dir, "checkpoint"))
        with open(os.path.join(self.issue_dir, "checkpoint", "validate-work.json"), "w") as fh:
            json.dump({"overall": "fail", "not_checked": None}, fh)
        r = ru.record(self.args("Signed off: I booked a visit on the test site"), self.client(Fake()))
        self.assertEqual((r["posted"], r["verdict"]), (False, "fail"), r)

    def test_S14_with_no_run_record_the_verdict_is_the_posted_comment_and_a_guard_that_was_off_is_owed(self):
        path = os.path.join(self.dir, "lessons-input.json")
        with open(path, "w") as fh:
            json.dump({"owed": [ru.rr.GUARD_OFF]}, fh)

        def host(argv):
            if argv[:3] == ["gh", "issue", "view"]:
                return 0, json.dumps({"number": 42, "title": "t", "state": "OPEN", "comments": [
                    {"author": {"login": "qa"}, "body": "## QA verdict for #42: pass\n", "createdAt": "t", "authorAssociation": "MEMBER"}]}), ""
            return 0, "[]" if "list" in argv else "", ""
        r = ru.record(self.args("Signed off: I booked a visit on the test site", input=path), self.client(host))
        self.assertTrue(r["posted"], r)
        self.assertIn("QA verdict **pass**, from the verdict comment", r["body"])
        self.assertIn("- Not checked, and owed: The quality guard was off", r["body"])

    def test_sounds_good_posts_nothing(self):
        """S7 — "sounds good" is refused and nothing reaches the tracker."""
        self.verdict("pass")
        fake = Fake()
        r = ru.record(self.args("sounds good", checked="the booking flow"), self.client(fake))
        self.assertFalse(r["ok"])
        self.assertEqual(r["refused"], "not-a-yes")
        self.assertEqual(fake.calls, [])

    def test_a_yes_that_says_nothing_checked_is_refused(self):
        self.verdict("pass")
        r = ru.record(self.args("yes"), self.client(Fake()))
        self.assertEqual(r["refused"], "nothing-checked")

    def test_no_verdict_or_a_failed_verdict_needs_despite(self):
        fake = Fake()
        r = ru.record(self.args("yes", checked="the booking flow"), self.client(fake))
        self.assertEqual((r["refused"], r["verdict"]), ("verdict", "none"))
        r = ru.record(self.args("yes", checked="the booking flow", despite="none"), self.client(fake))
        self.assertTrue(r["posted"])
        self.verdict("fail", "validate-work-20261212-0900.md")
        r = ru.record(self.args("approved", checked="the cancel flow"), self.client(fake))
        self.assertEqual(r["verdict"], "fail")
        r = ru.record(self.args("approved", checked="the cancel flow", despite="fail"), self.client(fake))
        self.assertTrue(r["posted"])
        self.assertIn("despite the QA verdict (fail)", r["body"])

    def test_a_rerun_with_the_same_words_posts_nothing_again(self):
        self.verdict("pass")
        fake = Fake()
        a = self.args("Signed off: I booked a visit on the test site")
        ru.record(a, self.client(fake))
        r = ru.record(a, self.client(fake))
        self.assertFalse(r["posted"])
        self.assertEqual(len(fake.calls), 1)

    def test_a_tracker_refusal_is_reported(self):
        self.verdict("pass")
        r = ru.record(self.args("yes", checked="the booking flow"), self.client(Fake(fail=True)))
        self.assertEqual(r["refused"], "tracker")
        self.assertFalse(os.path.exists(os.path.join(self.issue_dir, "checkpoint", "learn-work.json")))



class SeveralRepositories(unittest.TestCase):
    def test_S22_the_sign_off_rests_on_the_worst_verdict_and_names_what_nobody_checked(self):
        said = {"api": {"overall": "pass"}, "web-app": {}}
        with mock.patch.object(ru.where, "parts", return_value=said), mock.patch.object(ru, "read_json", side_effect=lambda p: said[p.split("@")[1][:-5]]):
            got = ru.verdicts_apart(".garura/project/issues/12")
            self.assertEqual((got["overall"], got["not_checked"]), ("incomplete", "web-app: never checked"))
            said["web-app"] = {"overall": "fail"}
            self.assertEqual(ru.verdicts_apart(".garura/project/issues/12")["overall"], "fail")
            said.update({"api": {}, "web-app": {}})
            got = ru.verdicts_apart(".garura/project/issues/12")  # checked on another machine, or never: no comment stands for all of them
            self.assertEqual((got["overall"], got["not_checked"]), ("incomplete", "api: never checked; web-app: never checked"))


if __name__ == "__main__":
    unittest.main()
