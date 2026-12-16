#!/usr/bin/env python3
"""Tests of collect_lessons_input.py: what merged work left behind, as numbered evidence.

git runs for real in a scratch repository; the tracker is never reached: a fake runner answers gh.
"""
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import collect_lessons_input as cli  # noqa: E402

REVIEW = ("<!-- review-work:verdict abc -->\n\n## Review: changes requested\n\nThis change should not merge yet.\n\n"
          "### Must fix before merge\n\n1. Required: the booking form accepts a past date.\n")
QA = "## QA verdict for #42: pass\n\n| Lens | Verdict | Why |\n|---|---|---|\n| Functional | pass | all 3 passed |\n"
BUILD_RUN = """# build-work run

## Seen, left alone
- The clinic list sorts by id, not by name.
- None

## Left open
- The slot length waits on the clinic manager.

Done.
"""
FIX_RUN = """# fix-work run

What was wrong: the form compared dates as text.
The test that proves it: test_past_date_refused.
"""
VALIDATE_RUN = "# validate-work run, 20261211-1000\n\nIssue: #42. Overall verdict: pass.\n"
CONSTRAINTS = "# Constraints\n\n## To set up\n- ruff: `pip install ruff`; prove it before it bites\n\n## Enforced\n"


def git(root, *args):
    return subprocess.run(["git", "-C", root] + list(args), check=True, capture_output=True, text=True).stdout


class Fake:
    """Stands in for gh. `prs` maps a number to a raw PR; `listed` is what find-prs answers (None:
    the tracker cannot be reached for a list); `issue_comments` are the issue's comments."""

    def __init__(self, prs, listed=(), issue_comments=()):
        self.prs, self.calls = prs, []
        self.listed = listed if listed is None else list(listed)
        self.issue_comments = list(issue_comments)

    def __call__(self, argv):
        if argv[0] == "git":
            done = subprocess.run(argv, capture_output=True, text=True)
            return done.returncode, done.stdout, done.stderr
        self.calls.append(argv)
        if argv[:3] == ["gh", "pr", "view"]:
            pr = self.prs.get(argv[3])
            return (0, json.dumps(pr), "") if pr else (1, "", "not found")
        if argv[:3] == ["gh", "pr", "list"]:
            if self.listed is None:
                return 1, "", "could not connect"
            return 0, json.dumps([dict(p, comments=[]) for p in self.listed]), ""
        if argv[:3] == ["gh", "issue", "view"]:
            return 0, json.dumps({"number": int(argv[3]), "title": "Book a visit", "state": "CLOSED",
                                  "comments": [{"author": {"login": "qa"}, "body": b, "createdAt": "t", "authorAssociation": "MEMBER"}
                                               for b in self.issue_comments]}), ""
        return 1, "", "unexpected"


