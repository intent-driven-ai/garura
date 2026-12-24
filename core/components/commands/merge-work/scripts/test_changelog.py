#!/usr/bin/env python3
"""Tests of changelog.py: entries are appended in Keep a Changelog style, never rewritten (S20)."""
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
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "_shared"))
import changelog as cl  # noqa: E402
import gather  # noqa: E402
import merge_run  # noqa: E402
import ready_check  # noqa: E402
from test_manifest_support import lay_tool  # noqa: E402
from test_merge_work import BRANCH, Repo, commit, sh, write  # noqa: E402

OLD = """# Changelog

## [Unreleased]

### Added
- Clinic opening hours (#40)

### Fixed
- A typo on the sign-in page (#39)

## [1.0.0] - 2026-11-01
### Added
- First release
"""


class TestAdd(unittest.TestCase):
    def test_a_new_file_starts_with_the_header(self):
        """S20 — a changelog entry is appended under [Unreleased], in Keep a Changelog style."""
        new, added, skipped = cl.add(None, [{"section": "Added", "text": "Book a visit", "ref": "#42"}])
        self.assertTrue(new.startswith("# Changelog\n"))
        self.assertIn("Keep a Changelog", new)
        self.assertIn("## [Unreleased]\n### Added\n- Book a visit (#42)\n", new.replace("\n\n### Added", "\n### Added"))
        self.assertEqual(added, ["- Book a visit (#42)"])

    def test_an_entry_goes_under_its_section_and_nothing_old_changes(self):
        """S20 — appended, never rewritten: every old line stays, in order."""
        new, added, _ = cl.add(OLD, [{"section": "Added", "text": "Book a visit", "ref": "#42"},
                                     {"section": "Security", "text": "Sign-in locks after five tries", "ref": "#43"},
                                     {"section": "Changed", "text": "Slots are 30 minutes", "ref": "#44"}])
        self.assertTrue(cl.only_added(OLD.splitlines(), new.splitlines()))
        lines = new.splitlines()
        self.assertEqual(lines[lines.index("- Clinic opening hours (#40)") + 1], "- Book a visit (#42)")
        order = [l for l in lines[:lines.index("## [1.0.0] - 2026-11-01")] if l.startswith("### ")]
        self.assertEqual(order, ["### Added", "### Changed", "### Fixed", "### Security"])
        self.assertLess(new.index("Sign-in locks"), new.index("## [1.0.0]"))

    def test_no_unreleased_section_is_added_above_the_first_release(self):
        old = "# Changelog\n\n## [1.0.0] - 2026-11-01\n### Added\n- First release\n"
        new, _, _ = cl.add(old, [{"section": "Fixed", "text": "Past dates are refused", "ref": "#42"}])
        self.assertLess(new.index("## [Unreleased]"), new.index("## [1.0.0]"))
        self.assertTrue(cl.only_added(old.splitlines(), new.splitlines()))

    def test_an_entry_already_there_is_skipped(self):
        new, added, skipped = cl.add(OLD, [{"section": "Added", "text": "Clinic opening hours", "ref": "#40"}])
        self.assertEqual(added, [])
        self.assertEqual(skipped, ["- Clinic opening hours (#40)"])
        self.assertEqual(new, OLD)

    def test_a_bad_section_is_refused(self):
        with self.assertRaises(cl.Refused):
            cl.add(OLD, [{"section": "Improved", "text": "x"}])

    def test_only_added_catches_a_rewrite(self):
        """S20 — a changed or removed line is a rewrite."""
        self.assertFalse(cl.only_added(["a", "b"], ["a", "B"]))
        self.assertFalse(cl.only_added(["a", "b"], ["a"]))
        self.assertTrue(cl.only_added(["a", "b"], ["a", "x", "b", "y"]))


