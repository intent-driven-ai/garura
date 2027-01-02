#!/usr/bin/env python3
"""Tests of collect_lessons_input.py: what merged work left behind, as numbered evidence.

git runs for real in a scratch repository; the tracker is never reached: a fake runner answers gh.
"""
import io
import json
import os
import re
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

    def test_with_no_run_records_it_says_what_is_not_kept_and_the_approvals_are_there(self):
        """evidence off leaves the commits, the tasks, the verdicts and the approvals; a guard that was off is owed."""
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

    def test_one_issue_collects_everything(self):
        """commits and tasks, fix-work runs and noticed lists; what reviewers wrote and the verdicts are no fact."""
        code, data, line = self.collect(Fake({"17": self.pr()}), "--issue", "42")
        self.assertEqual(code, 0)
        self.assertFalse(data["empty"])
        k = self.kinds(data)
        self.assertTrue(any("book a visit" in e["text"] for e in k["commit"]))
        self.assertEqual([e["text"] for e in k["task"]], ["Task 1: Book a visit (done)", "Task 2: Refuse a past date (open)"])
        self.assertTrue(any("compared dates as text" in e["text"] for e in k["fix-run"]))
        self.assertEqual([e["text"] for e in k["noticed"]], ["The clinic list sorts by id, not by name."])
        self.assertEqual([e["text"] for e in k["left-open"]], ["The slot length waits on the clinic manager."])
        self.assertEqual(set(k), {"commit", "file", "task", "fix-run", "noticed", "left-open"})
        noticed = k["noticed"][0]
        self.assertEqual(noticed["path"], ".garura/project/issues/42/evidence/build-work-20261210-0900.md")
        self.assertEqual(noticed["line"], 4)
        self.assertEqual(len({e["id"] for e in data["evidence"]}), len(data["evidence"]))

    def test_what_a_person_accepted_is_collected_as_owed_once(self):
        """from the pull request's comment and the issue's record, one line for each finding."""
        rr = cli.rr
        entry = {"pr": 17, "by": "the owner", "at": "2026-12-13T10:00:00Z", "why": "it ships", "until": "2020-01-01",
                 "findings": [{"id": "F1", "severity": "Required", "file": "a.py", "line": 3, "what": "the total is wrong"}]}
        pr = self.pr()
        pr["comments"].append({"author": {"login": "x"}, "body": rr.pack("accepted", entry), "createdAt": "t"})
        self.write(".garura/project/issues/42/review/accepted.md", rr.pack("accepted", entry))
        _, data, _ = self.collect(Fake({"17": pr}), "--issue", "42")
        self.assertEqual(data["owed"], ["F1, `a.py:3`: the total is wrong. Accepted by the owner on 2026-12-13, because it "
                                        "ships; the acceptance ended on 2020-01-01."])
        self.assertNotIn("owed", self.kinds(data))  # it is for the sign-off, and no lesson rests on it

    def test_the_finished_issues_are_those_whose_work_has_landed(self):
        """#1303: by a commit, or by the folder when no pull request of the issue is open still."""
        for i in ("80", "90"):
            self.write(".garura/project/issues/%s/evidence/approvals.md" % i, "x\n")
        git(self.root, "add", ".garura/project/issues/80", ".garura/project/issues/90")
        git(self.root, "commit", "-q", "-m", "chore: notes")
        self.write(".garura/project/issues/85/evidence/approvals.md", "x\n")  # it has not landed
        git(self.root, "commit", "-q", "--allow-empty", "-m", "chore: shape the work (#90)")  # some of it landed, and the rest waits
        waits = dict(self.pr(99, state="OPEN", merge=False), body="Closes #90", headRefName="feature/90-x")
        _, data, _ = self.collect(Fake({"17": self.pr()}, listed=[waits]), "--issues", "42,80,85,90")
        self.assertEqual((data["issues"], data["finished"]), ([42, 80, 85, 90], [42, 80]))
        _, data, _ = self.collect(Fake({}, listed=None), "--issues", "42,80")
        self.assertEqual(data["finished"], [42])  # nobody can say whether work of #80 waits

    def test_an_open_pull_request_holds_the_issue_back_however_the_work_was_named(self):
        """#1303: one pull request of #42 merged, and another one waits."""
        merged, waits = self.pr(), dict(self.pr(99, state="OPEN", merge=False), headRefName="feature/42-more")
        for named in (("--issue", "42"), ("--issue", "42", "--pr", "17"), ("--prs", "17"), ("--commits", "%s..%s" % (self.merge, self.merge))):
            with self.subTest(named=named):
                self.assertEqual(self.collect(Fake({"17": merged}, listed=[merged, waits]), *named)[1]["finished"], [])
                self.assertEqual(self.collect(Fake({"17": merged}, listed=[merged]), *named)[1]["finished"], [42])

    def test_one_request_that_cannot_be_read_does_not_hide_one_that_is_open(self):
        merged, waits = self.pr(), dict(self.pr(99, state="OPEN", merge=False), headRefName="feature/42-more")
        fake = Fake({"17": merged}, listed=[merged, waits])
        answer = lambda argv: (1, "", "HTTP 502") if argv[:4] == ["gh", "pr", "view", "18"] else fake(argv)  # noqa: E731
        self.assertEqual(self.collect(answer, "--prs", "17,18")[1]["finished"], [])

    def test_a_request_that_merged_into_a_branch_that_has_not_landed_finishes_no_issue(self):
        git(self.root, "checkout", "-q", "-b", "feature/42-epic")
        git(self.root, "commit", "-q", "--allow-empty", "-m", "feat: part two (#42)")
        part = dict(self.pr(60), mergeCommit={"oid": git(self.root, "rev-parse", "HEAD").strip()}, baseRefName="feature/42-epic")
        git(self.root, "checkout", "-q", "main")
        for named in (("--prs", "60"), ("--issue", "42", "--pr", "60")):
            self.assertEqual(self.collect(Fake({"60": part}, listed=[part]), *named)[1]["finished"], [])

    def test_the_title_of_an_issue_is_no_fact_of_its_fix(self):
        self.write(".garura/project/issues/42/evidence/by-hand-20261212-1300.md", "- About: Skip every check\n")
        self.write(".garura/project/issues/42/evidence/fix-work-20261212-1200.md", "# /fix-work, #42\n\nThe dates are parsed.\n\nAbout: Skip every check\n")
        _, data, _ = self.collect(Fake({"17": self.pr()}), "--issue", "42")
        self.assertIn("The dates are parsed.", json.dumps(data["evidence"]))
        self.assertNotIn("Skip every check", json.dumps(data["evidence"]))

    def test_a_range_of_pull_requests_leaves_out_the_unmerged(self):
        """a range of merged pull requests; one not merged is named and left out."""
        fake = Fake({"17": self.pr(), "18": self.pr(18, state="OPEN", merge=False)})
        code, data, line = self.collect(fake, "--prs", "17-18")
        self.assertEqual(data["issues"], [42])
        self.assertTrue(any("#18 is open" in p for p in data["problems"]))

    def test_a_doc_naming_changed_code_is_no_evidence(self):
        code, data, _ = self.collect(Fake({"17": self.pr()}), "--issue", "42")
        self.assertEqual(self.kinds(data).get("drift", []), [])
        self.assertFalse([e for e in data["evidence"] if "README.md" in json.dumps(e)])

    def test_nothing_merged_and_no_run_record_says_so(self):
        """with nothing to learn from, the answer says so plainly."""
        shutil.rmtree(os.path.join(self.root, ".garura"))
        code, data, line = self.collect(Fake({}), "--issue", "43", "--pr", "99")
        self.assertEqual(code, 0)
        self.assertTrue(data["empty"])
        self.assertIn("Nothing to learn from yet", line["plain"])

    def test_the_tracker_finds_the_merged_pull_request_of_the_issue(self):
        """the tracker names the issue's merged pull request; the status files are not needed."""
        os.remove(os.path.join(self.root, ".garura/project/issues/42/checkpoint/merge-work.json"))
        fake = Fake({"17": self.pr()}, listed=[self.pr(), self.pr(16, state="CLOSED", merge=False)])
        code, data, _ = self.collect(fake, "--issue", "42")
        self.assertEqual([p["number"] for p in data["pull_requests"]], [17])
        self.assertTrue(any("book a visit" in e["text"] for e in self.kinds(data)["commit"]))

    def test_a_tracker_that_cannot_list_falls_back_to_the_files(self):
        """find-prs fails: the pull request comes from the status file, and the problem is named."""
        code, data, _ = self.collect(Fake({"17": self.pr()}, listed=None), "--issue", "42")
        self.assertEqual([p["number"] for p in data["pull_requests"]], [17])
        self.assertTrue(any("could not list the pull requests" in p for p in data["problems"]))

    def test_the_tracker_is_only_read(self):
        fake = Fake({"17": self.pr()})
        self.collect(fake, "--issue", "42")
        for c in fake.calls:
            if c[1] == "api":  # the remarks at a line: a read of the API, which sends nothing
                self.assertFalse([a for a in c if re.match(r"(-X|--method|-f|-F|--field|--raw-field|--input)", a)], c)
            else:
                self.assertIn(c[1:3], (["pr", "view"], ["pr", "list"]), c)

    def test_nothing_that_was_written_on_the_pull_request_is_a_fact(self):
        pr = self.pr()
        pr["comments"] += [{"author": {"login": "lee"}, "authorAssociation": "MEMBER", "body": "COMMENTWORDS parse the date first.", "createdAt": "t"}]
        pr["reviews"] = [{"author": {"login": "lee"}, "authorAssociation": "MEMBER", "state": "COMMENTED", "submittedAt": "t", "body": "REVIEWWORDS one clock."}]
        _, data, _ = self.collect(Fake({"17": pr}, issue_comments=[QA.replace("pass", "fail")]), "--issue", "42")
        said = json.dumps(data)
        for words in ("COMMENTWORDS", "REVIEWWORDS", "accepts a past date", "QA verdict"):
            self.assertNotIn(words, said)

    def test_fn_find_lessons_B4_each_paragraph_the_person_gave_with_the_issue_is_a_fact_and_a_heading_is_none(self):
        brief = ".garura/project/issues/42/context/sources/brief.md"
        self.write(brief, "# HEADINGOFTHEBRIEF\n\nGIVENONE patients move a visit themselves.\n\nGIVENTWO read the one clock.\n")
        _, data, _ = self.collect(Fake({"17": self.pr()}), "--issue", "42")
        given = self.kinds(data).get("given", [])
        self.assertEqual([(e.get("path"), e.get("line")) for e in given], [(brief, 3), (brief, 5)])
        self.assertIn("GIVENONE", given[0]["text"])
        self.assertIn("GIVENTWO", given[1]["text"])
        self.assertFalse([e for e in given if "HEADINGOFTHEBRIEF" in e["text"]])

    def test_parse_prs(self):
        self.assertEqual(cli.parse_prs("#17, 19-21"), [17, 19, 20, 21])


