#!/usr/bin/env python3
"""Where Garura keeps its work: the layout under .garura/, read from the config by places.py (#1119).

    python3 test_places.py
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
import unittest.mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import places  # noqa: E402
import settings  # noqa: E402
import tasks  # noqa: E402


class Places(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)

    def config(self, text):
        os.makedirs(os.path.join(self.root, ".garura", "core"), exist_ok=True)
        with open(os.path.join(self.root, ".garura", "core", "config.yaml"), "w", encoding="utf-8") as fh:
            fh.write(text)

    def git(self, *args):
        subprocess.run(["git", "-C", self.root] + list(args), check=True, capture_output=True)

    def test_every_place_is_inside_the_agreed_layout(self):
        found = places.words(self.root, issue=12)
        self.assertEqual(found["product"], ".garura/product/product")
        self.assertEqual(found["ux"], ".garura/product/ux")
        self.assertEqual(found["arch"], ".garura/product/arch")
        self.assertEqual(found["design"], ".garura/product/arch/DESIGN.md")
        self.assertEqual(found["constraints"], ".garura/product/arch/CONSTRAINTS.md")
        self.assertEqual(found["adr"], ".garura/product/arch/adr")
        self.assertEqual(found["notes"], ".garura/CLAUDE.md")
        issue = ".garura/project/issues/12"
        for word, inside in (("specs", "specs"), ("evidence", "evidence"), ("checkpoint", "checkpoint"), ("context", "context"),
                             ("review", "review"), ("plan", "specs/plan.md"), ("todo", "specs/todo.md"),
                             ("eval", "evidence/eval"), ("briefs", "context/briefs"), ("asked", "context/asked")):
            self.assertEqual(found[word], "%s/%s" % (issue, inside), word)
        folders = {p.split("/")[4] for w, p in found.items() if p.startswith(issue + "/")}
        self.assertEqual(folders, {"specs", "evidence", "checkpoint", "context", "review"})
        self.assertTrue(all(p.startswith(".garura/") for p in found.values()))

    def test_the_source_config_holds_the_layout_and_the_helper_reads_it(self):
        source = os.path.join(HERE, "..", "..", "..", "config.yaml")
        with open(source, encoding="utf-8") as fh:
            self.config(fh.read())
        self.assertEqual(settings.places_of(self.root), settings.PLACES)

    def test_a_place_renamed_inside_its_part_is_read_and_one_outside_the_layout_is_refused(self):
        self.config("places:\n  arch: .garura/product/architecture\n  evidence: records\n")
        self.assertEqual(places.path("design", self.root), ".garura/product/architecture/DESIGN.md")
        self.assertEqual(places.path("eval", self.root, issue=3), ".garura/project/issues/3/records/eval")
        for bad in ("places:\n  product: product\n", "places:\n  arch: .garura/core/arch\n", "places:\n  specs: tasks/specs\n",
                    "places:\n  specs: review\n", "places:\n  tasks: .garura/tasks\n", "places:\n  ux: .garura/product/../ux\n"):
            self.config(bad)
            with self.assertRaises(settings.BadSetting, msg=bad):
                places.path("product", self.root)

    def test_the_issue_is_the_one_given_else_the_branchs_else_unfiled(self):
        self.assertEqual(places.issue_dir(None, self.root), ".garura/project/issues/_unfiled")
        self.git("init", "-q", "-b", "feature/42-book-a-visit")
        self.assertEqual(places.issue_dir(None, self.root), ".garura/project/issues/42")
        self.assertEqual(places.issue_dir("#7", self.root), ".garura/project/issues/7")
        self.assertEqual(tasks.plan_of(self.root), ".garura/project/issues/42/specs/plan.md")
        self.assertEqual(tasks.todo_of(self.root, issue=7), ".garura/project/issues/7/specs/todo.md")

    def test_a_text_and_a_manifest_get_their_words_filled_in(self):
        issue = ".garura/project/issues/5"
        self.assertEqual(places.fill("<arch>/DESIGN.md and <specs>/plan.md", self.root, issue),
                         ".garura/product/arch/DESIGN.md and .garura/project/issues/5/specs/plan.md")
        manifest = {"steps": [{"outputs": ["<evidence>/x-*.md", {"path": "<checkpoint>/x.json"}]}], "n": 2, "w": "<W>/stop.md"}
        self.assertEqual(places.fill_all(manifest, self.root, issue),
                         {"steps": [{"outputs": [issue + "/evidence/x-*.md", {"path": issue + "/checkpoint/x.json"}]}], "n": 2, "w": "<W>/stop.md"})
        self.assertEqual(places.pattern("<issues>/*/<eval>/**", self.root), ".garura/project/issues/*/evidence/eval/**")

    def mkdir(self, rel):
        os.makedirs(os.path.join(self.root, rel), exist_ok=True)

    def test_each_product_has_its_own_folder_in_the_three_product_places(self):
        # #1137: one repository, several products; the issues stay shared
        for name in ("argus", "garura"):
            self.mkdir(".garura/product/product/" + name)
        found = places.words(self.root, issue=12, product="argus")
        self.assertEqual(found["product"], ".garura/product/product/argus")
        self.assertEqual(found["ux"], ".garura/product/ux/argus")
        self.assertEqual(found["design"], ".garura/product/arch/argus/DESIGN.md")
        self.assertEqual(found["constraints"], ".garura/product/arch/argus/CONSTRAINTS.md")
        self.assertEqual(found["adr"], ".garura/product/arch/argus/adr")
        self.assertEqual(found["specs"], ".garura/project/issues/12/specs")
        self.assertEqual(places.products(self.root), ["argus", "garura"])

    def test_the_product_is_the_one_named_else_the_issues_else_the_only_one(self):
        issue = ".garura/project/issues/4"
        self.assertIsNone(places.product_of(self.root, issue))  # no product yet: the places themselves
        self.assertEqual(places.path("product", self.root, issue_dir=issue), ".garura/product/product")
        self.mkdir(".garura/product/product/argus")
        self.assertEqual(places.product_of(self.root, issue), "argus")  # the only one
        self.assertEqual(places.path("arch", self.root, issue_dir=issue), ".garura/product/arch/argus")
        self.mkdir(".garura/product/product/garura")
        with self.assertRaises(places.NoProduct) as said:
            places.product_of(self.root, issue, strict=True)
        self.assertIn("argus, garura", str(said.exception))
        self.assertEqual(said.exception.names, ["argus", "garura"])
        self.assertIsNone(places.product_of(self.root, issue))  # not strict: the scripts fall back to the places
        places.remember("garura", self.root, issue)
        self.assertEqual(places.product_of(self.root, issue, strict=True), "garura")  # the issue's
        with open(os.path.join(self.root, issue, "checkpoint", "product.json"), encoding="utf-8") as fh:
            self.assertEqual(json.load(fh), {"product": "garura"})
        self.assertEqual(places.product_of(self.root, issue, name="argus"), "argus")  # the one named wins
        self.assertEqual(places.fill("<product>/README.md", self.root, issue), ".garura/product/product/garura/README.md")
        with self.assertRaises(settings.BadSetting):
            places.product_of(self.root, issue, name="Not A Name")

    def test_a_model_kept_directly_in_the_product_folder_is_read_where_it_is(self):
        # the layout before #1137, until the install moves it
        self.mkdir(".garura/product/product/front-desk")
        with open(os.path.join(self.root, ".garura/product/product/_index.yaml"), "w", encoding="utf-8") as fh:
            fh.write("features: []\n")
        self.assertTrue(places.single(self.root))
        self.assertEqual(places.products(self.root), [])
        self.assertIsNone(places.product_of(self.root, ".garura/project/issues/4", strict=True))
        self.assertEqual(places.path("product", self.root, issue=4), ".garura/product/product")

    def test_what_sorts_files_names_every_products_places(self):
        self.assertEqual(places.top("arch", self.root), ".garura/product/arch")
        bar = places.anywhere("constraints", self.root)
        for path in (".garura/product/arch/CONSTRAINTS.md", ".garura/product/arch/argus/CONSTRAINTS.md"):
            self.assertTrue(bar.match(path), path)
        self.assertFalse(bar.match(".garura/product/arch/argus/notes/CONSTRAINTS.md"))
        self.assertTrue(places.anywhere("adr", self.root).match(".garura/product/arch/argus/adr/001-x.md"))
        self.assertTrue(places.anywhere("ux", self.root).match(".garura/product/ux/argus/index.html"))

    def test_a_folder_name_comes_from_any_words(self):
        self.assertEqual(places.name_of("My Shop_2"), "my-shop-2")
        self.assertTrue(places.is_name("argus"))
        self.assertFalse(places.is_name("_unfiled"))

    def test_shown_makes_project_paths_relative_and_home_paths_start_with_tilde(self):
        home, project = "/Users/dana", "/Users/dana/work/shop"
        with unittest.mock.patch.dict(os.environ, {"HOME": home}):
            said = places.shown("git -C %s log -5; cat %s/src/a.py %s/notes/x.md %s/work/shopping/y /opt/tools/z" % (project, project, home, home), project)
            self.assertEqual(said, "git -C . log -5; cat src/a.py ~/notes/x.md ~/work/shopping/y /opt/tools/z")
            folder = "~/.claude/projects/-Users-dana-work-shop/1.jsonl"  # a session-record folder spells the home with dashes: no path
            self.assertEqual(places.shown(folder, project), folder)
            self.assertEqual(places.shown(home, project), "~")

    def test_the_command_line_prints_every_word(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(places.main(["--root", self.root, "--issue", "8"]), 0)
        said = json.loads(out.getvalue())
        self.assertTrue(said["ok"])
        self.assertEqual(set(said["places"]), set(places.WORDS))
        for name in ("argus", "garura"):
            self.mkdir(".garura/product/product/" + name)
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(places.main(["--root", self.root, "--issue", "8"]), 1)
        self.assertIn("argus, garura", json.loads(out.getvalue())["plain"])
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(places.main(["--root", self.root, "--issue", "8", "--product", "garura"]), 0)
        said = json.loads(out.getvalue())
        self.assertEqual((said["product"], said["places"]["product"]), ("garura", ".garura/product/product/garura"))
        self.config("places:\n  product: elsewhere\n")
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(places.main(["--root", self.root]), 1)
        self.assertIn("layout of .garura/ is fixed", json.loads(out.getvalue())["plain"])


if __name__ == "__main__":
    unittest.main()
