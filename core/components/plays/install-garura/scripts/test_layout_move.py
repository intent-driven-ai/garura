#!/usr/bin/env python3
"""The install moves a project's earlier Garura work into the layout under .garura/ (#1119): with git mv in a
git repository, a plain move otherwise, never a delete; it says what it moved and what it left, and it refuses
a move whose new place is there already. Since #1137 the product model, the screens and the design go into the folder
of their product, named after the repository's folder (here "clinic"), and a model kept directly in the product
folder moves into a folder of its own.

    python3 test_layout_move.py
"""
import contextlib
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
import layout_move  # noqa: E402
import test_install  # noqa: E402

GARURA_ADR = """# ADR 001 - Keep the visits in one database

**Status:** Accepted
**Date:** 2026-12-15
**Level:** %s
**Decided by:** the product owner · **Decided in:** #3 (design)
**Affects:** the data layer
**ICE impact:** none - no intent changes
**Business intent check:** none

## Context

The clinic keeps its visits.
"""
OTHER_ADR = "# 1. Use a monorepo\n\nDate: 2025-01-02\n\n## Status\n\nAccepted\n"
EARLIER = {
    "product/README.md": "# A clinic's bookings\n",
    "product/_index.yaml": "features: []\n",
    "product/front-desk/book.md": "# Feature: Book\n",
    "design/DESIGN.md": "# Design\n",
    "design/ux/SCREENS.md": "# Screens\n",
    "design/ux/screens/book.html": "<p>x</p>\n",
    "CONSTRAINTS.md": "# Constraints\n",
    "docs/adr/001-one-database.md": GARURA_ADR % "product",
    "docs/adr/_index.md": "# Architecture Decision Records\n",
    "docs/guide.md": "# The project's own guide\n",
    "tasks/plan.md": "# Plan\n",
    "tasks/todo.md": "- [ ] Task 1: Book\n",
    ".garura/project/issues/12/runs/approvals.md": "# Approvals: #12\n",
    ".garura/project/issues/12/runs/accepted.md": "# Accepted\n",
    ".garura/project/issues/12/runs/build-work-20261214-1200.md": "# The run\n",
    ".garura/project/issues/12/status/build-work.json": "{}\n",
    ".garura/project/issues/12/briefs/build-work/code-builder-1.md": "Read this.\n",
    ".garura/project/issues/12/eval/fn-book.feature": "Scenario: a past day is refused\n",
    ".garura/project/issues/12/context/grounding-questions.md": "# Questions\n",
}
NOW = {
    ".garura/product/product/clinic/README.md", ".garura/product/product/clinic/_index.yaml", ".garura/product/product/clinic/front-desk/book.md",
    ".garura/product/arch/clinic/DESIGN.md", ".garura/product/ux/clinic/SCREENS.md", ".garura/product/ux/clinic/screens/book.html",
    ".garura/product/arch/clinic/CONSTRAINTS.md", ".garura/product/arch/clinic/adr/001-one-database.md", ".garura/product/arch/clinic/adr/_index.md",
    "docs/guide.md", ".garura/project/issues/12/specs/plan.md", ".garura/project/issues/12/specs/todo.md",
    ".garura/project/issues/12/evidence/approvals.md", ".garura/project/issues/12/review/accepted.md",
    ".garura/project/issues/12/evidence/build-work-20261214-1200.md", ".garura/project/issues/12/checkpoint/build-work.json",
    ".garura/project/issues/12/context/briefs/build-work/code-builder-1.md",
    ".garura/project/issues/12/evidence/eval/fn-book.feature", ".garura/project/issues/12/context/grounding-questions.md",
}