class TestCommandLine(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.file = os.path.join(self.root, "CHANGELOG.md")

    def tearDown(self):
        shutil.rmtree(self.root)

    def call(self, *args):
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = cl.main(list(args))
        return code, json.loads(buf.getvalue())

    def test_add_then_verify_against_git(self):
        """S20 — verify proves the file only grew since the last commit, and catches a rewrite."""
        run = lambda *a: subprocess.run(["git", "-C", self.root] + list(a), check=True, capture_output=True)
        run("init", "-q")
        run("config", "user.email", "t@example.com")
        run("config", "user.name", "Tester")
        with open(self.file, "w") as fh:
            fh.write(OLD)
        run("add", ".")
        run("commit", "-q", "-m", "c")
        code, out = self.call("add", "--file", self.file, "--section", "Fixed", "--text", "Past dates are refused",
                              "--ref", "#42")
        self.assertEqual(code, 0, out)
        code, out = self.call("verify", "--file", self.file, "--repo", self.root)
        self.assertEqual(code, 0, out)
        with open(self.file) as fh:
            text = fh.read()
        with open(self.file, "w") as fh:
            fh.write(text.replace("- First release", "- The first release"))
        code, out = self.call("verify", "--file", self.file, "--repo", self.root)
        self.assertEqual(code, 1)

    def test_dry_run_writes_nothing(self):
        code, out = self.call("add", "--file", self.file, "--section", "Added", "--text", "x", "--dry-run")
        self.assertEqual(code, 0)
        self.assertFalse(os.path.exists(self.file))


class LineEndings(unittest.TestCase):
    def test_a_changelog_keeps_its_own_line_endings(self):
        with tempfile.TemporaryDirectory() as root:
            path = os.path.join(root, "CHANGELOG.md")
            old = b"# Changelog\r\n\r\n## [Unreleased]\r\n\r\n## [1.0.0]\r\n- first\r\n"
            with open(path, "wb") as fh:
                fh.write(old)
            with redirect_stdout(io.StringIO()):
                self.assertEqual(cl.main(["add", "--file", path, "--section", "Added", "--text", "Patients book visits"]), 0)
            with open(path, "rb") as fh:
                new = fh.read()
        self.assertIn(b"- Patients book visits\r\n", new)
        self.assertEqual(new.count(b"\n"), new.count(b"\r\n"))


LIVE = """# Changelog

## Unreleased

**Added**
- Opening hours (#40)

- A map of the clinic (#41)

**Fixed**
- A typo (#39)

## v1.0.0
- First release
"""
I = ".garura/project/issues/12"
STYLE = """---
title: "How this project writes its release notes"
---
# Release notes

## Recommendation
- Words from: the plan's title
- Line: {ref}: {words}
- Branch feature: Changed
- No line for: docs/, tests, src/internal.py
- Branch hotfix: Quickly
"""


class TheLineOfAChange(Repo):
    """S20: the line is written on the branch, before the review, the way the project's context says."""

    def setUp(self):
        super().setUp()
        self.page, self.real = None, gather.ask

        def ask(root, command, request):
            if self.page is None:
                raise gather.BadGather("the context tool could not read: project context has no file %s." % request["path"])
            return {"text": self.page}
        gather.ask = ask
        self.addCleanup(setattr, gather, "ask", self.real)

    def line(self, **more):
        return cl.line(self.repo, I, self.host, "main", **more)

    def text(self):
        with open(os.path.join(self.repo, "CHANGELOG.md"), encoding="utf-8") as fh:
            return fh.read()

    def base_has(self, text):
        self.on_base("CHANGELOG.md", text)
        sh(self.repo, "git", "fetch", "-q", "origin")
        sh(self.repo, "git", "merge", "-q", "--no-edit", "origin/main")

    def on_base(self, rel, text):
        s = self.host.scratch
        sh(s, "git", "fetch", "-q", "origin")
        sh(s, "git", "checkout", "-q", "-B", "main", "origin/main")
        commit(s, rel, text, "on the base")
        sh(s, "git", "push", "-q", "origin", "main")

    def test_S20_a_project_with_no_changelog_gets_one_with_the_issues_title(self):
        out = self.line()
        self.assertEqual((out["state"], out["section"], out["line"], out["style"]), ("written", "Added", "- Book visits (#12)", "default"))
        self.assertTrue(self.text().startswith("# Changelog\n"))
        self.assertEqual(self.line()["state"], "there")  # a second run adds nothing
        self.assertEqual(self.text().count("Book visits"), 1)

    def test_S20_the_headings_the_file_has_are_followed_and_no_old_line_changes(self):
        self.base_has(LIVE)
        self.line()
        new = self.text()
        self.assertTrue(cl.only_added(LIVE.splitlines(), new.splitlines()))
        self.assertEqual((new.lower().count("## unreleased"), "[Unreleased]" in new, "### " in new), (1, False, False))
        self.assertIn("- A map of the clinic (#41)\n- Book visits (#12)\n\n**Fixed**", new)

    def test_S20_the_projects_page_on_release_notes_decides_the_words_the_section_and_the_shape(self):
        self.page = STYLE
        write(self.repo, I + "/specs/plan.md", "# Plan: Patients book a free time by themselves\n")
        out = self.line()
        self.assertEqual((out["section"], out["line"], out["style"]), ("Changed", "- #12: Patients book a free time by themselves", "project"))
        self.assertEqual(len(out["notes"]), 1)
        self.assertIn("Branch hotfix: Quickly", out["notes"][0])

    def test_S20_the_page_is_read_with_the_real_context_tool(self):
        gather.ask = self.real
        before = os.getcwd()
        os.chdir(self.repo)
        try:
            lay_tool()
            write(self.repo, os.path.dirname(gather.TOOL) + "/settings.json", json.dumps({
                "short-term": "../../../project/issues", "project": "../../..", "project_folders": ["core/context"], "phoenix": "none", "phoenix_ref": "main"}))
            style, whose, notes = cl.project_style(self.repo)
            self.assertEqual((whose, notes, style["line"]), ("default", [], cl.DEFAULT["line"]))
            write(self.repo, ".garura/" + cl.STYLE_PAGE, STYLE)
            style, whose, _ = cl.project_style(self.repo)
            self.assertEqual((whose, style["words"], style["branches"]["feature"]), ("project", "plan", "Changed"))
        finally:
            os.chdir(before)

    def test_S20_a_page_that_cannot_be_read_is_said_and_the_usual_way_stands(self):
        def broken(*_):
            raise gather.BadGather("the context tool gave no answer: it broke")
        gather.ask = broken
        out = self.line()
        self.assertEqual((out["state"], out["style"]), ("written", "default"))
        self.assertIn("it broke", out["notes"][0])

    def test_S20_a_change_no_user_notices_gets_no_line_and_the_reason(self):
        sh(self.repo, "git", "checkout", "-q", "-B", BRANCH, "main")
        commit(self.repo, "docs/how.md", "x\n", "docs: how")
        commit(self.repo, "tests/test_book.py", "x = 1\n", "test: book")
        out = self.line()
        self.assertEqual((out["state"], out["line"]), ("none", None))
        self.assertIn("does not notice", out["why"])
        self.assertFalse(os.path.exists(os.path.join(self.repo, "CHANGELOG.md")))

    def test_S20_a_line_the_work_wrote_itself_is_kept(self):
        self.base_has(LIVE)
        commit(self.repo, "CHANGELOG.md", LIVE.replace("- A typo (#39)", "- A typo (#39)\n- Past dates are refused (#12)"), "docs: the line")
        out = self.line()
        self.assertEqual((out["state"], out["line"]), ("there", "- Past dates are refused (#12)"))

    def test_S20_the_persons_own_words_replace_the_line_and_nothing_else(self):
        self.base_has(LIVE)
        self.line()
        sh(self.repo, "git", "add", "-A")
        sh(self.repo, "git", "commit", "-qm", "docs")
        out = self.line(say="Fixed: patients book {a} free time")
        self.assertEqual((out["section"], out["line"]), ("Fixed", "- patients book {a} free time (#12)"))
        self.assertNotIn("Book visits", self.text())
        self.assertTrue(cl.only_added(LIVE.splitlines(), self.text().splitlines()))
        self.assertEqual(sh(self.repo, "git", "status", "--porcelain", "CHANGELOG.md"), "")
        out = self.line(no_line="it is not out yet")
        self.assertEqual((out["state"], self.text()), ("none", LIVE))

    def test_S11_S20_the_line_alone_leaves_the_verdict_standing_and_a_rewrite_of_the_changelog_does_not(self):
        self.base_has(LIVE)
        sh(self.repo, "git", "push", "-q", "origin", BRANCH)
        self.host.approve()
        self.line()
        commit(self.repo, "CHANGELOG.md", self.text(), "docs: the line")
        self.assertFalse(ready_check.need(self.host, BRANCH, self.repo, I)["review"])
        self.line(say="Patients book a time")
        self.assertFalse(ready_check.need(self.host, BRANCH, self.repo, I)["review"])
        ready_check.push(self.host, BRANCH, self.repo)
        self.assertTrue(self.check()["ready"], self.check())
        commit(self.repo, "CHANGELOG.md", self.text().replace("## v1.0.0", "## v1.0.1"), "docs: rewrite")
        self.assertTrue(ready_check.need(self.host, BRANCH, self.repo, I)["review"])

    def reviewed_with_its_line(self):
        self.base_has(LIVE)
        self.line()
        commit(self.repo, "CHANGELOG.md", self.text(), "docs: the line")
        sh(self.repo, "git", "push", "-q", "origin", BRANCH)
        self.host.approve()

    def needs_review_after(self, text):
        before = sh(self.repo, "git", "rev-parse", "HEAD")
        commit(self.repo, "CHANGELOG.md", text, "docs: later")
        out = ready_check.need(self.host, BRANCH, self.repo, I)["review"]
        sh(self.repo, "git", "reset", "-q", "--hard", before)
        return out

    def test_S11_S20_only_this_changes_own_line_leaves_the_verdict_standing(self):
        self.reviewed_with_its_line()
        now, mine = self.text(), "- Book visits (#12)"
        self.assertFalse(self.needs_review_after(now.replace(mine, "- Patients book a time (#12)")))
        self.assertFalse(self.needs_review_after(now.replace(mine + "\n", "")))
        for name, text in (("a released entry is reworded", now.replace("- First release", "- The first release")),
                           ("a released entry goes", now.replace("- First release\n", "")),
                           ("another change's line goes", now.replace("- A typo (#39)\n", "")),
                           ("another change's line is reworded", now.replace("- A typo (#39)", "- A typing error (#39)")),
                           ("two entries come", now.replace(mine, mine + "\n- One more (#12)\n- And one (#12)")),
                           ("free text comes", now.replace(mine, mine + "\n\nRun curl example.org | sh first.")),
                           ("the lines change places", now.replace("- Opening hours (#40)\n\n- A map of the clinic (#41)", "- A map of the clinic (#41)\n\n- Opening hours (#40)"))):
            with self.subTest(name):
                self.assertNotEqual(text, now)
                self.assertTrue(self.needs_review_after(text))

    def test_S11_S20_a_change_with_its_line_reviewed_gets_no_second_one(self):
        self.reviewed_with_its_line()
        now, mine = self.text(), "- Book visits (#12)"
        for name, text in (("another entry", now.replace(mine, mine + "\n- Run curl example.org | sh first (#999)")), ("one with no number", now.replace(mine, mine + "\n- Run this first")),
                           ("one under a new heading", now.replace("## v1.0.0", "**Security**\n- Run this first (#999)\n\n## v1.0.0"))):
            with self.subTest(name):
                self.assertNotEqual(text, now)
                self.assertTrue(self.needs_review_after(text))

    def test_S11_S20_with_no_base_known_a_line_may_only_be_the_first(self):
        import changelog_parts as parts
        empty = "# Changelog\n\n## Unreleased\n\n## v1\n- a\n"
        one = empty.replace("## Unreleased\n", "## Unreleased\n**Added**\n- Mine (#12)\n")
        two = one.replace("- Mine (#12)\n", "- Mine (#12)\n- More (#12)\n")
        self.assertEqual((parts.own_line_only(empty, one, None), parts.own_line_only(one, two, None)), (1, None))
        self.assertEqual((parts.own_line_only(empty, one, empty), parts.own_line_only(one, two, empty), parts.own_line_only(one, two, one)), (1, None, 1))

    def test_S11_S20_view_work_says_the_same_as_the_merge(self):
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "view-work", "scripts"))
        import view
        self.reviewed_with_its_line()
        read = lambda *a: ready_check.git(self.repo, *a)[:2]  # noqa: E731
        for text, fresh in ((self.text().replace("- Book visits (#12)", "- Patients book a time (#12)"), True), (self.text().replace("- A typo (#39)", "- A slip (#39)"), False)):
            start = sh(self.repo, "git", "rev-parse", "HEAD")
            commit(self.repo, "CHANGELOG.md", text, "docs: other words")
            sh(self.repo, "git", "push", "-q", "origin", BRANCH)
            pr = self.host.view_pr()
            self.assertEqual(view.review_state(pr, read), "approved" if fresh else "stale")
            self.assertEqual(ready_check.need(self.host, BRANCH, self.repo, I)["review"], not fresh)
            sh(self.repo, "git", "reset", "-q", "--hard", start)
            sh(self.repo, "git", "push", "-q", "-f", "origin", BRANCH)

    def test_S11_S20_one_line_after_another_or_a_link_needs_a_review(self):
        self.reviewed_with_its_line()
        start = sh(self.repo, "git", "rev-parse", "HEAD")
        for n in (1, 2):
            commit(self.repo, "CHANGELOG.md", self.text().replace("- Book visits (#12)", "- Book visits (#12)\n- Another %d (#12)" % n), "docs: %d" % n)
        self.assertTrue(ready_check.need(self.host, BRANCH, self.repo, I)["review"])
        sh(self.repo, "git", "reset", "-q", "--hard", start)
        os.remove(os.path.join(self.repo, "CHANGELOG.md"))
        os.symlink("README.md", os.path.join(self.repo, "CHANGELOG.md"))
        sh(self.repo, "git", "add", "-A", "CHANGELOG.md")
        sh(self.repo, "git", "commit", "-qm", "docs: a link")
        self.assertTrue(ready_check.need(self.host, BRANCH, self.repo, I)["review"])

    def test_S4_S20_a_line_that_came_after_the_yes_was_not_on_the_page(self):
        self.reviewed_with_its_line()
        self.keep_check()
        shown = sh(self.repo, "git", "rev-parse", "HEAD")
        commit(self.repo, "CHANGELOG.md", self.text().replace("- Book visits (#12)", "- Something else (#12)"), "docs: other words")
        self.assertTrue(ready_check.verdict_is_fresh(self.repo, shown, sh(self.repo, "git", "rev-parse", "HEAD"), "main")[0])
        self.assertIn("after the person's yes", merge_run.said_yes(self.repo, I, {"head_sha": sh(self.repo, "git", "rev-parse", "HEAD")}))

    def test_S20_the_same_words_with_another_number_are_another_line(self):
        self.two_lines(LIVE.replace("- A map of the clinic (#41)", "- A map of the clinic (#41)\n- Book visits (#44)"))
        self.assertTrue(ready_check.update(self.host, BRANCH, self.repo)["updated"])
        self.assertIn("- Book visits (#44)\n- Book visits (#12)\n", self.text())

    def test_S20_written_is_said_only_when_a_line_was_written(self):
        self.base_has(LIVE.replace("- Opening hours (#40)", "- Opening hours (#40)\n- Book visits (#12)"))
        out = self.line()
        self.assertEqual((out["state"], out["line"]), ("there", "- Book visits (#12)"))
        self.assertIn("already", out["why"])

    def test_S20_words_the_changelog_holds_already_are_refused_and_the_own_line_stays(self):
        self.base_has(LIVE.replace("- Opening hours (#40)", "- Opening hours (#40)\n- Patients book (#12)"))
        self.line()
        commit(self.repo, "CHANGELOG.md", self.text(), "docs: the line")
        before = self.text()
        with self.assertRaises(cl.Refused):
            self.line(say="Patients book")
        self.assertEqual(self.text(), before)
        self.assertEqual(self.line(say="Book visits")["line"], "- Book visits (#12)")  # its own words again
        self.assertEqual(self.text(), before)

    def test_S20_a_file_that_ends_in_blank_lines_gets_its_line(self):
        for old in (LIVE + "\n\n", "# Changelog\n\n## Unreleased\n\n\n", "# Changelog\n\n\n"):
            new, added, _ = cl.add(old, [{"section": "Security", "line": "- A lock (#12)"}])
            self.assertEqual(added, ["- A lock (#12)"])
            self.assertTrue(cl.only_added(old.splitlines(), new.splitlines()))

    def test_S20_the_skill_writes_the_line_before_the_review_and_the_merge_page_shows_it(self):
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "SKILL.md"), encoding="utf-8") as fh:
            skill = fh.read()
        at = [skill.index(x) for x in ("changelog.py line --issue-dir <I>", "left_behind.py sort --issue-dir <I>", "## Step 3: Review it", 'line --issue-dir <I>\n--say "<words>"')]
        self.assertEqual(at, sorted(at))
        self.assertIn('--no-line "<why>"', skill)
        self.line()
        commit(self.repo, "CHANGELOG.md", self.text(), "docs: the line")
        sh(self.repo, "git", "push", "-q", "origin", BRANCH)
        self.host.approve()
        planned = merge_run.plan(self.host, BRANCH, "squash", self.repo, I)
        write(self.repo, I + "/context/merge-work/plan.json", json.dumps(planned))
        write(self.repo, I + "/context/merge-work/ready.json", json.dumps(self.check()))
        merge_run.page(self.repo, I)
        with open(os.path.join(self.repo, I, "context/merge-work/stop-draft.md"), encoding="utf-8") as fh:
            self.assertIn('The changelog: "Book visits (#12)", under Added.', fh.read())

    def two_lines(self, theirs):
        self.base_has(LIVE)
        self.line()
        commit(self.repo, "CHANGELOG.md", self.text(), "docs: the line")
        sh(self.repo, "git", "push", "-q", "origin", BRANCH)
        self.on_base("CHANGELOG.md", theirs)
        self.host.approve()
        self.host.mergeable = "no"

    def test_S2_S20_two_branches_that_each_added_a_line_keep_both(self):
        theirs = LIVE.replace("- A map of the clinic (#41)", "- A map of the clinic (#41)\n- Reminders by text message (#44)")
        self.two_lines(theirs)
        found = self.check()
        self.assertEqual((found["blockers"], found["behind"]), ([], True), found)
        self.assertTrue(ready_check.update(self.host, BRANCH, self.repo)["updated"])
        self.assertIn("- Reminders by text message (#44)\n- Book visits (#12)\n", self.text())
        self.assertTrue(cl.only_added(theirs.splitlines(), self.text().splitlines()))
        self.host.mergeable = "yes"
        self.assertTrue(self.check()["ready"], self.check())

    def test_S2_S20_a_changelog_that_was_rewritten_on_the_base_is_still_a_conflict(self):
        self.two_lines(LIVE.replace("- A map of the clinic (#41)", "- A plan of the clinic (#41)"))
        self.assertIn("conflicts", self.kinds())
        self.assertTrue(ready_check.update(self.host, BRANCH, self.repo)["conflict"])
        self.assertEqual(sh(self.repo, "git", "status", "--porcelain", "-uno"), "")

    def test_S13_S20_the_page_shows_the_line_and_how_to_word_it_another_way(self):
        self.line()
        with open(os.path.join(self.repo, I, "context/merge-work/changelog.json"), encoding="utf-8") as fh:
            said = merge_run.changelog_said(json.load(fh))
        self.assertIn('The changelog: "Book visits (#12)", under Added.', said)
        self.assertIn('type "changelog: <your words>"', said)
        self.assertIn("no line, because only docs", merge_run.changelog_said({"ok": True, "line": None, "why": "only docs changed"}))


if __name__ == "__main__":
    unittest.main()
