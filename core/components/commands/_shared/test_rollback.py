#!/usr/bin/env python3
"""rollback.py: the signs, the flags, the steps and the time of a rollback plan, with real git.

    python3 test_rollback.py
"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rollback as rb  # noqa: E402

WATCHED = """# Design

Test command: `npm test`

## Watching it run

| Question someone running it will ask | What answers it |
|---|---|
| Is booking slow? | measure `booking_seconds`, read at p95 |
| How many bookings are refused, and why? | log `booking_refused` with the error code |

## Risks
"""
FEATURE = """# Feature: Cancel a visit

## Expectation
- Acceptance: a visit is cancelled.
- Must never: a patient cancels
  someone else's visit.
- Must never: a cancelled slot stays blocked.
"""
PLAN = "# Plan\nIssue: #9\n\n## Task 1: Cancel a visit\n**Covers:** fn-cancel/criterion-1, fn-cancel/never-2\n"
HOSTED = {"command": "git revert <merge commit>", "merge_id": None, "issue": 9, "remote": True, "hosted": True}


class Base(unittest.TestCase):
    def setUp(self):
        self.root = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "t@example.com")
        self.git("config", "user.name", "t")
        self.put("src/book.py", "x = 1\n")
        self.put("package.json", '{\n "name": "clinic",\n "version": "1.0.0",\n "scripts": {"test": "jest"}\n}\n')
        self.save("start")
        self.git("switch", "-q", "-c", "work")

    def git(self, *args):
        p = subprocess.run(["git", "-C", self.root] + list(args), capture_output=True, text=True)
        return p.returncode, p.stdout, p.stderr

    def put(self, path, text):
        full = os.path.join(self.root, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as fh:
            fh.write(text)

    def save(self, message="change"):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message)

    def facts(self, **files):
        for path, text in files.items():
            self.put(path, text)
        self.save()
        return rb.facts(self.git, "main...work", "main", self.root)

    def kinds(self, files):
        for path, text in files.items():
            self.put(path, text)
        self.save()
        return {f["kind"]: f for f in rb.facts(self.git, "main...work", "main", self.root)["flags"]}


class Signs(Base):
    def test_they_are_the_rows_of_watching_it_run_and_the_ones_the_change_names_come_first(self):
        self.put(".garura/product/arch/DESIGN.md", WATCHED)
        self.put("src/book.py", "log('booking_refused')\n")
        self.save()
        signs = rb.facts(self.git, "main...work", "main", self.root)["signs"]
        self.assertEqual(signs, ["How many bookings are refused, and why? Watch the log `booking_refused` with the error code.",
                                 "Is booking slow? Watch the measure `booking_seconds`, read at p95.",
                                 "A test or the build fails on `main` after this merge."])

    def test_with_nothing_to_watch_they_are_the_must_never_lines_the_tasks_name_first(self):
        self.put(".garura/product/arch/DESIGN.md", "## Watching it run\n\nNothing to watch: it is a library.\n")
        self.put(".garura/product/product/_index.yaml", "features: [{id: fn-cancel, page: cancel.md}]\n")
        self.put(".garura/product/product/cancel.md", FEATURE)
        self.put(".garura/project/issues/_unfiled/specs/plan.md", PLAN)
        signs = rb.signs(self.root, "main", "")
        said = 'Someone sees what this line of the product rules out: "Must never: %s" (fn-cancel/never-%d).'
        self.assertEqual(signs[:2], [said % ("a cancelled slot stays blocked", 2), said % ("a patient cancels someone else's visit", 1)])
        self.assertTrue(2 <= len(signs) <= 4)

    def test_a_must_never_line_is_quoted_as_it_is_written_whatever_its_shape(self):
        self.put(".garura/product/product/_index.yaml", "features: [{id: fn-cancel, page: cancel.md}]\n")
        self.put(".garura/product/product/cancel.md", "# Feature: x\n\n- Must never: a refused booking leave anything in the book.\n- Must never: a refused booking leaves a trace.\n")
        self.put(".garura/project/issues/_unfiled/specs/plan.md", PLAN)
        signs = " ".join(rb.signs(self.root, "main", ""))
        for line in ('"Must never: a refused booking leave anything in the book" (fn-cancel/never-1)', '"Must never: a refused booking leaves a trace" (fn-cancel/never-2)'):
            self.assertIn(line, signs)
        self.assertNotIn("This happens", signs)

    def test_with_neither_there_are_still_two_and_no_invented_number(self):
        signs = rb.signs(self.root, "main", "")
        self.assertEqual(len(signs), 2)
        self.assertNotRegex(" ".join(signs), r"\d")


class Flags(Base):
    def test_each_kind_is_found_by_its_files_or_the_lines_the_change_adds(self):
        found = self.kinds({
            "db/migrations/0007_rooms.sql": "ALTER TABLE visits ADD room text;\n", "api/openapi.yaml": "openapi: 3\n",
            "infra/main.tf": "x\n", "requirements.txt": "flask==3.0\n", "src/mail.py": "import os\nURL = os.environ['MAIL_URL']\n",
            "src/purge.py": "run('DELETE FROM visits WHERE old')\n"})
        self.assertEqual(list(found), ["migration", "data", "interface", "infrastructure", "dependency", "settings"])
        self.assertEqual(found["data"]["files"], ["src/purge.py"])
        self.assertEqual((found["settings"]["files"], found["settings"]["names"]), (["src/mail.py"], ["MAIL_URL"]))
        for kind in ("migration", "data", "interface", "infrastructure"):
            self.assertIn("not known: decide before you merge", found[kind]["needs"], kind)
            self.assertFalse(found[kind]["known"])
        self.assertTrue(found["dependency"]["known"] and found["settings"]["known"])

    def test_a_migration_with_its_own_step_back_says_to_run_it(self):
        found = self.kinds({"alembic/versions/a1_rooms.py": "def upgrade():\n    add()\n\n\ndef downgrade():\n    op.remove()\n"})
        self.assertTrue(found["migration"]["known"])
        self.assertIn("run its own step back", found["migration"]["needs"])
        self.assertFalse(self.kinds({"alembic/versions/a2_more.py": "def upgrade():\n    add()\n\n\ndef downgrade():\n    pass\n"})["migration"]["known"])

    def test_an_up_and_a_down_file_are_a_way_back(self):
        self.assertTrue(self.kinds({"migrations/1_a.up.sql": "ALTER\n", "migrations/1_a.down.sql": "ALTER\n"})["migration"]["known"])

    def test_tests_documents_and_garuras_own_files_flag_nothing(self):
        self.assertEqual(self.kinds({
            "tests/test_purge.py": "run('DELETE FROM visits WHERE 1')\n", "docs/migrations/x.sql": "x\n", "README.md": "DROP TABLE x\n",
            ".garura/project/issues/12/specs/plan.md": "x\n", ".garura/core/config.yaml": "depth: light\n", "src/book.py": "x = 2\n"}), {})

    def test_a_manifest_that_changes_no_package_flags_nothing_and_one_that_does_is_flagged(self):
        self.assertEqual(self.kinds({"package.json": '{\n "name": "clinic",\n "version": "1.1.0",\n "scripts": {"test": "vitest"}\n}\n'}), {})
        self.assertIn("dependency", self.kinds({"package.json": '{\n "name": "clinic",\n "version": "1.1.0",\n "dependencies": {\n  "zod": "^3.2.0"\n }\n}\n'}))

    def test_a_change_git_cannot_read_is_said_never_taken_for_clean(self):
        f = rb.facts(self.git, "main...nowhere", "main", self.root)
        self.assertIsNone(f["flags"])
        self.assertIn("Not known: the change could not be read", rb.page(f, HOSTED))

    def test_before_there_is_code_file_names_alone_are_read(self):
        found = rb.flags_in(["src/a.py", "db/migrate/1_x.rb", "tests/migrations/x.sql"])
        self.assertEqual([(f["kind"], f["files"]) for f in found], [("migration", ["db/migrate/1_x.rb"])])
        self.assertIn("a data migration (db/migrate/1_x.rb): not known", rb.flag_lines(found)[0])


class Plan(Base):
    def test_the_command_fits_the_way_it_landed(self):
        self.assertEqual(rb.command("squash", "abc"), "git revert abc")
        self.assertEqual(rb.command("merge", "abc"), "git revert -m 1 abc")
        self.assertEqual(rb.command("rebase", "abc", "000"), "git revert --no-edit 000..abc")
        self.assertEqual(rb.command("rebase", None), "git revert --no-edit <the commit before the merge>..<merge commit>")

    def test_the_steps_fit_a_host_a_remote_with_no_host_and_no_remote(self):
        f = {"base": "main", "signs": [], "flags": [], "time": None, "test": "npm test"}
        hosted = " ".join(rb.steps(f, HOSTED))
        for part in ("git pull --ff-only", "git switch -c revert-9", "git revert <merge commit>", "npm test", "git push -u origin revert-9",
                     "its own pull request into `main`"):
            self.assertIn(part, hosted)
        alone = " ".join(rb.steps(f, dict(HOSTED, hosted=False, remote=False)))
        self.assertNotIn("push", alone)
        self.assertNotIn("pull", alone)
        self.assertIn("git push origin main", " ".join(rb.steps(f, dict(HOSTED, hosted=False))))

    def test_the_time_is_a_line_of_the_repository_or_not_measured(self):
        f = self.facts(**{"src/book.py": "x = 3\n"})
        self.assertIn("How long it takes: not measured.", rb.page(f, HOSTED))
        self.put("docs/runbook.md", "# Runbook\n\n- A rollback takes 4 minutes, measured in May.\n")
        f = rb.facts(self.git, "main...work", "main", self.root)
        self.assertIn('"A rollback takes 4 minutes, measured in May." (docs/runbook.md:3)', rb.page(f, HOSTED))

    def test_defect_the_page_names_every_sign_and_everything_the_revert_leaves_behind_with_what_to_do(self):
        self.put(".garura/product/arch/DESIGN.md", WATCHED.replace("\n## Risks", "| Are reminders late? | measure `reminder_delay_seconds` against its own last week |\n"
                                                                   "| Do people give up? | measure `booking_left_total` by step |\n\n## Risks"))
        f = self.facts(**{
            "db/migrations/0007_rooms.sql": "DROP TABLE rooms;\n", "db/migrations/0008_beds.sql": "DROP TABLE beds;\n", "api/openapi.yaml": "openapi: 3\n",
            "infra/main.tf": "x\n", "requirements.txt": "flask==3.0\n", "src/mail.py": "URL = os.environ['MAIL_URL']\n"})
        text = rb.page(f, HOSTED)
        for sign in f["signs"]:
            self.assertIn(sign, text)
        for left in f["flags"]:
            for held in left["names"] or left["files"]:
                self.assertIn(held, text)
            self.assertIn(left["needs"], text)
        self.assertNotIn("more in the whole plan", text)
        self.assertEqual(text.count("not known: decide before you merge"), 4)  # the migration, the data, the interface, the infrastructure
        self.assertIn("Are reminders late?", rb.render(f, HOSTED, "Book"))

    def test_the_whole_plan_holds_the_merge_commit_once_it_landed(self):
        f = self.facts(**{"src/book.py": "x = 3\n"})
        before = rb.render(f, HOSTED, "Book a visit", 7)
        self.assertIn("filled in after the merge", before)
        after = rb.render(f, dict(HOSTED, command="git revert abc123", merge_id="abc123"), "Book a visit", 7, "2026-12-13")
        self.assertIn("merged into `main` on 2026-12-13 as `abc123`", after)
        self.assertNotIn("<merge commit>", after)
        g = dict(f, flags=rb.flags_in(["db/migrations/1_x.sql"]))
        self.assertIn("not known: decide before you merge how the stored data goes back", rb.render(g, HOSTED, "Book", 7))
        self.assertIn("not known at the merge (what you said at your yes is in approvals.md): decide how the stored data goes back",
                      rb.render(g, HOSTED, "Book", 7, "2026-12-13"))
        for part in ("## When to roll back", "## How", "## What the revert does not undo", "Nothing was found.", "Not measured.",
                     "Garura deploys nothing"):
            self.assertIn(part, after)


if __name__ == "__main__":
    unittest.main()