def write(root, rel, text):
    path = os.path.join(root, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def git(root, *args):
    return subprocess.run(["git", "-C", root] + list(args), capture_output=True, text=True, check=True).stdout


def files(root):
    out = set()
    for at, dirs, names in os.walk(root):
        dirs[:] = [d for d in dirs if d != ".git"]
        out |= {os.path.relpath(os.path.join(at, n), root) for n in names}
    return out


class Moves(unittest.TestCase):
    def setUp(self):
        work = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, work, ignore_errors=True)
        self.root = os.path.join(work, "clinic")
        os.makedirs(self.root)
        for rel, text in EARLIER.items():
            write(self.root, rel, text)

    def repo(self, branch="feature/12-book-a-visit"):
        git(self.root, "init", "-q", "-b", branch)
        git(self.root, "config", "user.email", "t@example.com")  # sample data for a throwaway repository
        git(self.root, "config", "user.name", "test")
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "-m", "the earlier work")

    def move(self, dry_run=False):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(layout_move.main(["--target", self.root] + (["--dry-run"] if dry_run else [])), 0)
        lines = out.getvalue().splitlines()
        return lines[:-1], json.loads(lines[-1])

    def test_in_a_git_repository_every_place_moves_with_git_mv_and_nothing_is_deleted(self):
        self.repo()
        lines, out = self.move()
        self.assertEqual(files(self.root), NOW)
        self.assertEqual({m["how"] for m in out["moved"]}, {"git mv"})
        self.assertEqual(out["left"], [])
        for gone in ("product", "design", "tasks", "docs/adr", ".garura/project/issues/12/runs", ".garura/project/issues/12/status",
                     ".garura/project/issues/12/briefs", ".garura/project/issues/12/eval"):
            self.assertFalse(os.path.exists(os.path.join(self.root, gone)), gone)
        status = git(self.root, "status", "--porcelain")
        self.assertIn("R  product/README.md -> .garura/product/product/clinic/README.md", status)
        self.assertIn("R  CONSTRAINTS.md -> .garura/product/arch/clinic/CONSTRAINTS.md", status)
        self.assertNotIn("D ", status)
        said = "\n".join(lines)
        for line in ("git mv product -> .garura/product/product/clinic (3 files)", "git mv design/ux -> .garura/product/ux/clinic (2 files)",
                     "git mv docs/adr -> .garura/product/arch/clinic/adr (2 files)", "git mv tasks/plan.md -> .garura/project/issues/12/specs/plan.md",
                     "git mv .garura/project/issues/12/eval -> .garura/project/issues/12/evidence/eval"):
            self.assertIn(line, said)
        self.assertEqual(self.move()[1]["moved"], [])  # a second install finds nothing to move

    def test_outside_git_each_place_moves_as_a_plain_move(self):
        lines, out = self.move()
        self.assertEqual(files(self.root), {p.replace("/12/specs/", "/_unfiled/specs/") for p in NOW})
        self.assertEqual({m["how"] for m in out["moved"]}, {"moved"})
        self.assertIn("moved product -> .garura/product/product/clinic (3 files)", "\n".join(lines))

    def test_a_dry_run_says_what_would_move_and_moves_nothing(self):
        before = files(self.root)
        lines, out = self.move(dry_run=True)
        self.assertEqual(files(self.root), before)
        self.assertIn("would move product -> .garura/product/product/clinic (3 files)", "\n".join(lines))

    def test_a_place_whose_new_place_is_there_already_is_refused_and_named(self):
        write(self.root, ".garura/product/product/clinic/README.md", "# A model already moved\n")
        write(self.root, ".garura/product/arch/clinic/CONSTRAINTS.md", "# The bar already moved\n")
        self.repo()
        lines, out = self.move()
        left = {e["path"]: e["why"] for e in out["left"]}
        self.assertIn(".garura/product/product/clinic is there already, so product was not moved", left["product"])
        self.assertIn("CONSTRAINTS.md", left)
        for rel in ("product/README.md", "CONSTRAINTS.md"):
            self.assertEqual(open(os.path.join(self.root, rel)).read(), EARLIER[rel])  # both stay as they were
        self.assertEqual(open(os.path.join(self.root, ".garura/product/product/clinic/README.md")).read(), "# A model already moved\n")
        self.assertTrue(os.path.isfile(os.path.join(self.root, ".garura/product/arch/clinic/DESIGN.md")))  # the rest moved
        self.assertIn("left product: .garura/product/product/clinic is there already", "\n".join(lines))

    def test_decision_records_garura_did_not_write_stay_where_they_are(self):
        write(self.root, "docs/adr/002-use-a-monorepo.md", OTHER_ADR)
        self.repo()
        lines, out = self.move()
        (left,) = [e for e in out["left"] if e["path"] == "docs/adr"]
        self.assertIn("002-use-a-monorepo.md", left["why"])
        self.assertTrue(os.path.isfile(os.path.join(self.root, "docs/adr/001-one-database.md")))
        self.assertFalse(os.path.exists(os.path.join(self.root, ".garura/product/arch/clinic/adr")))
        self.assertIn("left docs/adr: docs/adr/ holds records Garura did not write", "\n".join(lines))

    def test_records_of_garura_itself_at_the_framework_level_are_not_a_projects(self):
        write(self.root, "docs/adr/001-one-database.md", GARURA_ADR % "framework")
        _, out = self.move()
        self.assertIn("docs/adr", [e["path"] for e in out["left"]])

    def test_only_the_plan_and_the_task_list_leave_tasks(self):
        write(self.root, "tasks/notes.txt", "mine\n")
        _, out = self.move()
        self.assertTrue(os.path.isfile(os.path.join(self.root, "tasks/notes.txt")))
        self.assertIn("tasks/notes.txt", [e["path"] for e in out["left"]])

    def test_the_local_trackers_files_move_into_specs_and_review_and_git_still_ignores_them(self):
        self.repo()
        for rel, text in (("issue.md", "---\nnumber: 12\n---\n\nBook a visit.\n"), ("comments.md", "a comment\n"),
                          ("pr.json", "{}\n")):
            write(self.root, ".garura/project/issues/12/" + rel, text)
        lines, out = self.move()
        now = files(self.root)
        for rel in ("specs/issue.md", "review/comments.md", "review/pr.json"):
            self.assertIn(".garura/project/issues/12/" + rel, now)
        for rel in ("issue.md", "comments.md", "pr.json"):
            self.assertNotIn(".garura/project/issues/12/" + rel, now)
        self.assertIn("moved .garura/project/issues/12/issue.md -> .garura/project/issues/12/specs/issue.md", "\n".join(lines))
        self.assertNotIn(".garura/project/issues/12/specs/issue.md", git(self.root, "status", "--porcelain", "-uall"))
        self.assertEqual(self.move()[1]["moved"], [])

    def test_a_model_kept_directly_in_the_product_folder_moves_into_a_folder_named_after_the_repository(self):
        # #1137: the layout of #1119 held one model at .garura/product/product/, with its screens and design beside it
        for rel in list(EARLIER):
            os.remove(os.path.join(self.root, rel))
        shutil.rmtree(os.path.join(self.root, "product"))
        for rel, text in ((".garura/product/product/_index.yaml", "features: []\n"), (".garura/product/product/README.md", "# A clinic\n"),
                          (".garura/product/product/front-desk/book.md", "# Feature: Book\n"), (".garura/product/ux/SCREENS.md", "# Screens\n"),
                          (".garura/product/arch/DESIGN.md", "# Design\n"), (".garura/product/arch/adr/001-one-database.md", GARURA_ADR % "product")):
            write(self.root, rel, text)
        self.repo()
        lines, out = self.move()
        self.assertEqual({f for f in files(self.root) if f.startswith(".garura/product/")}, {
            ".garura/product/product/clinic/_index.yaml", ".garura/product/product/clinic/README.md",
            ".garura/product/product/clinic/front-desk/book.md", ".garura/product/ux/clinic/SCREENS.md",
            ".garura/product/arch/clinic/DESIGN.md", ".garura/product/arch/clinic/adr/001-one-database.md"})
        status = git(self.root, "status", "--porcelain")
        self.assertIn("R  .garura/product/product/_index.yaml -> .garura/product/product/clinic/_index.yaml", status)
        self.assertNotIn("D ", status)
        said = "\n".join(lines)
        self.assertIn("git mv .garura/product/product -> .garura/product/product/clinic (3 files): the product model now has a "
                      "folder of its own", said)
        self.assertIn("git mv .garura/product/arch -> .garura/product/arch/clinic (2 files)", said)
        self.assertEqual(self.move()[1]["moved"], [])  # a second install finds nothing to move

    def test_loose_screens_stay_when_the_repository_holds_several_products(self):
        for rel in list(EARLIER):
            os.remove(os.path.join(self.root, rel))
        for rel in (".garura/product/product/clinic/_index.yaml", ".garura/product/product/pharmacy/_index.yaml",
                    ".garura/product/ux/SCREENS.md", ".garura/product/ux/clinic/flow.md"):
            write(self.root, rel, "x\n")
        lines, out = self.move()
        self.assertTrue(os.path.isfile(os.path.join(self.root, ".garura/product/ux/SCREENS.md")))
        (left,) = [e for e in out["left"] if e["path"] == ".garura/product/ux"]
        self.assertIn("SCREENS.md", left["why"])
        self.assertIn("clinic, pharmacy", left["why"])

    def test_garuras_own_source_repository_is_never_moved(self):
        write(self.root, "core/components/commands/README.md", "x\n")
        before = files(self.root)
        lines, out = self.move()
        self.assertEqual(files(self.root), before)
        self.assertEqual(out["moved"], [])
        self.assertIn("Garura's own source repository", out["left"][0]["why"])