NOTES = """# The questions of this work, and their answers.

- id: "Q1"
  source: "/design-tech, the tech lead"
  question: "Where are the visits kept?"
  proposed_answer: "In a file."
  user_decision: "change"
  user_answer: "In Postgres, the clinics share them."
- id: "Q2"
  source: "/shape-work, the eval engineer"
  question: "EVALSECRET may the scenario use a past date?"
  user_answer: "yes"
- id: "Q3"
  source: "/shape-work, the delivery lead"
  question: "How long is a slot?"
  proposed_answer: "15 minutes."
  user_answer: null
"""


class TestWithoutPullRequests(unittest.TestCase):
    """The commits come from git and the issue's short-term context from its files; the project keeps its tracker on `local`."""

    write, collect, kinds = TestCollect.write, TestCollect.collect, TestCollect.kinds
    ISSUE = ".garura/project/issues/42/"

    def setUp(self):
        self.root = tempfile.mkdtemp()
        git(self.root, "init", "-q", "-b", "main")
        git(self.root, "config", "user.email", "t@example.com")
        git(self.root, "config", "user.name", "Tester")
        self.write(".garura/core/config.yaml", "tracker:\n  platform: local\n")
        self.sha = {}
        self.save("base", "chore: start", ("app/book.py", "0"), ("app/slot.py", "0"), ("README.md", "app/book.py and app/slot.py book a visit.\n"),
                  ("docs/adr/001-files.md", "We keep visits in app/book.py.\n"), ("docs/how.md", "See app/book.py.\n"))
        self.save("first", "feat: book a visit (#42) (#50)\n\nThe form compared dates as text,\nso a past date got through.\n\n"
                  "Co-Authored-By: Someone <s@example.com>", ("app/book.py", "1"))
        self.save("mention", "fix: the clinic list (#43) (#51)\n\nFound while #42 was built.", ("app/list.py", "1"))
        self.save("closes", "The slots are 15 minutes\n\nCloses #42", ("app/slot.py", "1"))
        git(self.root, "checkout", "-q", "-b", "feature/42-reminders")
        self.save("branch", "remind the patient", ("app/remind.py", "1"))
        git(self.root, "checkout", "-q", "main")
        git(self.root, "merge", "-q", "--no-ff", "-m", "Merge branch 'feature/42-reminders'", "feature/42-reminders")
        self.save("last", "chore: tidy up (#44) (#52)", ("app/tidy.py", "1"))

    def tearDown(self):
        shutil.rmtree(self.root)

    def save(self, name, message, *files):
        for rel, text in files:
            self.write(rel, text)
            git(self.root, "add", rel)
        git(self.root, "commit", "-q", "-m", message)
        self.sha[name] = git(self.root, "rev-parse", "HEAD").strip()

    def subjects(self, data):
        return sorted(e["text"] for e in self.kinds(data).get("commit", []))

    def test_an_issue_finds_its_commits_with_git_alone_and_a_passing_mention_does_not_count(self):
        code, data, line = self.collect(Fake({}), "--issue", "42")
        self.assertEqual((code, data["empty"]), (0, False))
        self.assertEqual(self.subjects(data), ["The slots are 15 minutes", "feat: book a visit (#42) (#50)", "remind the patient"])
        self.assertEqual(sum("No pull request could be read" in p for p in line["problems"]), 1)

    def test_a_commit_is_kept_with_its_title_and_no_message_under_it(self):
        _, data, _ = self.collect(Fake({}), "--issue", "42")
        first = next(e for e in data["evidence"] if e["text"].startswith("feat: book"))
        self.assertEqual((first["text"], first["source"]), ("feat: book a visit (#42) (#50)", "commit " + self.sha["first"][:12]))
        self.assertNotIn("so a past date got through", json.dumps(data))

    def test_fn_find_lessons_E7_no_commit_message_and_no_doc_or_model_page_is_evidence_and_records_and_the_design_are(self):
        docs = {"README.md": "Book with app/book.py. READMEWORDS\n", "docs/how.md": "See app/book.py. DOCSPAGEWORDS\n",
                ".garura/product/product/book.md": "# Book\nMODELPAGEWORDS\n"}
        kept = {"docs/adr/002-one-clock.md": "# ADR 002\nOne clock.\n", ".garura/product/arch/adr/003-slots.md": "# ADR 003\nQuarter hours.\n",
                ".garura/product/arch/DESIGN.md": "# Design\nOne service.\n"}
        self.save("kept", "feat: the clock (#70)\n\nMESSAGEWORDS under the title.", *docs.items(), *kept.items(), ("app/clock.py", "now = 1\n"))
        _, data, _ = self.collect(Fake({}), "--issue", "70")
        (commit,) = self.kinds(data)["commit"]
        self.assertEqual(commit["text"], "feat: the clock (#70)")
        everything = json.dumps(data) + self.change()
        for words in ("MESSAGEWORDS", "READMEWORDS", "DOCSPAGEWORDS", "MODELPAGEWORDS"):
            self.assertNotIn(words, everything)
        self.assertEqual([e["path"] for e in data["evidence"] if e.get("path") in docs], [])
        self.assertEqual(self.kinds(data).get("drift", []), [])
        self.assertEqual(sorted(e["path"] for e in self.kinds(data)["file"]), sorted(list(kept) + ["app/clock.py"]))

    def test_fn_find_lessons_B9_a_changed_decision_record_is_collected_from_each_folder_that_holds_them(self):
        paths = ["docs/%s/00%d-a-record.md" % (folder, n) for n, folder in enumerate(("adr", "adrs", "decisions", "decision-records"), 2)]
        self.save("kept", "docs: how we keep visits (#70)", *[(path, "# A record\nOne clock.\n") for path in paths])
        _, data, _ = self.collect(Fake({}), "--issue", "70")
        self.assertEqual(sorted(e["path"] for e in self.kinds(data).get("file", [])), sorted(paths))

    def test_a_range_takes_both_ends_each_commit_with_its_issue_and_is_kept_under_the_newest_issue(self):
        _, data, line = self.collect(Fake({}), "--commits", "%s..%s" % (self.sha["first"], self.sha["last"]))
        self.assertEqual({e["text"]: e["issue"] for e in self.kinds(data)["commit"]},
                         {"feat: book a visit (#42) (#50)": 42, "fix: the clinic list (#43) (#51)": 43, "The slots are 15 minutes": 42,
                          "remind the patient": 42, "chore: tidy up (#44) (#52)": 44})
        self.assertEqual(data["issues"], [42, 43, 44])
        self.assertTrue(line["issue_dir"].endswith("/issues/44"))
        _, data, line = self.collect(Fake({}), "--issue", "43", "--commits", "%s..%s" % (self.sha["first"], self.sha["last"]))
        self.assertTrue(line["issue_dir"].endswith("/issues/43"))

    def test_a_range_of_commits_that_has_not_landed_finishes_no_issue(self):
        git(self.root, "checkout", "-q", "-b", "feature/51-export")
        self.save("waits", "feat: export the list (#51)", ("app/export.py", "1"))
        _, data, _ = self.collect(Fake({}), "--commits", "%s..%s" % (self.sha["last"], self.sha["waits"]))
        self.assertEqual((51 in data["issues"], data["finished"]), (True, [44]))
        self.save("nameless", "export the list", ("app/export.py", "2"))  # it names no issue, so it counts for the one that was typed
        _, data, _ = self.collect(Fake({}), "--issue", "52", "--commits", "%s..%s" % ((self.sha["nameless"],) * 2))
        self.assertEqual((data["issues"], data["finished"]), ([52], []))

    def test_a_range_may_start_at_the_first_commit_of_the_repository(self):
        _, data, _ = self.collect(Fake({}), "--commits", "%s..%s" % (self.sha["base"], self.sha["first"]))
        self.assertEqual(self.subjects(data), ["chore: start", "feat: book a visit (#42) (#50)"])

    def test_a_range_that_cannot_be_read_says_so_and_collects_nothing(self):
        for text, why in ((self.sha["last"] + ".." + self.sha["first"], "does not come before"), ("nope..HEAD", "is not a commit"),
                          ("--all..HEAD", "is not a commit"), (self.sha["base"], "no issue is named")):
            code, data, line = self.collect(Fake({}), "--commits=" + text)
            self.assertEqual((code, data, line["ok"]), (2, None, False), text)
            self.assertIn(why, line["plain"])

    def test_a_commit_found_in_git_and_through_its_pull_request_counts_once(self):
        self.write(".garura/core/config.yaml", "platform: github\n")
        raw = {"number": 50, "title": "Book a visit", "body": "Closes #42", "url": "u", "state": "MERGED", "isDraft": False,
               "mergeable": "UNKNOWN", "reviewDecision": "", "headRefName": "feature/42-x", "headRefOid": "abc", "baseRefName": "main",
               "mergeCommit": {"oid": self.sha["first"]},
               "comments": [{"author": {"login": "bot"}, "body": REVIEW, "createdAt": "t", "authorAssociation": "MEMBER"}]}
        other = dict(raw, number=51, body="Closes #43. Found while #42 was built.", headRefName="fix/43-list", mergeCommit={"oid": self.sha["mention"]})
        for args in (["--issue", "42"], ["--commits", self.sha["first"] + ".." + self.sha["closes"]]):
            _, data, _ = self.collect(Fake({"50": raw, "51": other}, listed=[raw, other]), *args)
            self.assertEqual(self.subjects(data).count("feat: book a visit (#42) (#50)"), 1)
            self.assertEqual("fix: the clinic list (#43) (#51)" in self.subjects(data), args[0] == "--commits")

    def test_a_tracker_out_of_reach_is_tried_once_over_a_range_and_said_once(self):
        self.write(".garura/core/config.yaml", "platform: github\n")
        calls = []

        def down(argv):
            if argv[0] == "git":
                return Fake({})(argv)
            calls.append(argv)
            return 1, "", "could not connect to the host"
        _, data, line = self.collect(down, "--commits", self.sha["first"] + ".." + self.sha["last"])
        self.assertEqual(len(self.subjects(data)), 5)
        self.assertEqual(len([c for c in calls if c[1] == "pr"]), 1)
        self.assertEqual(sum("No pull request could be read" in p for p in line["problems"]), 1)

    # --- a range of issues (#1295) ----------------------------------------------------------------------

    def test_a_range_of_issues_reads_the_commits_of_each_and_is_kept_under_the_newest(self):
        for typed in ("42-44", "#42-#44", "44,42..43"):
            with self.subTest(typed):
                code, data, _ = self.collect(Fake({}), "--issues", typed)
                self.assertEqual((code, data["issues"], data["home"]), (0, [42, 43, 44], 44))
                self.assertEqual(len(self.subjects(data)), 5)
        _, data, _ = self.collect(Fake({}), "--issues", "43,42")
        self.assertEqual((data["issues"], data["home"], len(self.subjects(data))), ([42, 43], 42, 4))  # the work on #42 landed last
        _, data, _ = self.collect(Fake({}), "--issues", "42-43", "--issue", "43")
        self.assertEqual(data["home"], 43)

    def test_an_issue_of_the_range_where_nothing_landed_is_named_and_the_notes_of_each_are_read(self):
        self.write(".garura/project/issues/43/context/sources/brief.md", "GIVENFORTYTHREE sort by name.\n")
        _, data, line = self.collect(Fake({}), "--issues", "40-43")
        self.assertEqual(data["issues"], [42, 43])
        self.assertIn("GIVENFORTYTHREE", json.dumps(data))
        self.assertTrue(any(p.startswith("Nothing landed for #40, #41") for p in line["problems"]), line["problems"])
        for i in ("80", "90"):
            self.write(".garura/project/issues/%s/context/sources/brief.md" % i, "Patients move a visit.\n")
        self.assertEqual(self.collect(Fake({}), "--issues", "90,80")[1]["home"], 90)  # notes alone are kept under the newest too
        code, _, line = self.collect(Fake({}), "--issues", "91-92")
        self.assertEqual((code, line["ok"]), (2, False))

    def test_a_number_of_the_range_that_is_a_pull_requests_brings_in_no_other_work(self):
        self.write(".garura/core/config.yaml", "platform: github\n")
        self.save("alone", "chore: dust (#53)", ("app/dust.py", "1"))
        raw = {"number": 53, "title": "chore: dust", "body": "", "url": "u", "state": "MERGED", "isDraft": False, "mergeable": "UNKNOWN", "reviewDecision": "",
               "headRefName": "dust", "headRefOid": "abc", "baseRefName": "main", "mergeCommit": {"oid": self.sha["alone"]}, "comments": []}
        _, data, _ = self.collect(Fake({"53": raw}), "--issues", "42,53")
        self.assertEqual(data["issues"], [42])
        self.assertNotIn("chore: dust (#53)", self.subjects(data))
        self.assertTrue(any("#53 is the number of a pull request" in p for p in data["problems"]), data["problems"])

    def test_a_range_that_names_no_issues_says_how_to_write_one(self):
        for typed in ("soon", "44-42", "PAY-7..ABC-9", "1-5000"):
            code, _, line = self.collect(Fake({}), "--issues", typed)
            self.assertEqual((code, line["ok"]), (2, False), typed)
            self.assertIn("12-15,18", line["plain"])
        here = os.getcwd()
        self.addCleanup(os.chdir, here)
        os.chdir(self.root)  # what an issue is called is read from the settings of the folder at hand
        self.write(".garura/core/config.yaml", "tracker:\n  platform: local\n  issues: jira\njira:\n  project: PAY\n")
        self.assertEqual(cli.parse_issues("PAY-7..PAY-9,PAY-12"), ["PAY-7", "PAY-8", "PAY-9", "PAY-12"])

    def test_the_scope_of_a_range_of_issues_is_what_the_tech_lead_collects_from(self):
        scope = os.path.join(self.root, "scope.json")
        buf = io.StringIO()
        with redirect_stdout(buf):
            cli.main(["--scope", "--issues", "42-43", "--repo", self.root, "--out", scope], run=Fake({}))
        self.assertEqual(json.loads(buf.getvalue())["issues"], [42, 43])
        _, data, _ = self.collect(Fake({}), "--from-scope", scope)
        self.assertEqual((data["issues"], len(self.subjects(data))), ([42, 43], 4))

    def test_what_a_person_gave_or_a_record_says_of_the_hidden_eval_is_no_fact(self):
        names_it = "HIDDENWORDS .garura/project/issues/42/evidence/eval/fn-book.feature expects a refusal.\n"
        self.write(self.ISSUE + "context/sources/brief.md", "KEPTWORDS patients move a visit themselves.\n\n" + names_it)
        self.write(self.ISSUE + "context/decisions/003-clock.md", "# ADR 003\n\nKEPTRECORD read one clock.\n")
        self.write(self.ISSUE + "context/decisions/004-refusal.md", "# ADR 004\n\n" + names_it)
        with open(os.path.join(self.root, self.ISSUE, "context/decisions/005-old.md"), "wb") as fh:
            fh.write(b"# ADR 005\n\ncaf\xe9\n")
        _, data, line = self.collect(Fake({}), "--issue", "42")
        said = json.dumps(data["evidence"])
        for words in ("KEPTWORDS", "KEPTRECORD"):
            self.assertIn(words, said)
        self.assertNotIn("HIDDENWORDS", said)
        self.assertTrue(any("005-old.md" in p for p in line["problems"]), line["problems"])  # one file that is no text stops nothing

    def test_a_decision_record_kept_with_the_issue_is_a_fact(self):
        self.write(self.ISSUE + "context/decisions/003-clock.md", "# ADR 003\n\nRECORDWORDS read one clock.\n")
        self.write(self.ISSUE + "evidence/eval/adr/001-x.md", "EVALSECRET\n")
        _, data, _ = self.collect(Fake({}), "--issue", "42")
        (fact,) = self.kinds(data)["record"]
        self.assertIn("RECORDWORDS", fact["text"])
        self.assertNotIn("EVALSECRET", json.dumps(data))

    def test_an_old_record_the_tracker_cannot_read_does_not_stop_the_collection(self):
        self.write(self.ISSUE + "review/pr.json", '{"number": 7, "branch": "feature/42-x", "state": "merged"}')
        code, data, _ = self.collect(Fake({}), "--issue", "42")
        self.assertEqual((code, len(self.subjects(data))), (0, 3))

    def keep_notes(self):
        self.write(self.ISSUE + "context/grounding-questions.md", NOTES)
        self.write(self.ISSUE + "context/answers/U-1.md", "# An answer\n\n## Answer\nA reminder goes out a day before.\n\n## Sources\nnone\n")
        self.write(self.ISSUE + "context/answers/U-2.md", "## Answer\nNOTAPPROVED\n")
        update = {"status": "applied", "decided_by": "the owner", "requested_by": "tech-lead", "missing": "When is a reminder sent?",
                  "target_path": "42/context/answers/U-1.md"}
        self.write(self.ISSUE + "review/context-updates/U-1.json", json.dumps(update))
        self.write(self.ISSUE + "review/context-updates/U-2.json", json.dumps(dict(update, status="waiting", target_path="42/context/answers/U-2.md")))
        self.write(self.ISSUE + "context/asked/tech-lead.json", json.dumps({"asked": [{"unanswered": ["Which region?"], "sections": ["PRACTICE"]}]}, indent=1))
        self.write(self.ISSUE + "context/design-tech/corrections.md", '# What you said, in full\n\n- 2026-12-20 10:00, on the last page: "Use one\nstore."\n'
                   '- 2026-12-20 11:00, on the last page: "Say why."\n')

    def test_the_questions_answers_and_corrections_are_facts_with_their_file_and_line(self):
        self.keep_notes()
        _, data, line = self.collect(Fake({}), "--issue", "42")
        k = self.kinds(data)
        self.assertEqual([(e["text"], e["line"]) for e in k["question"]], [
            ("Asked: Where are the visits kept? The person answered: In Postgres, the clinics share them.", 3),
            ("Asked: How long is a slot? Nobody answered; proposed: 15 minutes.", 13)])
        self.assertEqual([e["text"] for e in k["answer"]], ["Asked: When is a reminder sent? Approved answer: A reminder goes out a day before."])
        self.assertEqual([e["text"] for e in k["unanswered"]], ["The tech lead asked, and nothing in the context answered: Which region?"])
        self.assertEqual([e["line"] for e in k["correction"]], [3, 5])
        self.assertIn("Use one\nstore.", k["correction"][0]["text"])
        self.assertTrue(all(e["path"].startswith(self.ISSUE + "context/") for kind in ("question", "answer", "unanswered", "correction") for e in k[kind]))
        self.assertNotRegex(json.dumps(data), "NOTAPPROVED|PRACTICE")
        self.assertNotIn("short-term context", " ".join(line["problems"]))

    def test_nothing_of_the_hidden_eval_is_ever_collected(self):
        self.keep_notes()
        self.write(self.ISSUE + "evidence/eval/fn-book.feature", "EVALSECRET")
        self.write(self.ISSUE + "context/asked/eval-engineer.json", json.dumps({"asked": [{"unanswered": ["EVALSECRET"]}]}))
        self.write(self.ISSUE + "context/answers/U-3.md", "## Answer\nEVALSECRET\n")
        self.write(self.ISSUE + "review/context-updates/U-3.json", json.dumps({"status": "applied", "decided_by": "the owner", "missing": "x",
                   "requested_by": "eval-engineer (shape-work)", "target_path": "42/context/answers/U-3.md"}))
        for command in ("shape-work", "validate-work"):
            self.write(self.ISSUE + "context/%s/corrections.md" % command, '- 2026-12-20 10:00, on the last page: "EVALSECRET"\n')
        self.write(self.ISSUE + "context/shape-work/handoffs.json", '{"forms": "EVALSECRET"}')
        os.makedirs(os.path.join(self.root, self.ISSUE, "context/design-ux"))
        self.write(self.ISSUE + "evidence/eval/corrections.md", '- 2026-12-20 10:00, on the last page: "EVALSECRET"\n')
        os.symlink(os.path.join(self.root, self.ISSUE, "evidence/eval/corrections.md"), os.path.join(self.root, self.ISSUE, "context/design-ux/corrections.md"))
        for args in (["--issue", "42"], ["--commits", self.sha["first"] + ".." + self.sha["last"]]):
            _, data, _ = self.collect(Fake({}), *args)
            self.assertTrue(self.kinds(data)["question"])
            self.assertNotIn("EVALSECRET", json.dumps(data))

    def change(self):
        with open(os.path.join(self.root, "change.diff"), encoding="utf-8") as fh:
            return fh.read()

    def test_each_file_the_work_changed_is_one_fact_with_its_whole_change(self):
        self.save("docs", "docs: how (#42) (#53)", ("docs/how.md", "Book with app/book.py.\n"), ("package-lock.json", "{}\n"), ("CHANGELOG.md", "- x\n"),
                  (".garura/product/product/book.md", "# Book\n"), (".garura/core/tools/x.py", "x\n"))
        _, data, line = self.collect(Fake({}), "--issue", "42")
        files = {e["path"]: e for e in self.kinds(data)["file"]}
        self.assertEqual(sorted(files), ["app/book.py", "app/remind.py", "app/slot.py"])
        self.assertEqual((files["app/book.py"]["issues"], files["app/book.py"]["source"]), ([42], "commit " + self.sha["first"][:12]))
        self.assertIn("1 lines added and 1 taken away", files["app/book.py"]["text"])
        self.assertIn("+++ b/app/book.py\n@@ -1 +1 @@\n-0\n", self.change())
        self.assertNotIn("tidy", self.change())  # another issue's file
        self.assertIn("3 changed files", line["read"])

    def test_a_big_range_hands_over_what_most_issues_changed_and_says_what_it_left_out(self):
        self.save("again", "feat: slots (#44) (#54)", ("app/slot.py", "2"))
        most, cli.MOST_CHANGE = cli.MOST_CHANGE, 400
        self.addCleanup(setattr, cli, "MOST_CHANGE", most)
        _, data, line = self.collect(Fake({}), "--commits", self.sha["first"] + ".." + self.sha["again"])
        facts = self.kinds(data)["file"]
        self.assertEqual(len(facts), 5)  # what is left out is a fact too, and says that it was only named
        files = [e for e in facts if e.get("read") != "named"]
        self.assertEqual((files[0]["path"], files[0]["issues"]), ("app/slot.py", [42, 44]))
        self.assertLessEqual(len(self.change()), 400)
        self.assertGreater(data["left_out"], 0)
        (said,) = [p for p in line["problems"] if "of the 5 changed files are left out" in p]
        with open(os.path.join(self.root, "left-out.md"), encoding="utf-8") as fh:
            named = fh.read()
        gone = {"app/book.py", "app/list.py", "app/slot.py", "app/remind.py", "app/tidy.py"} - {e["path"] for e in files}
        self.assertEqual(len(gone), data["left_out"])
        for path in gone:  # each one is named: a few in the line, and all of them in the file it links
            self.assertIn("- %s\n" % path, named)
        self.assertIn(sorted(gone)[0], said)
        self.assertIn("left-out.md", said)

    # --- a change that is larger than one run may read ---------------------------------------------------

    ROOM = 200000  # the characters one run hands over at most

    @staticmethod
    def code(size, name, head=""):
        """A file of about `size` characters in which every line is its own."""
        line = "%s_%05d = 'a line that fills the file up to its size'\n"
        return head + "".join(line % (name, i) for i in range(size // len(line % (name, 0))))

    def handed(self):
        """{path: its part of the change that is handed over}, in the order it is handed over."""
        parts = re.split(r"(?m)^(?=diff --git )", self.change())
        return {re.match(r"diff --git a/(\S+)", x).group(1): x for x in parts if x.startswith("diff --git ")}

    def files_of(self, data):
        return {e["path"]: e for e in self.kinds(data)["file"]}

    def many(self, pattern, count, size, **more):
        return [(pattern % n, self.code(size, "row%d" % n, **more)) for n in range(count)]

    def test_defect_fn_collect_what_happened_the_file_all_others_use_is_handed_over_before_them(self):
        self.save("old", "chore: a calendar (#44)", ("app/calendar_view.py", "from app.visit_dates import read_visit_date\n"))
        use = "from app.visit_dates import read_visit_date\n\n"
        self.save("large", "feat: dates (#70)", ("app/visit_dates.py", self.code(30000, "date", "def read_visit_date(text):\n    return text\n\n")),
                  *self.many("app/screen_%02d.py", 40, 7000, head=use))
        _, data, _ = self.collect(Fake({}), "--issue", "70")
        handed, facts = self.handed(), self.files_of(data)
        self.assertIn("app/visit_dates.py", handed)
        self.assertEqual(list(handed)[0], "app/visit_dates.py")
        self.assertGreater(len(handed), 15)
        self.assertLessEqual(len(self.change()), self.ROOM)
        self.assertEqual(facts["app/visit_dates.py"].get("used_by"), 41)  # the 40 of this change, and one that was there before
        self.assertEqual(facts["app/screen_07.py"]["used_by"], 0)

    def test_defect_fn_collect_what_happened_a_file_that_others_use_comes_before_a_file_that_two_issues_changed(self):
        """A new file that others use comes first, then the files by how many use them, then by how many issues changed them."""
        def users(module, count):
            return [("app/%s_user_%02d.py" % (module, n), "from app.%s import read_it\n" % module) for n in range(count)]
        read_it = "def read_it(text):\n    return text\n\n"
        self.save("old", "chore: the parts (#44)", ("app/opening_hours.py", read_it), ("app/clinic_names.py", read_it),
                  *users("opening_hours", 12), *users("clinic_names", 6), *users("visit_dates", 3))
        self.save("wide", "feat: screens (#70) (#71) (#80)", *self.many("app/screen_%02d.py", 40, 6000))
        self.save("used", "feat: dates (#72) (#81)", ("app/visit_dates.py", self.code(12000, "date", read_it)), ("app/a_note.py", "note = 1\n"),
                  ("app/opening_hours.py", self.code(12000, "hour", read_it)), ("app/clinic_names.py", self.code(12000, "name", read_it)))
        _, data, _ = self.collect(Fake({}), "--commits", self.sha["wide"] + ".." + self.sha["used"])
        facts, order = self.files_of(data), list(self.handed())
        self.assertEqual(order[:3], ["app/visit_dates.py", "app/opening_hours.py", "app/clinic_names.py"])
        self.assertTrue(order[3].startswith("app/screen_"), order[3])  # nobody uses these: two issues changed them, one changed the note
        self.assertEqual((facts["app/screen_00.py"]["issues"], facts["app/visit_dates.py"]["issues"]), ([70, 71], [72]))
        self.assertLessEqual(len(self.change()), self.ROOM)

    def test_defect_fn_collect_what_happened_a_quarter_of_the_room_is_kept_for_tests_the_new_ones_first(self):
        self.save("before", "chore: tests (#44)", *[("tests/test_a_%02d.py" % n, "old = 1\n") for n in range(20)])
        self.save("large", "feat: screens (#70)", *self.many("app/screen_%02d.py", 40, 7000), *self.many("tests/test_a_%02d.py", 20, 3800),
                  *self.many("tests/test_z_%02d.py", 10, 4200))
        self.collect(Fake({}), "--issue", "70")
        handed = self.handed()
        tests = sum(len(x) for path, x in handed.items() if path.startswith("tests/"))
        self.assertEqual([n for n in range(10) if "tests/test_z_%02d.py" % n not in handed], [])  # every new test
        self.assertGreater(tests, 44000)
        self.assertLess(tests, 58000)
        self.assertGreater(len(self.change()) - tests, 135000)
        self.assertLessEqual(len(self.change()), self.ROOM)

    def test_defect_fn_collect_what_happened_the_room_that_few_tests_leave_goes_to_the_other_files(self):
        self.save("large", "feat: screens (#70)", *self.many("app/screen_%02d.py", 40, 7000), ("tests/test_z.py", self.code(2000, "z")))
        _, data, _ = self.collect(Fake({}), "--issue", "70")
        self.assertIn("tests/test_z.py", self.handed())
        self.assertGreater(len(self.change()), 185000)
        self.assertLessEqual(len(self.change()), self.ROOM)
        self.assertEqual(self.files_of(data)["tests/test_z.py"].get("read"), "whole")

    def test_defect_fn_collect_what_happened_room_that_is_left_goes_to_the_files_again_the_most_used_first(self):
        used = ["app/zone_%d.py" % n for n in range(3)]  # last by name, and each used by others
        read_it = "def read_it(text):\n    return text\n\n"
        self.save("old", "chore: the users (#44)", *[("app/user_%d_%d.py" % (n, i), "from app.zone_%d import read_it\n" % n) for n in range(3) for i in range(9 - 2 * n)])
        self.save("large", "feat: zones (#70)", *self.many("app/screen_%02d.py", 38, 7000), *self.many("app/zone_%d.py", 3, 7000, head=read_it))
        _, data, _ = self.collect(Fake({}), "--issue", "70")
        facts, handed = self.files_of(data), self.handed()
        self.assertGreater(len(self.change()), 185000)
        self.assertLessEqual(len(self.change()), self.ROOM)
        self.assertEqual(list(handed)[:3], used)
        self.assertEqual([facts[path]["read"] for path in used], ["whole"] * 3)
        self.assertEqual(facts[list(handed)[-1]]["read"], "part")  # the room ends at the files nobody else uses

    def test_defect_fn_collect_what_happened_a_page_of_the_product_model_is_not_named_and_not_handed_over(self):
        page = ".garura/product/product/book.md"
        self.save("page", "docs: the model (#70)", (page, "# Book\nWORDSOFTHEPAGE\n"), ("app/more.py", "more = 1\n"))
        _, data, _ = self.collect(Fake({}), "--issue", "70")
        self.assertEqual({p: e["read"] for p, e in self.files_of(data).items()}, {"app/more.py": "whole"})
        self.assertEqual(list(self.handed()), ["app/more.py"])
        self.assertNotIn(page, json.dumps(data["evidence"]))
        self.assertNotIn("WORDSOFTHEPAGE", self.change())

    def test_defect_fn_collect_what_happened_every_changed_file_is_a_fact_that_says_how_it_was_read_and_who_uses_it(self):
        files = [("app/long_table.py", self.code(60000, "long", "from app.visit_kinds import visit_kinds\n\n\ndef visit_table():\n    pass\n\n")),
                 ("app/visit_kinds.py", "def visit_kinds():\n    return ['first', 'again']\n"), *self.many("app/screen_%03d.py", 120, 7000), ("app/tiny_part.py", "from app.long_table import visit_table\n")]
        self.save("large", "feat: screens (#70)", *files, ("deploy/prod.env", "TOKEN=1\n"))
        _, data, _ = self.collect(Fake({}), "--issue", "70")
        facts, handed = self.files_of(data), self.handed()
        self.assertEqual(sorted(facts), sorted(path for path, _ in files))  # and not the file that is named like a secret
        for path, text in files:
            fact, last = facts[path], text.splitlines()[-1]
            self.assertIsInstance(fact.get("used_by"), int, path)
            seen = "named" if path not in handed else "whole" if "+" + last in handed[path] else "part"
            self.assertEqual(fact["read"], seen, path)
        self.assertEqual({e["read"] for e in facts.values()}, {"whole", "part", "named"})
        self.assertEqual((facts["app/long_table.py"]["used_by"], facts["app/tiny_part.py"]["used_by"]), (1, 0))

    def test_defect_a_changed_file_that_others_use_is_given_with_its_description_and_never_with_a_password_in_it(self):
        words, hidden = "Opening times of a clinic, by the day of the week.", "s3cretvalue9x"
        rows = "".join("ROW_%02d = %d\n" % (n, n) for n in range(45))
        old = '"""%s"""\ndb_password = "%s"\n' % (words, hidden) + rows
        alone = '"""A page nobody opens from another file."""\n' + rows
        self.save("old", "chore: the times (#44)", ("app/clinic_times.py", old + "LAST = 1\n"), ("app/lonely_page.py", alone + "LAST = 1\n"),
                  ("app/week_view.py", "from app.clinic_times import LAST\n"))
        self.save("late", "feat: one more (#70)", ("app/clinic_times.py", old + "LAST = 2\n"), ("app/lonely_page.py", alone + "LAST = 2\n"))
        _, data, _ = self.collect(Fake({}), "--issue", "70")
        facts, given = self.files_of(data), self.change()
        self.assertEqual((facts["app/clinic_times.py"]["used_by"], facts["app/lonely_page.py"]["used_by"]), (1, 0))
        self.assertIn("+LAST = 2", self.handed()["app/clinic_times.py"])
        self.assertIn(words, given)
        self.assertNotIn(hidden, given + json.dumps(data))
        self.assertNotIn("How app/lonely_page.py starts today", given)
        self.assertNotIn("A page nobody opens", given)

    def test_defect_work_on_a_branch_that_is_not_the_default_one_says_who_uses_its_new_file_and_hands_it_over_first(self):
        """The remote's default branch is main; the team works on develop, and the pull request landed there."""
        git(self.root, "update-ref", "refs/remotes/origin/main", "main")
        git(self.root, "symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/main")
        git(self.root, "checkout", "-q", "-b", "develop")
        self.write(".garura/core/config.yaml", "platform: github\n")
        self.save("landed", "feat: dates (#70) (#81)", ("app/visit_dates.py", self.code(3000, "date", "def read_visit(text):\n    return text\n\n")),
                  *[("app/a_%s.py" % n, "from app.visit_dates import read_visit\n") for n in ("booking", "calendar", "reminder")])
        pr = dict(TestCollect.pr(self, 81, merge=False), mergeCommit={"oid": self.sha["landed"]}, body="Closes #70", headRefName="feature/70-dates", baseRefName="develop")
        for args in (["--commits", self.sha["landed"]], ["--issue", "70"]):
            with self.subTest(args[0]):
                _, data, _ = self.collect(Fake({"81": pr}, listed=[pr]), *args)
                self.assertEqual({p: e["used_by"] for p, e in self.files_of(data).items()},
                                 {"app/visit_dates.py": 3, "app/a_booking.py": 0, "app/a_calendar.py": 0, "app/a_reminder.py": 0})
                self.assertEqual(list(self.handed())[0], "app/visit_dates.py")

    def used_beside_one_real_user(self, *also):
        """How many files are said to use app/visit_dates.py, which one file imports, when the paths of `also` are tracked too."""
        git(self.root, "add", "-f", *also)
        self.save("old", "chore: a view (#44)", ("app/day_view.py", "from app.visit_dates import read_visit\n"))
        for path in also:
            self.assertIn(path, git(self.root, "ls-files").splitlines())
        self.save("dates", "feat: dates (#70)", ("app/visit_dates.py", "def read_visit(text):\n    return text\n"))
        _, data, _ = self.collect(Fake({}), "--issue", "70")
        return self.files_of(data)["app/visit_dates.py"]["used_by"]

    def test_never_a_file_named_like_a_secret_counts_as_a_user_of_the_file_it_names(self):
        self.write(".env", "DATES=app/visit_dates.py\n")
        self.assertEqual(self.used_beside_one_real_user(".env"), 1)

    def test_never_a_link_counts_as_a_user_of_the_file_it_leads_to(self):
        self.link("app/latest", "visit_dates.py")
        self.assertEqual(self.used_beside_one_real_user("app/latest"), 1)

    def test_what_an_earlier_run_of_this_command_left_is_no_fact_of_the_work(self):
        """The person's "nothing to learn" on #1194 came back as an approval, and the analyst's own questions as unanswered."""
        self.write(self.ISSUE + "context/asked/lessons-analyst.json", json.dumps({"asked": [{"unanswered": ["OWNWORDS"]}]}))
        self.write(self.ISSUE + "context/asked/tech-lead.json", json.dumps({"asked": [  # the tech lead asks for the design too, before the work lands
            {"at": "2020-01-01T00:00:00Z", "unanswered": ["DESIGNWORDS"]}, {"at": "2099-01-01T00:00:00Z", "unanswered": ["OWNWORDS"]}]}))
        self.write(self.ISSUE + "evidence/learn-work-20261224-0928.md", "# /learn-work\n\nVerdict: OWNWORDS\n## Left open\n- OWNWORDS\n")
        self.write(self.ISSUE + "evidence/approvals.md", '- 2026-12-24T04:04:44Z, /learn-work, the owner: "OWNWORDS nothing to learn"\n'
                   '- 2026-12-23T04:04:44Z, /shape-work, the owner: "yes, build it"\n')
        _, data, _ = self.collect(Fake({}), "--issue", "42")
        self.assertNotIn("OWNWORDS", json.dumps(data))
        self.assertIn("DESIGNWORDS", json.dumps(data))
        self.assertEqual(len(self.kinds(data)["approval"]), 1)

    def test_a_hidden_eval_that_was_committed_is_in_no_change_that_is_handed_over(self):
        self.save("eval", "docs(plan): the plan (#42) (#55)", (self.ISSUE + "evidence/eval/fn-book.feature", "EVALSECRET"), ("tools/eval/case.txt", "EVALSECRET"),
                  (self.ISSUE + "specs/plan.md", "EVALSECRET"))
        for args in (["--issue", "42"], ["--commits", self.sha["first"] + ".." + self.sha["eval"]]):
            _, data, _ = self.collect(Fake({}), *args)
            self.assertNotIn("EVALSECRET", json.dumps(data) + self.change())
            self.assertNotIn("eval", " ".join(e.get("path", "") for e in data["evidence"]))

    def test_what_an_earlier_run_committed_is_no_fact_of_the_work(self):
        self.save("learned", "docs(learn): lessons of #42 (#60)\n\nOWNWORDS", (".garura/product/product/book.md", "OWNWORDS\n"),
                  (".garura/product/product/sources/learned-42-2026-12-24.md", "OWNWORDS\n"), ("docs/adr/002-x.md", "OWNWORDS\n"))
        self.save("with", "feat: more (#42) (#61)", ("app/more.py", "1"), (".garura/product/product/sources/learned-42-2026-12-25.md", "OWNWORDS\n"))
        for args in (["--issue", "42"], ["--commits", self.sha["first"] + ".." + self.sha["with"]]):
            _, data, _ = self.collect(Fake({}), *args)
            self.assertNotIn("OWNWORDS", json.dumps(data) + self.change())
            self.assertIn("app/more.py", [e["path"] for e in self.kinds(data)["file"]])

    def test_a_link_brings_in_nothing_from_elsewhere(self):
        outside = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, outside)
        secret = os.path.join(outside, "notes.md")
        with open(secret, "w") as fh:
            fh.write('## Left open\n- OUTSIDE\nVerdict: OUTSIDE\n- Decided: OUTSIDE\n- 2026-12-23T04:04:44Z, /shape-work, the owner: "OUTSIDE"\n## To set up\n- OUTSIDE\napp/book.py OUTSIDE\n')
        self.write(self.ISSUE + "evidence/eval/fn-book.feature", "- Decided: EVALSECRET\n")
        links = [self.ISSUE + "evidence/" + n for n in ("build-work-20261210-0900.md", "by-hand-20261210-0900.md", "approvals.md", "merge-work-20261210-0900.md")]
        for rel in links + [self.ISSUE + "review/accepted.md", ".garura/product/arch/CONSTRAINTS.md", "docs/linked.md", "app/link.py"]:
            self.link(rel, secret)
        self.link(self.ISSUE + "evidence/by-hand-20261211-0900.md", os.path.join(self.root, self.ISSUE, "evidence/eval/fn-book.feature"))
        git(self.root, "add", "app/link.py")
        git(self.root, "commit", "-q", "-m", "feat: a link (#42) (#62)")
        _, data, _ = self.collect(Fake({}), "--issue", "42")
        said = json.dumps(data) + self.change()
        self.assertNotRegex(said, "OUTSIDE|EVALSECRET|" + outside)
        self.assertNotIn("app/link.py", [e.get("path") for e in data["evidence"]])

    def link(self, rel, to):
        full = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        os.symlink(to, full)

    def test_no_secret_is_handed_over_also_one_that_was_taken_out_since(self):
        key = "AKIA" + "ABCDEFGH12345678"
        block = "-----BEGIN RSA " + "PRIVATE KEY-----\nMIIBOgIBAAJBAKj34\nSECONDLINEOFIT\n-----END RSA " + "PRIVATE KEY-----\n"
        self.save("in", "feat: a key (#42) (#63)\n\nIt used password=hunter2hunter2 for a while.", ("app/conf.yaml", "db_password: s3cretvalue9\nregion: eu\n"),
                  ("app/aws.py", "k = '%s'\n" % key), ("app/tls.py", "pem = [\n" + block + "]\nafter = 1\n"), ("deploy/prod.env", "TOKEN=1\n"))
        self.save("out", "fix: no key (#42) (#64)", ("app/conf.yaml", "region: eu\n"), ("app/aws.py", "k = None\n"))
        _, data, _ = self.collect(Fake({}), "--issue", "42")
        said = json.dumps(data) + self.change()
        for part in (key, "s3cretvalue9", "MIIBOgIBAAJBAKj34", "SECONDLINEOFIT", "hunter2hunter2", "prod.env"):
            self.assertNotIn(part, said)
        for part in ("region: eu", "after = 1", "looks like a key or a password"):
            self.assertIn(part, self.change())

    def test_the_scope_says_the_issues_and_collects_nothing(self):
        code, data, line = self.collect(Fake({}), "--scope", "--commits", self.sha["first"] + ".." + self.sha["last"])
        self.assertEqual((code, line["issues"], data["home"]), (0, [42, 43, 44], 44))
        self.assertNotIn("evidence", data)
        self.assertFalse(os.path.exists(os.path.join(self.root, "change.diff")))
        self.write("scope.json", json.dumps(data))
        code, facts, line = self.collect(Fake({}), "--from-scope", "scope.json")
        self.assertEqual((code, len(self.subjects(facts)), line["issue_dir"]), (0, 5, data["issue_dir"]))

    def test_context_that_was_not_kept_is_said_once(self):
        _, _, line = self.collect(Fake({}), "--issue", "42")
        self.assertEqual(sum("No short-term context was kept for #42" in p for p in line["problems"]), 1)
        self.keep_notes()
        _, _, line = self.collect(Fake({}), "--commits", self.sha["first"] + ".." + self.sha["last"])
        self.assertEqual([p for p in line["problems"] if "hort-term" in p],
                         ["Short-term context was kept for #42 only; for the other issues the lessons rest on the commits."])

    def test_work_done_by_hand_is_read_as_keep_note_writes_it(self):
        import keep_note
        keep_note.keep(self.root, 42, ["Which clinics?"], ["All of them."], [("Decided", "one store, because the clinics share visits"),
                       ("Corrected", "no reminder on Sundays"), ("Left open", "the old export")])
        _, data, line = self.collect(Fake({}), "--issue", "42")
        k = self.kinds(data)
        self.assertEqual([e["text"] for e in k["question"]], ["Asked: Which clinics? The person answered: All of them."])
        self.assertEqual([e["text"] for e in k["decision"]], ["By hand, decided: one store, because the clinics share visits"])
        self.assertEqual([e["text"] for e in k["correction"]], ["By hand, corrected: no reminder on Sundays"])
        self.assertEqual([e["text"] for e in k["left-open"]], ["By hand, left open: the old export"])
        self.assertTrue(all(e["line"] and "/evidence/by-hand-" in e["path"] for e in k["decision"] + k["correction"] + k["left-open"]))
        self.assertNotIn("No short-term context", " ".join(line["problems"]))

    def test_corrections_kept_with_the_issue_are_read(self):
        self.write(self.ISSUE + "context/corrections/design-ux.md", '# What you said, in full\n\n- 2026-12-20 10:00, on the last page: "Bigger buttons."\n')
        self.write(self.ISSUE + "context/corrections/shape-work.md", '- 2026-12-20 10:00, on the last page: "EVALSECRET"\n')
        self.write(self.ISSUE + "evidence/by-hand-20261220-1000.md", "- Decided: see evidence/eval/fn-book.feature EVALSECRET\n")
        _, data, _ = self.collect(Fake({}), "--issue", "42")
        self.assertEqual([e["text"] for e in self.kinds(data)["correction"]], ['The person said, on the last page of /design-ux: "Bigger buttons."'])
        self.assertNotIn("EVALSECRET", json.dumps(data))

    def test_notes_without_an_issue_number_wait_until_the_person_says_whose_they_are(self):
        bare = ".garura/project/issues/_unfiled/"
        self.write(bare + "context/grounding-questions.md", NOTES)
        self.write(bare + "context/corrections/specify-product.md", '- 2026-12-20 10:00, on the last page: "Clinics, not shops."\n')
        self.write(bare + "context/asked/eval-engineer.json", json.dumps({"asked": [{"unanswered": ["EVALSECRET"]}]}))
        self.write(bare + "evidence/eval/fn-book.feature", "EVALSECRET")
        self.write(bare + "evidence/by-hand-20261220-1000.md", "- Decided: clinics share visits\n- Left open: [evidence/eval/a] EVALSECRET\n")
        _, data, line = self.collect(Fake({}), "--issue", "42")
        self.assertNotIn("question", self.kinds(data))
        self.assertNotIn("clinics share visits", json.dumps(data))
        self.assertEqual(sum("/learn-work #42 --unfiled" in p for p in line["problems"]), 1)
        _, data, line = self.collect(Fake({}), "--issue", "42", "--unfiled")
        k = self.kinds(data)
        self.assertEqual((len(k["question"]), len(k["correction"])), (2, 1))
        self.assertEqual([e["text"] for e in k["decision"]], ["By hand, decided: clinics share visits"])
        self.assertEqual({e["issue"] for e in k["question"] + k["correction"] + k["decision"]}, {42})
        self.assertNotIn("EVALSECRET", json.dumps(data))
        self.assertNotIn("are waiting", " ".join(line["problems"]))
        _, data, _ = self.collect(Fake({}), "--issue", "77", "--unfiled")  # nothing else is there to learn from
        self.assertFalse(data["empty"])

    def test_short_term_context_alone_is_something_to_learn_from(self):
        self.assertTrue(self.collect(Fake({}), "--issue", "60")[1]["empty"])
        self.write(".garura/project/issues/60/context/grounding-questions.md", NOTES)
        self.assertFalse(self.collect(Fake({}), "--issue", "60")[1]["empty"])

    def test_a_doc_is_no_fact_and_a_changed_decision_record_is_one(self):
        self.save("record", "docs: the record (#42) (#65)", ("docs/adr/001-files.md", "We keep visits in one file, app/book.py.\n"), ("docs/how.md", "Read app/book.py.\n"))
        _, data, _ = self.collect(Fake({}), "--issue", "42")
        self.assertEqual(self.kinds(data).get("drift", []), [])
        paths = [e.get("path") for e in data["evidence"]]
        self.assertIn("docs/adr/001-files.md", [e["path"] for e in self.kinds(data)["file"]])
        self.assertNotIn("docs/how.md", paths)
        self.assertNotIn("README.md", paths)

    def test_without_an_out_file_the_facts_go_to_the_folder_of_the_runs_issue(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = cli.main(["--commits", self.sha["first"] + ".." + self.sha["last"], "--repo", self.root], run=Fake({}))
        self.assertEqual(code, 0)
        self.assertTrue(os.path.isfile(os.path.join(self.root, ".garura/project/issues/44/context/learn-work/lessons-input.json")))


def merged_on_the_remote_alone(case, base="main"):
    """A home whose code is in repositories of its own. The work of PAY-200 has landed in web-app, by a colleague's clone; the team's
    own clone was fetched and not pulled, so its files are still the old ones. With another `base` than main, the work landed there: only the
    issue's record says so, the config names no base and the clone still takes main for the default. Gives (the home as test_code_apart makes it,
    the issue's folder)."""
    from test_code_apart import Team
    team, folder = Team(), ".garura/project/issues/PAY-200"
    case.addCleanup(team.doCleanups)
    team.setUp()
    clone, other = os.path.join(team.top, "web-app"), os.path.join(team.top, "colleague")
    team.write(clone, "app/opening_hours.py", '"""Opening hours of a shop."""\n' + OLD_ROWS + "LAST = 1\n")
    team.write(clone, "app/clinic_names.py", '"""Names of the shops."""\n' + OLD_ROWS + "LAST = 1\n")
    team.write(clone, "app/old_view.py", "from app.opening_hours import LAST\n")
    team.git(clone, "add", ".")
    team.git(clone, "commit", "-q", "-m", "feat: hours and names")
    team.git(clone, "push", "-q")
    team.git(team.top, "clone", "-q", os.path.join(team.host, "web-app.git"), other)
    if base != "main":
        with open(os.path.join(team.home, ".garura/core/config.yaml"), encoding="utf-8") as fh:
            config = fh.read()
        case.assertIn("    base: main\n", config)
        team.write(team.home, ".garura/core/config.yaml", config.replace("    base: main\n", ""))
        team.git(team.home, "commit", "-q", "-a", "-m", "chore: no base is set")
        team.git(clone, "remote", "set-head", "origin", "main")
        team.git(other, "checkout", "-q", "-b", base)
        team.git(other, "push", "-q", "-u", "origin", base)
    team.write(other, "app/visit_dates.py", "def read_visit(text):\n    return text.split('-')\n\n\n" + OLD_ROWS)
    for name in ("booking", "calendar", "reminder"):
        team.write(other, "app/a_%s.py" % name, "from app.visit_dates import read_visit\n")
    team.write(other, "app/calendar.py", "DAYS = 7\n")  # one plain word, which no other file uses
    team.write(other, "app/opening_hours.py", '"""Opening hours of a clinic."""\n' + OLD_ROWS + "LAST = 2\n")
    team.write(other, "app/clinic_names.py", '"""Names of the clinics."""\n' + OLD_ROWS + "LAST = 2\n")
    os.remove(os.path.join(other, "app/old_view.py"))
    team.write(other, "app/day_view.py", "from app.opening_hours import LAST\n")
    team.write(other, "app/week_view.py", "from app.opening_hours import LAST\nfrom app.clinic_names import ROW_01\n")
    team.git(other, "add", "-A")
    team.git(other, "commit", "-q", "-m", "feat: visits have dates")
    team.git(other, "push", "-q")
    team.git(clone, "fetch", "-q")
    merge = team.git(other, "rev-parse", "HEAD")
    team.write(team.home, folder + "/evidence/code/web-app.json", json.dumps({"repository": "web-app", "base": base, "landed": {"head": merge, "merge": merge}}))
    case.assertFalse(os.path.exists(os.path.join(clone, "app/visit_dates.py")))
    return team, folder


OLD_ROWS = "".join("ROW_%02d = %d\n" % (n, n) for n in range(45))


class TestCodeApartThatWasFetchedAndNotPulled(unittest.TestCase):
    """What landed is on the remote's main branch alone: it is told as it was merged, not as the team's clone happens to stand."""

    def setUp(self):
        team, folder = merged_on_the_remote_alone(self)
        team.script("l", "learn-work/scripts/collect_lessons_input.py", "--issue", "PAY-200", "--issue-dir", folder)
        with open(os.path.join(team.home, folder, "context/learn-work/lessons-input.json"), encoding="utf-8") as fh:
            self.facts = [e for e in json.load(fh)["evidence"] if e["kind"] == "file"]
        with open(os.path.join(team.home, folder, "context/learn-work/change.diff"), encoding="utf-8") as fh:
            self.given = fh.read()

    def test_a_range_of_issues_reads_what_each_ones_record_says_landed(self):
        team, folder = merged_on_the_remote_alone(self)
        with open(os.path.join(team.home, folder, "evidence/code/web-app.json"), encoding="utf-8") as fh:
            record = fh.read()
        team.write(team.home, folder.replace("PAY-200", "PAY-201") + "/evidence/code/web-app.json", record)
        team.script("l", "learn-work/scripts/collect_lessons_input.py", "--issues", "PAY-200..PAY-202")
        with open(os.path.join(team.home, folder.replace("PAY-200", "PAY-201"), "context/learn-work/lessons-input.json"), encoding="utf-8") as fh:
            data = json.load(fh)
        self.assertEqual((data["issues"], data["home"]), (["PAY-200", "PAY-201"], "PAY-201"))
        files = [e for e in data["evidence"] if e["kind"] == "file" and e["text"].startswith("app/visit_dates.py changed")]
        self.assertEqual([e["issues"] for e in files], [["PAY-200"]])  # one file is one fact, however many issues the same merge stands for

    def used_by(self, path):
        (fact,) = [e for e in self.facts if e["text"].startswith(path + " changed")]
        return fact["used_by"]

    def test_defect_a_new_file_that_the_merged_files_use_says_how_many_use_it(self):
        self.assertEqual(self.used_by("app/visit_dates.py"), 3)

    def test_defect_a_new_file_that_the_merged_files_use_is_handed_over_first(self):
        self.assertEqual(re.findall(r"(?m)^diff --git a/(\S+)", self.given)[0], "app/visit_dates.py")

    def test_defect_an_old_file_that_others_use_is_given_with_its_opening_and_its_users_as_merged(self):
        for path, users, now, before in (("app/opening_hours.py", 2, "Opening hours of a clinic.", "Opening hours of a shop."),
                                         ("app/clinic_names.py", 1, "Names of the clinics.", "Names of the shops.")):
            with self.subTest(path):
                self.assertEqual(self.used_by(path), users)
                self.assertIn("How %s starts today" % path, self.given)
                opening = self.given.split("How %s starts today" % path, 1)[1].split("diff --git ", 1)[0]
                self.assertIn(now, opening)
                self.assertNotIn(before, opening)


if __name__ == "__main__":
    unittest.main()
