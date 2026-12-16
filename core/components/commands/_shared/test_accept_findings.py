#!/usr/bin/env python3
"""Tests of accept_findings.py and review_record.py: a person accepts a finding by its id and with a
reason, and it stays owed. Git is real, in a throwaway repository; the host is in memory.

    python3 test_accept_findings.py
"""
import contextlib
import datetime
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import accept_findings as af  # noqa: E402
import review_record as rr  # noqa: E402

FINDINGS = [
    {"id": "F1", "severity": "Required", "file": "a.py", "line": 3, "what": "the total is wrong", "sources": ["code-reviewer"]},
    {"id": "F2", "severity": "Required", "file": "b.py", "line": 4, "what": "a checker was silenced", "sources": ["floor-guard"]},
    {"id": "F3", "severity": "Optional", "file": "b.py", "line": 9, "what": "a longer name", "sources": ["code-reviewer"]}]


def day(n):
    return (datetime.date.today() + datetime.timedelta(days=n)).isoformat()


class Host:
    def __init__(self, findings=FINDINGS):
        self.comments = [{"at": "t", "body": "<!-- review-work:verdict abcdef1 -->\n## Review: changes requested\n"
                          + rr.pack("findings", {"findings": findings})}]

    def view_pr(self, ref):
        return {"number": 7, "head": "feature/12-x", "comments": list(self.comments)}

    def comment_pr(self, number, body):
        self.comments.append({"at": "t", "body": body})