class TheInstallMovesIt(test_install.Installed):
    def test_an_install_moves_a_root_product_model_and_records_it(self):
        write(self.target, "product/README.md", "# A shop\n")
        write(self.target, "CONSTRAINTS.md", "# Constraints\n")
        test_install.git(self.target, "init", "-q", "-b", "main")
        record = self.install()
        self.assertEqual([(m["from"], m["to"]) for m in record["layout"]["moved"]],
                         [("product", ".garura/product/product/shop"), ("CONSTRAINTS.md", ".garura/product/arch/shop/CONSTRAINTS.md")])
        self.assertTrue(os.path.isfile(os.path.join(self.target, ".garura/product/product/shop/README.md")))
        self.assertFalse(os.path.exists(os.path.join(self.target, "product")))
        with open(os.path.join(self.target, ".garura/core/tools/context/settings.json"), encoding="utf-8") as fh:
            settings = json.load(fh)
        self.assertEqual(settings["decisions"], "../../../product/arch/{product}/adr")
        self.assertEqual(settings["project_folders"], ["core/context", "product/product/{product}"])
        self.assertEqual(sorted(n for n in os.listdir(self.target) if n != ".git"), [".claude", ".garura", "CLAUDE.md"])

    def test_an_install_moves_a_single_model_into_its_own_folder_says_so_and_updates_the_context_settings(self):
        # #1137: a project installed between #1119 and #1137 keeps one model directly in the product folder
        write(self.target, ".garura/product/product/_index.yaml", "features: []\n")
        write(self.target, ".garura/product/product/README.md", "# A shop\n")
        write(self.target, ".garura/product/arch/DESIGN.md", "# Design\n")
        write(self.target, ".garura/core/tools/context/settings.json", json.dumps(
            {"decisions": "../../../product/arch/adr", "project_folders": ["core/context", "product/product"]}))
        test_install.git(self.target, "init", "-q", "-b", "main")
        record = self.install()
        self.assertEqual([(m["from"], m["to"]) for m in record["layout"]["moved"]], [
            (".garura/product/product/README.md", ".garura/product/product/shop/README.md"),
            (".garura/product/product/_index.yaml", ".garura/product/product/shop/_index.yaml"),
            (".garura/product/arch/DESIGN.md", ".garura/product/arch/shop/DESIGN.md")])
        self.assertTrue(os.path.isfile(os.path.join(self.target, ".garura/product/product/shop/_index.yaml")))
        self.assertTrue(os.path.isfile(os.path.join(self.target, ".garura/product/arch/shop/DESIGN.md")))
        with open(os.path.join(self.target, ".garura/core/tools/context/settings.json"), encoding="utf-8") as fh:
            settings = json.load(fh)
        self.assertEqual(settings["project_folders"], ["core/context", "product/product/{product}"])
        self.assertEqual(settings["decisions"], "../../../product/arch/{product}/adr")


if __name__ == "__main__":
    unittest.main()