class TestCollect(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        git(self.root, "init", "-q", "-b", "main")
        git(self.root, "config", "user.email", "t@example.com")
        git(self.root, "config", "user.name", "Tester")
        self.write(".garura/core/config.yaml", "platform: github\n")
        self.write("README.md", "Run `python3 app/book.py` to book.\n")
        self.write("app/book.py", "print('v1')\n")
        self.write(".garura/product/arch/CONSTRAINTS.md", CONSTRAINTS)
        git(self.root, "add", ".")
        git(self.root, "commit", "-q", "-m", "init")
        git(self.root, "checkout", "-q", "-b", "feature/42-bookings")
        self.write(".garura/project/issues/42/specs/plan.md", "# Plan\n\nSource spec: .garura/product/product/\nIssue: #42\n\n## Task 1: Book a visit\n"
                   "**Check:**\n- [ ] booked\n\n## Task 2: Refuse a past date\n**Check:**\n- [ ] refused\n")
        self.write(".garura/project/issues/42/specs/todo.md", "- [x] Task 1: Book a visit\n- [ ] Task 2: Refuse a past date\n")
        self.write("app/book.py", "print('v2')\n")
        git(self.root, "add", ".")
        git(self.root, "commit", "-q", "-m", "feat(book): book a visit (#42)")
        git(self.root, "checkout", "-q", "main")
        git(self.root, "merge", "-q", "--no-ff", "-m", "Merge pull request #17", "feature/42-bookings")
        self.merge = git(self.root, "rev-parse", "HEAD").strip()
        runs = ".garura/project/issues/42/evidence/"
        self.write(runs + "build-work-20261210-0900.md", BUILD_RUN)
        self.write(runs + "fix-work-20261210-1200.md", FIX_RUN)
        self.write(runs + "validate-work-20261211-1000.md", VALIDATE_RUN)
        self.write(".garura/project/issues/42/checkpoint/merge-work.json", '{"step": "done", "pr": 17}')

    def tearDown(self):
        shutil.rmtree(self.root)

    def write(self, rel, text):
        path = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as fh:
            fh.write(text)

    def pr(self, n=17, state="MERGED", merge=True):
        return {"number": n, "title": "Book a visit", "body": "Closes #42", "url": "u", "state": state,
                "isDraft": False, "mergeable": "UNKNOWN", "reviewDecision": "", "headRefName": "feature/42-bookings",
                "headRefOid": "abc", "baseRefName": "main",
                "mergeCommit": {"oid": self.merge} if merge else None,
                "comments": [{"author": {"login": "bot"}, "body": REVIEW, "createdAt": "t", "authorAssociation": "MEMBER"},
                             {"author": {"login": "bot"}, "body": QA, "createdAt": "t", "authorAssociation": "MEMBER"}]}

    def collect(self, fake, *args):
        out = os.path.join(self.root, "out.json")
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = cli.main(list(args) + ["--repo", self.root, "--out", out], run=fake)
        data = None
        if os.path.isfile(out):
            with open(out) as fh:
                data = json.load(fh)
        return code, data, json.loads(buf.getvalue())

    def kinds(self, data):
        out = {}
        for e in data["evidence"]:
            out.setdefault(e["kind"], []).append(e)
        return out

    def test_S1_with_no_run_records_it_says_what_is_not_kept_and_the_approvals_are_there(self):
        """S1, S14: evidence off leaves the commits, the tasks, the verdicts and the approvals; a guard that was off is owed."""
        runs = os.path.join(self.root, ".garura/project/issues/42/evidence")
        shutil.rmtree(runs)
        self.write(".garura/project/issues/42/evidence/approvals.md", '- 2026-12-13T10:00:00Z, /merge-work, the owner: "yes, merge"\n')
        pr = self.pr()
        pr["comments"][0]["body"] = REVIEW.replace("verdict abc", "verdict abc1234") + "\n" + cli.rr.pack("findings", {"commit": "abc", "findings": [], "guard": "off"})
        code, data, line = self.collect(Fake({"17": pr}), "--issue", "42")
        self.assertEqual((code, data["empty"]), (0, False))
        self.assertIn("No run record is kept for #42", " ".join(line["problems"]))
        self.assertEqual([e["text"] for e in self.kinds(data)["approval"]],
                         ['the owner approved at /merge-work on 2026-12-13: "yes, merge"'])
        self.assertEqual(data["owed"], [cli.rr.GUARD_OFF])

    def test_S1_a_verdict_of_someone_who_may_not_write_is_no_evidence(self):
        pr = self.pr()
        for c in pr["comments"]:
            c["authorAssociation"] = "NONE"
        _, data, _ = self.collect(Fake({"17": pr}), "--issue", "42")
        self.assertFalse([k for k in ("review", "qa") if any("pull request #17" in e["source"] for e in self.kinds(data).get(k, []))])

    def test_one_issue_collects_everything(self):
        """S1 — commits and tasks, review and validate verdicts, fix-work runs, noticed lists, To set up."""
        code, data, line = self.collect(Fake({"17": self.pr()}), "--issue", "42")
        self.assertEqual(code, 0)
        self.assertFalse(data["empty"])
        k = self.kinds(data)
        self.assertTrue(any("book a visit" in e["text"] for e in k["commit"]))
        self.assertEqual([e["text"] for e in k["task"]], ["Task 1: Book a visit (done)", "Task 2: Refuse a past date (open)"])
        self.assertIn("Review verdict: changes requested", [e["text"] for e in k["review"]])
        self.assertTrue(any("past date" in e["text"] for e in k["review"]))
        self.assertIn("QA verdict: pass", [e["text"] for e in k["qa"]])
        self.assertTrue(any("compared dates as text" in e["text"] for e in k["fix-run"]))
        self.assertEqual([e["text"] for e in k["noticed"]], ["The clinic list sorts by id, not by name."])
        self.assertEqual([e["text"] for e in k["left-open"]], ["The slot length waits on the clinic manager."])
        self.assertTrue(any("ruff" in e["text"] for e in k["to-set-up"]))
        self.assertTrue(any("Overall verdict: pass" in e["text"] for e in k["run"]))
        noticed = k["noticed"][0]
        self.assertEqual(noticed["path"], ".garura/project/issues/42/evidence/build-work-20261210-0900.md")
        self.assertEqual(noticed["line"], 4)
        self.assertEqual(len({e["id"] for e in data["evidence"]}), len(data["evidence"]))

    def test_what_a_person_accepted_is_collected_as_owed_once(self):
        """S14 — from the pull request's comment and the issue's record, one line for each finding."""
        rr = cli.rr
        entry = {"pr": 17, "by": "the owner", "at": "2026-12-13T10:00:00Z", "why": "it ships", "until": "2020-01-01",
                 "findings": [{"id": "F1", "severity": "Required", "file": "a.py", "line": 3, "what": "the total is wrong"}]}
        pr = self.pr()
        pr["comments"].append({"author": {"login": "x"}, "body": rr.pack("accepted", entry), "createdAt": "t"})
        self.write(".garura/project/issues/42/review/accepted.md", rr.pack("accepted", entry))
        _, data, _ = self.collect(Fake({"17": pr}), "--issue", "42")
        self.assertEqual(data["owed"], ["F1, `a.py:3`: the total is wrong. Accepted by the owner on 2026-12-13, because it "
                                        "ships; the acceptance ended on 2020-01-01."])
        self.assertEqual([e["text"] for e in self.kinds(data)["owed"]], data["owed"])

    def test_S19_each_false_alarm_is_collected_with_its_reason_and_is_not_owed(self):
        """S19 — a finding a person dismissed as not a problem is evidence of its own, from the issue's record, and never owed."""
        import false_alarms
        found = false_alarms.entry("review-work", "security-auditor", "the test holds a password in clear text",
                                   "it is a made-up password of the test's own fixture", "the owner", at="2026-12-14T09:00:00Z",
                                   fid="F2", where="tests/test_login.py:12", pr=17)
        false_alarms.write(os.path.join(self.root, ".garura/project/issues/42"), 42, [found])
        accepted = dict(found, findings=[{"id": "F2", "severity": "Required", "what": found["what"]}], false_alarm=True)
        pr = self.pr()
        pr["comments"].append({"author": {"login": "x"}, "body": cli.rr.pack("accepted", accepted), "createdAt": "t",
                               "authorAssociation": "MEMBER"})
        _, data, _ = self.collect(Fake({"17": pr}), "--issue", "42")
        said = [e["text"] for e in self.kinds(data)["false-alarm"]]
        self.assertEqual(said, ["security-auditor raised in /review-work: the test holds a password in clear text "
                                "(tests/test_login.py:12). the owner dismissed it as not a problem, because it is a made-up "
                                "password of the test's own fixture."])
        self.assertEqual(data["false_alarms"], said)
        self.assertEqual(data["owed"], [])

    def test_a_range_of_pull_requests_leaves_out_the_unmerged(self):
        """S1 — a range of merged pull requests; one not merged is named and left out."""
        fake = Fake({"17": self.pr(), "18": self.pr(18, state="OPEN", merge=False)})
        code, data, line = self.collect(fake, "--prs", "17-18")
        self.assertEqual(data["issues"], [42])
        self.assertTrue(any("#18 is open" in p for p in data["problems"]))

    def test_a_doc_naming_changed_code_is_stale(self):
        """S10 — a doc that names a changed file and was not changed with it is listed as stale."""
        code, data, _ = self.collect(Fake({"17": self.pr()}), "--issue", "42")
        drift = self.kinds(data).get("drift") or []
        self.assertEqual(len(drift), 1)
        self.assertIn("README.md names app/book.py: stale", drift[0]["text"])

    def test_nothing_merged_and_no_run_record_says_so(self):
        """S11 — with nothing to learn from, the answer says so plainly."""
        shutil.rmtree(os.path.join(self.root, ".garura"))
        code, data, line = self.collect(Fake({}), "--issue", "43", "--pr", "99")
        self.assertEqual(code, 0)
        self.assertTrue(data["empty"])
        self.assertIn("Nothing to learn from yet", line["plain"])

    def test_the_tracker_finds_the_merged_pull_request_of_the_issue(self):
        """S1 — the tracker names the issue's merged pull request; the status files are not needed."""
        os.remove(os.path.join(self.root, ".garura/project/issues/42/checkpoint/merge-work.json"))
        fake = Fake({"17": self.pr()}, listed=[self.pr(), self.pr(16, state="CLOSED", merge=False)])
        code, data, _ = self.collect(fake, "--issue", "42")
        self.assertEqual([p["number"] for p in data["pull_requests"]], [17])
        self.assertTrue(any("book a visit" in e["text"] for e in self.kinds(data)["commit"]))

    def test_a_tracker_that_cannot_list_falls_back_to_the_files(self):
        """S1 — find-prs fails: the pull request comes from the status file, and the problem is named."""
        code, data, _ = self.collect(Fake({"17": self.pr()}, listed=None), "--issue", "42")
        self.assertEqual([p["number"] for p in data["pull_requests"]], [17])
        self.assertTrue(any("could not list the pull requests" in p for p in data["problems"]))

    def test_a_qa_verdict_on_the_issue_is_evidence(self):
        """S1 — validate-work's verdict posted on the issue is collected with its source."""
        fake = Fake({"17": self.pr()}, issue_comments=["## QA verdict for #42: fail\n\n- the date check fails\n"])
        code, data, _ = self.collect(fake, "--issue", "42")
        qa = [e for e in self.kinds(data)["qa"] if e["source"].startswith("issue #42")]
        self.assertEqual(qa[0]["text"], "QA verdict: fail")

    def test_the_tracker_is_only_read(self):
        fake = Fake({"17": self.pr()})
        self.collect(fake, "--issue", "42")
        self.assertTrue(all(c[1:3] in (["pr", "view"], ["pr", "list"], ["issue", "view"]) for c in fake.calls),
                        fake.calls)

    def test_parse_prs(self):
        self.assertEqual(cli.parse_prs("#17, 19-21"), [17, 19, 20, 21])


if __name__ == "__main__":
    unittest.main()