class Accept(unittest.TestCase):
    def setUp(self):
        self.repo = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.repo, ignore_errors=True)
        for args in (("init", "-q", "-b", "feature/12-x"), ("config", "user.name", "the owner"), ("config", "user.email", "o@example.com"),
                     ("commit", "-q", "--allow-empty", "-m", "start")):
            subprocess.run(["git", "-C", self.repo] + list(args), check=True)
        self.dir = os.path.join(self.repo, ".garura/project/issues/12")
        self.host = Host()

    def run_it(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = af.main(["--pr", "7", "--issue", "12", "--issue-dir", self.dir, "--repo", self.repo, "--out",
                            os.path.join(self.dir, "context/accept.json")] + list(args), self.host)
        return code, json.loads(out.getvalue())

    def answer(self, words):
        path = os.path.join(self.dir, "context", "run.json")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as fh:
            json.dump({"stops": [{"answer": words}]}, fh)
        return self.run_it("--from-stop", path)

    def git(self, *args):
        return subprocess.run(["git", "-C", self.repo] + list(args), capture_output=True, text=True, check=True).stdout

    def test_an_acceptance_is_on_the_pull_request_and_in_the_committed_record(self):
        code, out = self.run_it("--accept", "F1", "--reason", "the report is gone next week")
        self.assertEqual((code, out["accepted"], out["left"], out["words"]), (0, ["F1"], ["F2"], "the report is gone next week"))
        with open(os.path.join(self.dir, "review", "accepted.md")) as fh:
            record = fh.read()
        for text in (self.host.comments[-1]["body"], record):
            for part in ("## Accepted: F1", "- Who: the owner", "- When: ", "- Why: the report is gone next week", "still owed"):
                self.assertIn(part, text)
        self.assertEqual(self.git("show", "--name-only", "--format=%s", "HEAD").split("\n\n")[1].strip(),
                         ".garura/project/issues/12/review/accepted.md")
        self.assertIn("no git remote", out["notes"][0])
        one = rr.acceptances(self.host.comments, self.dir)
        self.assertEqual(len(one), 1)  # the comment and the record hold the same acceptance

    def test_S17_a_finding_dismissed_as_not_a_problem_blocks_no_more_is_not_owed_and_waits_for_learn_work(self):
        """review-work S17: --not-a-problem records a false alarm on the pull request and in <review>/false-alarms.md."""
        import false_alarms
        code, out = self.run_it("--accept", "F1,F3", "--reason", "the total is rounded on purpose, as the invoice shows", "--not-a-problem")
        self.assertEqual((code, out["accepted"], out["left"], out["false_alarm"]), (0, ["F1", "F3"], ["F2"], True), out)
        self.assertIn("dismissed as not a problem", out["plain"])
        body = self.host.comments[-1]["body"]
        self.assertIn("## Not a problem: F1, F3", body)
        self.assertIn("nothing is owed", body)
        self.assertFalse(os.path.exists(os.path.join(self.dir, "review", "accepted.md")))
        kept = false_alarms.read(self.dir)
        self.assertEqual([(e["id"], e["raised_by"], e["where"], e["pr"]) for e in kept],
                         [("F1", ["code-reviewer"], "a.py:3", 7), ("F3", ["code-reviewer"], "b.py:9", 7)])
        self.assertIn("not a problem, a false alarm for #12", self.git("log", "-1", "--format=%s"))
        accepted = rr.acceptances(self.host.comments, self.dir)
        self.assertEqual((sorted(rr.standing(accepted, 7)), rr.owed(accepted)), (["F1", "F3"], []))

    def test_S17_a_weakened_bar_is_never_a_false_alarm_and_a_stops_answer_names_none(self):
        code, out = self.run_it("--accept", "F2", "--reason", "the checker was wrong about it", "--not-a-problem")
        self.assertEqual(code, 1)
        self.assertIn("never a false alarm", out["plain"])
        code, out = self.run_it("--accept", "F1", "--reason", "ok", "--not-a-problem")
        self.assertEqual(code, 1)
        self.assertEqual(len(self.host.comments), 1)

    def test_accepting_again_records_nothing_new(self):
        self.run_it("--accept", "F1", "--reason", "the report is gone next week")
        code, out = self.run_it("--accept", "F1", "--reason", "the report is gone next week")
        self.assertEqual((code, out["accepted"], out["already"], len(self.host.comments)), (0, [], ["F1"], 2))

    def test_a_refusal_writes_nothing(self):
        for args in (["--accept", "F9", "--reason", "it ships"], ["--accept", "F3", "--reason", "it ships"],
                     ["--accept", "F1"], ["--accept", "F1", "--reason", "sounds good"], ["--accept", "", "--reason", "it ships"],
                     ["--accept", "F2", "--reason", "it ships next week"], ["--accept", "all", "--reason", "it ships next week"],
                     ["--accept", "F2", "--reason", "it ships", "--until", day(-1)], ["--accept", "F2", "--reason", "it ships", "--until", day(400)],
                     ["--accept", "F2", "--reason", "it ships", "--until", "soon"]):
            code, out = self.run_it(*args)
            self.assertEqual((code, out["accepted"]), (1, []), args)
            self.assertIn("Nothing was accepted", out["plain"])
        self.assertEqual(len(self.host.comments), 1)
        self.assertFalse(os.path.exists(os.path.join(self.dir, "runs")))

    def test_a_weakened_bar_is_accepted_until_a_day(self):
        code, out = self.run_it("--accept", "all", "--reason", "the tool is fixed in January", "--until", day(30))
        self.assertEqual((code, out["accepted"], out["left"]), (0, ["F1", "F2"], []))
        accepted = rr.acceptances(self.host.comments)
        review = rr.newest_review(self.host.comments)
        self.assertEqual(rr.not_accepted(review, accepted, 7), [])
        self.assertEqual([f["id"] for f in rr.not_accepted(review, accepted, 7, day(31))], ["F1", "F2"])
        self.assertEqual(len(rr.not_accepted(review, accepted, 8)), 2)  # another pull request's F1 is another finding

    def test_the_answer_at_a_stop_must_name_the_findings_and_a_reason(self):
        for words in ("approved", "yes, merge it", "accept", "accept F1", "I accept", "do not accept F1 because it is wrong",
                      "accept all but F2 because it ships", "yes: F1 is fine"):
            self.assertEqual(self.answer(words)[0], 1, words)
        self.assertEqual(len(self.host.comments), 1)
        code, out = self.answer("Yes, accept F1, F2 because the tool is fixed in January, until %s." % day(30))
        self.assertEqual((code, out["accepted"], out["until"]), (0, ["F1", "F2"], day(30)), out)
        self.assertIn("- Why: the tool is fixed in January", self.host.comments[-1]["body"])

    def test_the_answer_may_say_all_and_give_its_reason_after_a_colon(self):
        self.assertEqual(af.read_answer("accept all: we ship today"), (["all"], "we ship today", None))
        self.assertEqual(af.read_answer("I accept f2 as the tool is broken")[:2], (["F2"], "the tool is broken"))

    def test_an_end_date_given_before_the_reason_is_kept(self):
        for words in ("accept F1, F2 until %s because the tool is fixed in January", "accept all, until %s: the tool is fixed in January"):
            self.assertEqual(af.read_answer(words % day(30))[1:], ("the tool is fixed in January", day(30)), words)
        code, out = self.answer("accept F1, F2 until %s because the tool is fixed in January" % day(30))
        self.assertEqual((code, out["accepted"], out["until"]), (0, ["F1", "F2"], day(30)), out)

    def test_a_record_that_is_only_in_the_branch_is_no_acceptance_yet(self):
        self.run_it("--accept", "F1", "--reason", "the report is gone next week")
        self.host.comments.pop()
        code, out = self.run_it("--accept", "F1", "--reason", "the report is gone next week")
        self.assertEqual((code, out["accepted"], len(self.host.comments)), (0, ["F1"], 2), out)

    def test_the_record_of_a_fork_is_never_pushed_to_this_projects_remote(self):
        remote = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, remote, ignore_errors=True)
        subprocess.run(["git", "init", "-q", "--bare", remote], check=True)
        self.git("remote", "add", "origin", remote)
        view = self.host.view_pr
        self.host.view_pr = lambda ref: dict(view(ref), fork=True)
        out = self.run_it("--accept", "F1", "--reason", "the report is gone next week")[1]
        self.assertIn("fork", " ".join(out["notes"]))
        self.assertEqual(subprocess.run(["git", "-C", remote, "branch"], capture_output=True, text=True).stdout, "")

    def test_the_record_is_never_committed_on_another_branch(self):
        self.git("checkout", "-q", "-b", "other")
        code, out = self.run_it("--accept", "F1", "--reason", "the report is gone next week")
        self.assertEqual(code, 1)
        self.assertIn("switch to feature/12-x", out["plain"])

    def test_words_that_look_like_a_comment_end_never_break_the_record(self):
        self.host = Host([dict(FINDINGS[0], what="a --> b <!-- c")])
        self.run_it("--accept", "F1", "--reason", "so --> it <!-- goes")
        self.assertEqual(rr.acceptances(self.host.comments)[0]["why"], "so --> it <!-- goes")

    def test_a_review_with_no_ids_is_reviewed_again_first(self):
        self.host.comments = [{"at": "t", "body": "<!-- review-work:verdict abcdef1 -->\n## Review: changes requested\n"}]
        self.assertIn("run /review-work first", self.run_it("--accept", "all", "--reason", "it ships today")[1]["plain"])


if __name__ == "__main__":
    unittest.main()
