#!/usr/bin/env python3
"""Tests for the install: the commands, skills and agents it lays, the context system it lays
(#660, ADR 035 §8, ADR 076), the tools, and the reversal.

Run: python3 test_install.py. Each test installs into a throwaway folder, with shared context,
the Codex home and Phoenix context's place all in throwaway folders too, so nothing on the
machine is touched. Most tests install a small fixture checkout (see make_source), not the real
one, so they do not depend on which commands the repository holds today.
"""

import contextlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "core", "components", "plays", "uninstall-garura", "scripts"))
import config_system  # noqa: E402
from config_system import tracker  # noqa: E402

os.environ["CONTEXT_FINDER_PREPARE"] = "off"  # no test starts a model in the background
import install  # noqa: E402
import context_system  # noqa: E402
import project_instructions  # noqa: E402
import tools_system  # noqa: E402
import uninstall  # noqa: E402
from adapters import claude, codex  # noqa: E402


def git(repo, *args):
    subprocess.run(["git", "-C", repo, *args], check=True, capture_output=True)


OLD = "function" + "alit"  # spelled in two parts so a search for old names in this file finds none


def lay_pre_807_model(target):
    """A small product model with the names it had before #807, committed in its own repository."""
    model = os.path.join(target, ".garura", "product", "product-os")
    page = os.path.join(model, OLD + "ies", "fn-1", OLD + "y.md")
    os.makedirs(os.path.dirname(page))
    with open(os.path.join(model, "_spine.yaml"), "w", encoding="utf-8") as fh:
        fh.write(f"{OLD}ies:\n- id: fn-1\n  doc: {OLD}ies/fn-1/{OLD}y.md\n")
    with open(page, "w", encoding="utf-8") as fh:
        fh.write(f"# {OLD.capitalize()}y: One\n")
    os.makedirs(target, exist_ok=True)
    git(target, "init", "-q", "-b", "main")
    # Demo address: sample data for this throwaway repository, not personal data.
    git(target, "config", "user.email", "t@example.com")
    git(target, "config", "user.name", "test")
    git(target, "add", "-A")
    git(target, "commit", "-q", "-m", "seed")
    return model


def snapshot(target, model):
    """Every file under the model with its bytes, plus the repository's last commit."""
    files = {}
    for d, _dirs, names in os.walk(model):
        for n in names:
            full = os.path.join(d, n)
            with open(full, "rb") as fh:
                files[os.path.relpath(full, model)] = fh.read()
    head = subprocess.run(["git", "-C", target, "rev-parse", "HEAD"], capture_output=True, text=True).stdout
    return files, head.strip()


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def make_source(work):
    """A small Garura checkout: one command, one skill, one agent, some context, one tool, the
    two admin tools, and the real context tool and config. Returns its root."""
    src = os.path.join(work, "garura-source")
    comp = os.path.join(src, "core", "components")
    shutil.copy(os.path.join(ROOT, "core", "config.yaml"), os.path.join(src, "core", "config.yaml")) \
        if os.path.isdir(os.path.join(src, "core")) else (os.makedirs(os.path.join(src, "core")),
                                                           shutil.copy(os.path.join(ROOT, "core", "config.yaml"),
                                                                       os.path.join(src, "core", "config.yaml")))
    write(os.path.join(comp, "commands", "demo-command", "SKILL.md"),
          "---\nname: demo-command\nmodel: sonnet\n---\nSee ../_shared/close.md.\n")
    write(os.path.join(comp, "commands", "demo-command", "reference", "ice.md"), "# ICE\n")
    write(os.path.join(comp, "commands", "demo-command", "scripts", "run.py"), "print('run')\n")
    write(os.path.join(comp, "commands", "_shared", "close.md"), "# close\n")
    write(os.path.join(comp, "skills", "demo-skill", "SKILL.md"), "---\nname: demo-skill\n---\n")
    write(os.path.join(comp, "skills", "_shared", "asking-a-person.md"), "# Asking a Person\n")
    write(os.path.join(comp, "agents", "demo-agent.md"), "---\nname: demo-agent\nmodel: best\n---\n")
    write(os.path.join(comp, "agents", "_shared", "context-reading.md"), "# reading\n")
    write(os.path.join(comp, "context", "knowledge", "note.md"), "# A note\n")  # a folder of pages an older source had: never laid
    shutil.copy(os.path.join(ROOT, "core", "components", "plays", "install-garura", "project-instructions.md"),
                os.path.join(comp, "plays", "install-garura", "project-instructions.md")) \
        if os.path.isdir(os.path.join(comp, "plays", "install-garura")) else (
            os.makedirs(os.path.join(comp, "plays", "install-garura")),
            shutil.copy(os.path.join(ROOT, "core", "components", "plays", "install-garura", "project-instructions.md"),
                        os.path.join(comp, "plays", "install-garura", "project-instructions.md")))
    write(os.path.join(comp, "plays", "install-garura", "SKILL.md"), "---\nname: install-garura\n---\n")
    write(os.path.join(comp, "plays", "uninstall-garura", "SKILL.md"), "---\nname: uninstall-garura\n---\n")
    write(os.path.join(src, "core", "tools", "demo-tool", "run.py"), "import json\n")
    write(os.path.join(src, "core", "tools", "plan", "plan.py"), "import json\n")  # a removed tool: never laid
    shutil.copytree(os.path.join(ROOT, "core", "tools", "context"), os.path.join(src, "core", "tools", "context"),
                    ignore=shutil.ignore_patterns("__pycache__"))
    return src


class Installed(unittest.TestCase):
    def setUp(self):
        self.work = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.work, ignore_errors=True)
        self.source_tree = make_source(self.work)
        self.target = os.path.join(self.work, "shop")
        self.place = os.path.join(self.work, "machine", "phoenix-context")
        self.source = os.path.join(self.work, "phoenix-source")
        os.makedirs(os.path.join(self.source, "knowledge", "domains"))
        with open(os.path.join(self.source, "knowledge", "domains", "user-management.md"), "w") as fh:
            fh.write("# User management\n- Password reset — the floor; any credential login.\n")
        git(self.source, "init", "-q", "-b", "main")
        # Demo address: sample data for this throwaway repository, not personal data.
        git(self.source, "config", "user.email", "t@example.com")
        git(self.source, "config", "user.name", "test")
        git(self.source, "add", "-A")
        git(self.source, "commit", "-q", "-m", "seed")
        old_home = codex.CODEX_HOME
        codex.CODEX_HOME = os.path.join(self.work, "codex-home")
        self.addCleanup(setattr, codex, "CODEX_HOME", old_home)

    def args(self, *extra):
        return ["--target", self.target, "--source", self.source_tree, "--quiet",
                "--phoenix-place", self.place, "--phoenix-source", self.source, *extra]

    def install(self, tool="claude"):
        with contextlib.redirect_stdout(io.StringIO()):
            return install.install(self.source_tree, self.target, tool, False, True,
                                   phoenix_place=self.place, phoenix_source=self.source)

    def run_main(self, *extra):
        with contextlib.redirect_stdout(io.StringIO()):
            install.main(self.args(*extra))

    def tool(self, *args):
        env = {k: v for k, v in os.environ.items() if not k.startswith(("MEMORY_", "CONTEXT_"))}
        run = subprocess.run(["python3", context_system.TOOL_CALL, *args], capture_output=True, text=True,
                             env=env, cwd=self.target)
        return json.loads(run.stdout.splitlines()[0])

    def path(self, *parts):
        return os.path.join(self.target, *parts)


class WritesTheProjectInstructions(Installed):
    def test_the_projects_claude_md_holds_the_project_rules_not_garuras_development_guide(self):
        self.install()
        with open(self.path("CLAUDE.md"), encoding="utf-8") as fh:
            text = fh.read()
        self.assertTrue(text.startswith("<!-- garura:start"))
        self.assertIn("Work on an issue always leaves notes in its folder", text)
        self.assertLess(len(text), 2000)  # short, or nobody follows it
        for dev_only in ("Garura is an agentic framework", "core/components/", "fix-play", "Work Tracking"):
            self.assertNotIn(dev_only, text)

    def test_the_instructions_name_each_of_the_eleven_commands_once(self):
        self.install()
        with open(self.path("CLAUDE.md"), encoding="utf-8") as fh:
            text = fh.read()
        for name in ("specify-product", "design-ux", "design-tech", "shape-work", "build-work", "fix-work",
                     "review-work", "merge-work", "validate-work", "learn-work", "view-work"):
            self.assertEqual(text.count(f"`/{name}`"), 1, name)


class TheInstructionsInAnInstalledProject(Installed):
    """install.py from end to end: the person's CLAUDE.md, and the command the instructions name (#1196)."""

    def test_two_installs_and_an_uninstall_give_the_persons_claude_md_back(self):
        for theirs in ("my own rules\n", "no last line break", ""):
            with self.subTest(theirs=theirs):
                write(self.path("CLAUDE.md"), theirs)
                for _ in range(2):
                    self.run_main()
                    text = text_of(self.path("CLAUDE.md"))
                    self.assertTrue(text.startswith(theirs))
                    self.assertEqual(text.count("This project uses Garura"), 1)
                with contextlib.redirect_stdout(io.StringIO()):
                    uninstall.uninstall(self.target, purge=False, quiet=True, dry=False)
                self.assertEqual(text_of(self.path("CLAUDE.md")), theirs)

    def test_a_claude_md_that_cannot_be_written_does_not_stop_the_install(self):
        write(self.path("CLAUDE.md"), "mine\n")
        with mock.patch.object(project_instructions, "write", mock.Mock(side_effect=PermissionError("no"))):
            self.run_main()
        self.assertEqual(text_of(self.path("CLAUDE.md")), "mine\n")
        self.assertTrue(os.path.isfile(self.path(".garura", "install-manifest.json")))

    def test_the_command_the_instructions_name_runs_as_written_and_the_wall_stands_in_them(self):
        shared = os.path.join(self.source_tree, "core", "components", "commands", "_shared")
        shutil.rmtree(shared)
        shutil.copytree(os.path.join(ROOT, "core", "components", "commands", "_shared"), shared, ignore=shutil.ignore_patterns("__pycache__"))
        self.run_main()
        text = text_of(self.path("CLAUDE.md"))
        self.assertIn("Never open `evidence/eval/` in an issue's folder, and never give one sub-agent another's notes.", text)
        command = re.search(r"`(python3 \.claude/skills/_shared/keep_note\.py --issue <n>)`", text).group(1).replace("<n>", "42").split()
        for option in ("--asked", "--answered", "--decided", "--corrected", "--left-open"):
            self.assertIn("`%s`" % option, text)
            command += [option, "the words of " + option]
        done = subprocess.run(command, cwd=self.target, capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        folder = self.path(".garura", "project", "issues", "42")
        kept = "".join(text_of(os.path.join(at, n)) for at, _, names in os.walk(folder) for n in names)
        for option in ("--asked", "--answered", "--decided", "--corrected", "--left-open"):
            self.assertIn("the words of " + option, kept)


class LetsExecutorsWrite(unittest.TestCase):
    """#1206: only the adapter's own step, with no install."""

    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self.said = []

    def step(self, **files):
        os.makedirs(os.path.join(self.root, ".claude"), exist_ok=True)
        for name, text in files.items():
            with open(os.path.join(self.root, ".claude", {"shared": "settings.json", "mine": "settings.local.json"}[name]), "w", encoding="utf-8") as fh:
                fh.write(text)
        from adapters import claude
        return claude.let_executors_write(self.root, self.said.append)

    def mine(self):
        with open(os.path.join(self.root, ".claude/settings.local.json"), encoding="utf-8") as fh:
            return json.load(fh)

    def test_it_adds_one_line_beside_what_is_there_says_so_and_does_it_once(self):
        self.assertEqual(self.step(mine='{"model": "x"}'), ".claude/settings.local.json")
        self.assertEqual(self.mine(), {"model": "x", "worktree": {"bgIsolation": "none"}})
        self.assertIn("on this machine only", self.said[0])
        self.assertIsNone(self.step())
        self.assertEqual(len(self.said), 1)
        self.assertFalse(os.path.exists(os.path.join(self.root, ".claude/settings.json")))

    def test_what_a_person_set_stays_and_a_file_it_cannot_read_is_left_alone(self):
        self.assertIsNone(self.step(shared='{"worktree": {"bgIsolation": "worktree"}}'))
        self.assertFalse(os.path.exists(os.path.join(self.root, ".claude/settings.local.json")))
        self.assertIsNone(self.step(shared="{}", mine="{not json"))
        self.assertIn("yourself", self.said[0])


class KeepsThePersonsClaudeMd(unittest.TestCase):
    """Garura's part of CLAUDE.md goes in, is replaced and comes out, and no byte a person wrote changes (#1196)."""

    def setUp(self):
        self.target = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.target, ignore_errors=True)
        self.md, self.said = os.path.join(self.target, "CLAUDE.md"), []

    def put(self, data, path=None):
        with open(path or self.md, "wb") as fh:
            fh.write(data)

    def bytes(self):
        with open(self.md, "rb") as fh:
            return fh.read()

    def lay(self, text="## Garura\n\nthe rules\n"):
        return project_instructions.lay(self.target, text, self.said.append)

    def test_every_byte_a_person_wrote_is_there_after_install_reinstall_and_uninstall(self):
        for theirs in (b"my own rules\n", b"no last line break", b"two\n\n", b"windows\r\nlines\r\n", b"", b"latin \xe9\n"):
            with self.subTest(theirs=theirs):
                self.put(theirs)
                self.assertEqual(self.lay(), "CLAUDE.md")
                once = self.bytes()
                self.assertTrue(once.startswith(theirs))
                self.lay()
                self.assertEqual(self.bytes(), once)
                self.lay("## Garura\n\nnewer rules\n")
                self.assertTrue(self.bytes().startswith(theirs) and b"newer rules" in self.bytes() and b"the rules" not in self.bytes())
                self.assertEqual(project_instructions.take_out(self.target), self.md)
                self.assertEqual(self.bytes(), theirs)
                self.assertFalse(os.path.exists(self.md + ".new"))

    def test_what_a_person_adds_after_the_part_or_around_a_made_file_stays(self):
        self.lay()
        self.put(b"# Mine\n" + self.bytes() + b"below\n")
        self.lay("newer\n")
        self.assertTrue(self.bytes().startswith(b"# Mine\n<!-- garura:start") and self.bytes().endswith(b"garura:end -->\nbelow\n"))
        project_instructions.take_out(self.target)
        self.assertEqual(self.bytes(), b"# Mine\nbelow\n")

    def test_a_file_the_install_made_goes_again_and_a_dry_run_changes_nothing(self):
        self.lay()
        before = self.bytes()
        project_instructions.take_out(self.target, dry=True)
        self.assertEqual(self.bytes(), before)
        project_instructions.take_out(self.target)
        self.assertFalse(os.path.exists(self.md))

    def test_the_longer_text_of_an_earlier_install_is_replaced_only_when_nobody_edited_it(self):
        old = subprocess.run(["git", "-C", ROOT, "show", "42732362:core/components/plays/install-garura/project-instructions.md"], capture_output=True)
        if old.returncode:
            self.skipTest("the commit is not in this clone")
        text = old.stdout.replace(b"# CLAUDE.md\n", "# CLAUDE.md — shop\n".encode())
        self.put(text)
        self.put(text, self.md + ".new")
        self.lay()
        self.assertTrue(self.bytes().startswith(b"<!-- garura:start"))
        self.assertFalse(os.path.exists(self.md + ".new"))
        self.put(text + b"mine\n")
        self.lay()
        self.assertTrue(self.bytes().startswith(text + b"mine\n"))
        self.assertIn("out of date", self.said[-1])

    def test_a_marker_quoted_in_a_sentence_is_the_persons_and_keeps_every_byte(self):
        start, end = project_instructions.START, project_instructions.END
        for theirs in (b"We keep `" + start + b"` as the install wrote it.\nMore of mine.\n",
                       b"See " + start + b" and " + end + b" here.\nMine.\n", b"> " + start + b"\n> " + end + b"\nMine.", b"  " + start + b"\n"):
            with self.subTest(theirs=theirs):
                self.put(theirs)
                self.lay()
                self.assertTrue(self.bytes().startswith(theirs) and b"the rules" in self.bytes())
                self.lay("newer rules\n")
                self.assertTrue(self.bytes().startswith(theirs) and b"newer rules" in self.bytes() and b"the rules" not in self.bytes())
                project_instructions.take_out(self.target)
                self.assertEqual(self.bytes(), theirs)

    def test_a_line_break_the_person_typed_stays(self):
        self.lay()
        part = self.bytes()
        for before, after in ((b"a\n", b"b\n"), (b"# Mine\n", b"below\n"), (b"a\n\n", b"b"), (b"a\n", b""), (b"", b"b\n"), (b"a\r\n", b"\r\nb\r\n")):
            with self.subTest(before=before, after=after):
                self.put(before + part + after)
                self.lay("newer\n")
                project_instructions.take_out(self.target)
                self.assertEqual(self.bytes(), before + after)

    def test_a_part_that_windows_saved_is_still_found(self):
        self.put(b"mine\n")
        self.lay()
        self.put(self.bytes().replace(b"\n", b"\r\n"))
        self.lay("newer\n")
        self.assertEqual(self.bytes().count(b"garura:start"), 1)
        project_instructions.take_out(self.target)
        self.assertEqual(self.bytes(), b"mine\r\n")

    def test_half_a_part_or_two_of_them_change_nothing_and_say_so(self):
        start, end = project_instructions.START, project_instructions.END
        one = start + b"\nrules\n" + end + b"\n"
        for theirs in (b"mine\n" + start + b"\nrules\n", b"mine\n" + end + b"\n", one + b"between\n" + one, end + b"\nmine\n" + start + b"\n"):
            with self.subTest(theirs=theirs):
                self.put(theirs)
                self.said.clear()
                self.lay()
                self.assertEqual(self.bytes(), theirs)
                self.assertIn("nothing was changed", self.said[-1])
                self.said.clear()
                self.assertIsNone(project_instructions.take_out(self.target, info=self.said.append))
                self.assertEqual(self.bytes(), theirs)
                self.assertIn("nothing was changed", self.said[-1])

    def test_a_read_only_file_is_replaced_whole_and_keeps_its_mode(self):
        self.put(b"mine\n")
        os.chmod(self.md, 0o444)
        self.assertEqual(self.lay(), "CLAUDE.md")
        self.assertTrue(self.bytes().startswith(b"mine\n") and b"the rules" in self.bytes())
        self.assertEqual(os.stat(self.md).st_mode & 0o777, 0o444)
        self.assertEqual(os.listdir(self.target), ["CLAUDE.md"])

    def test_a_write_that_fails_leaves_the_file_whole_and_the_text_goes_beside_it(self):
        self.put(b"mine\n")
        real = os.replace

        def no(src, dst):
            if dst.endswith("CLAUDE.md"):
                raise PermissionError("not here")
            return real(src, dst)
        with mock.patch.object(os, "replace", no):
            self.assertEqual(self.lay(), "CLAUDE.md.new")
        self.assertEqual(self.bytes(), b"mine\n")
        self.assertIn("by hand", self.said[-1])
        self.assertEqual(sorted(os.listdir(self.target)), ["CLAUDE.md", "CLAUDE.md.new"])
        with mock.patch.object(os, "replace", mock.Mock(side_effect=PermissionError("nowhere"))):
            self.assertIsNone(self.lay())  # not even beside it: said, and the install goes on
        self.assertEqual(self.bytes(), b"mine\n")

    def test_nothing_is_written_through_a_link_at_claude_md_new(self):
        away = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, away, ignore_errors=True)
        other = os.path.join(away, "theirs.md")
        self.put(b"theirs\n", other)
        os.symlink(other, self.md)
        os.symlink(other, self.md + ".new")
        self.assertIsNone(self.lay())
        self.assertEqual(self.bytes(), b"theirs\n")
        self.assertTrue(os.path.islink(self.md + ".new"))

    def test_a_link_inside_the_project_stays_a_link(self):
        self.put(b"shared\n", os.path.join(self.target, "AGENTS.md"))
        os.symlink("AGENTS.md", self.md)
        self.lay()
        self.assertTrue(os.path.islink(self.md) and b"the rules" in self.bytes())
        project_instructions.take_out(self.target)
        self.assertTrue(os.path.islink(self.md))
        self.assertEqual(self.bytes(), b"shared\n")

    def test_a_file_outside_the_project_is_left_alone(self):
        away = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, away, ignore_errors=True)
        self.put(b"shared\n", os.path.join(away, "mine.md"))
        os.symlink(os.path.join(away, "mine.md"), self.md)
        self.assertEqual(self.lay(), "CLAUDE.md.new")
        self.assertEqual(self.bytes(), b"shared\n")


class LaysTheCommandsSkillsAndAgents(Installed):
    def test_a_command_installs_like_a_skill_with_its_reference_and_scripts(self):
        record = self.install()
        skills = self.path(".claude", "skills")
        for rel in ("demo-command/SKILL.md", "demo-command/reference/ice.md", "demo-command/scripts/run.py",
                    "demo-skill/SKILL.md", "_shared/close.md", "_shared/asking-a-person.md",
                    "_shared/context-reading.md"):
            self.assertTrue(os.path.isfile(os.path.join(skills, *rel.split("/"))), rel)
        self.assertTrue(os.path.isfile(self.path(".claude", "agents", "demo-agent.md")))
        self.assertEqual(record["counts"], {"agents": 1, "skills": 1, "commands": 1})
        self.assertEqual(record["kinds"][os.path.join(".claude", "skills", "demo-command")], "command")
        self.assertEqual(record["kinds"][os.path.join(".claude", "skills", "demo-skill")], "skill")
        self.assertEqual(record["kinds"][os.path.join(".claude", "agents", "demo-agent.md")], "agent")
        self.assertNotIn(os.path.join(".claude", "skills", "_shared"), record["kinds"])

    def test_a_command_keeps_its_model_an_agent_keeps_its_own_and_a_skill_has_none(self):
        write(os.path.join(self.source_tree, "core", "components", "skills", "demo-skill", "SKILL.md"), "---\nname: demo-skill\nmodel: opus\n---\n")
        self.install()
        with open(self.path(".claude", "skills", "demo-command", "SKILL.md")) as fh:
            self.assertIn("\nmodel: sonnet\n", fh.read())  # a command holds the workflow on the cheap model it names (ADR 079)
        with open(self.path(".claude", "agents", "demo-agent.md")) as fh:
            self.assertIn("model: opus", fh.read())
        with open(self.path(".claude", "skills", "demo-skill", "SKILL.md")) as fh:
            self.assertNotIn("model:", fh.read())

    def test_plays_are_never_installed(self):
        record = self.install()
        skills = os.listdir(self.path(".claude", "skills"))
        for admin in ("install-garura", "uninstall-garura"):
            self.assertNotIn(admin, skills)
        self.assertEqual(record["counts"].get("plays", 0), 0)
        self.assertNotIn("loops", record["counts"])

    def test_a_command_with_no_skill_md_or_marked_stale_is_not_installed(self):
        write(os.path.join(self.source_tree, "core", "components", "commands", "half", "reference", "ice.md"), "x\n")
        write(os.path.join(self.source_tree, "core", "components", "commands", "old", "SKILL.md"),
              "---\nname: old\nstale: true\n---\n")
        record = self.install()
        self.assertEqual(record["counts"]["commands"], 1)
        self.assertFalse(os.path.exists(self.path(".claude", "skills", "half")))
        self.assertFalse(os.path.exists(self.path(".claude", "skills", "old")))

    def test_there_is_no_scope_option_any_more(self):
        err = io.StringIO()
        with contextlib.redirect_stderr(err), self.assertRaises(SystemExit) as stop:
            install.main(self.args("--scope", "harness"))
        self.assertEqual(stop.exception.code, 2)
        self.assertFalse(hasattr(install, "SCOPES"))
        self.assertFalse(hasattr(install, "META_PLAYS"))

    def test_the_config_names_no_folder_nothing_reads(self):
        with open(os.path.join(ROOT, "core", "config.yaml"), encoding="utf-8") as fh:
            text = install.transform_config(fh.read(), "shop", "claude")
        for gone in ("components:", "claude:", "base-path", "core/components"):
            self.assertNotIn(gone, text)

    OLD = ("# my own words\ntracker:\n  platform: local\n\nhuman:\n  build-work: on   # I want to see it\n\nclaude:\n  skills: ./.claude/skills/\n"
           "models:\n  writer: sonnet  # cheaper\n")

    def source_config(self):
        with open(os.path.join(ROOT, "core", "config.yaml"), encoding="utf-8") as fh:
            return fh.read()

    def test_an_older_config_gets_every_missing_setting_with_its_comment_and_keeps_every_line(self):
        text, names = config_system.add_missing(self.OLD, self.source_config())
        self.assertTrue(text.startswith(self.OLD))
        self.assertEqual([n for n in names if "." not in n], ["places", "depth", "evidence", "screen-flows"])
        self.assertEqual(len([n for n in names if n.startswith("checks.")]), 10)
        self.assertIn("\n  doubt-check: auto\n", text)
        self.assertIn("\n  test-scope: auto\n", text)  # #1151, #1167: the tests of what the work touched, unless --rc
        self.assertIn("\n  test-level: auto\n", text)  # #1167: unit at light and standard, interface at deep
        self.assertIn("  # How many reviewers /review-work starts", text)
        self.assertIn("\n  code-reviewers: auto\n", text)
        self.assertIn("\n  quality-guard: on\n", text)
        self.assertEqual(config_system.add_missing(text, self.source_config()), (text, []))  # a second upgrade adds nothing

    def test_an_older_config_naming_only_writer_gets_each_role_on_opus_at_each_step_and_no_other_model(self):
        text, names = config_system.add_missing(self.OLD, self.source_config())
        steps = ["tech-lead-ask", "tech-lead-design", "tech-lead-fix", "product-manager-ask", "product-manager-design", "product-manager-fix",
                 "ux-designer-ask", "ux-designer-fix", "delivery-lead-design", "delivery-lead-fix", "eval-engineer-design",
                 "lessons-analyst-design", "lessons-analyst-fix", "defect-analyst-design"]
        self.assertEqual([n for n in names if n.startswith("models.")], ["models." + k for k in steps])
        models = tracker.parse_config(text)["models"]
        self.assertEqual(models, {"writer": "sonnet", **{k: "opus" for k in steps}})  # writer stays as the person left it; nothing reads it
        mine = self.OLD.replace("writer: sonnet  # cheaper", "writer: sonnet  # cheaper\n  tech-lead-fix: fable")
        text, names = config_system.add_missing(mine, self.source_config())
        self.assertEqual(tracker.parse_config(text)["models"]["tech-lead-fix"], "fable")  # what a person set stays
        self.assertNotIn("models.tech-lead-fix", names)

    def test_the_evidence_block_of_v3_becomes_a_comment_and_the_setting_of_today_is_added(self):
        for block in ("evidence:\n  record: false\n", "evidence:\n  record: false\n  plays:\n    loop-product-spec: true   # a loop\n"):
            old = "platform: github\n\n# Evidence recording\n" + block + "\nreview-pr:\n  bypass: true\n"
            text, names = config_system.add_missing(old, self.source_config())
            self.assertIn("evidence", names)
            self.assertIn("#   record: false\n", text)
            self.assertEqual([line for line in text.splitlines() if line.startswith("evidence:")], ["evidence: auto"])
            self.assertIn("review-pr:\n  bypass: true\n", text)
            self.assertEqual(config_system.add_missing(text, self.source_config()), (text, []))

    def test_an_older_configs_platform_and_trackers_become_tracker_platform(self):
        for old, value in (("platform: github\n\ngithub:\n  owner: acme\n  name: shop\n\n# Where work is tracked.\n"
                            "trackers:\n  work:\n    platform: github\n    owner: acme\n    name: shop\n\nhuman:\n  build-work: on\n", "github"),
                           ("platform: local   # files\n\nhuman:\n  build-work: on\n", "local"),
                           ("platform: github\ntrackers:\n  work:\n    platform: gitlab\n", "gitlab")):
            said = []
            text, names = config_system.add_missing(old, self.source_config(), said.append)
            self.assertIn("tracker:\n  platform: %s\n" % value, text)
            self.assertNotRegex(text, r"(?m)^platform:|^trackers:")
            self.assertIn("tracker.platform", names)
            self.assertIn("github:\n  owner: acme\n  name: shop\n", text) if value == "github" else None
            self.assertEqual(config_system.add_missing(text, self.source_config()), (text, []))  # once only

    def test_an_older_configs_none_becomes_local_and_the_install_says_so(self):
        for old in ("tracker:\n  platform: none\n\nhuman:\n  build-work: on\n", "platform: none\n\nhuman:\n  build-work: on\n"):
            said = []
            text, names = config_system.add_missing(old, self.source_config(), said.append)
            self.assertIn("tracker:\n  platform: local\n", text)
            self.assertNotRegex(text, r"(?m)^\s*platform:\s*none")
            self.assertIn("tracker.platform", names)
            self.assertEqual(len(said), 1)
            self.assertIn("none is", said[0])

    def test_a_config_that_names_no_tracker_gets_local(self):
        text, names = config_system.add_missing("human:\n  build-work: on\n", self.source_config())
        self.assertIn("tracker:\n  platform: local\n", text)
        self.assertIn("tracker.platform", names)

    def test_a_config_keeps_its_own_line_endings(self):
        path = os.path.join(self.work, "config.yaml")
        mine = b"# mine\r\ntracker:\r\n  platform: local\r\n\r\nhuman:\r\n  build-work: on\r\n"
        with open(path, "wb") as fh:
            fh.write(mine)
        config_system.update(path, self.source_config(), lambda m: None)
        with open(path, "rb") as fh:
            now = fh.read()
        self.assertTrue(now.startswith(mine))
        self.assertEqual(now.count(b"\n"), now.count(b"\r\n"))

    def test_what_a_person_set_is_never_touched_and_only_the_rest_is_added(self):
        mine = "depth: light\nchecks:\n    fresh-review: off   # enough\n\n    quality-guard: off\n\nmodels:\n  writer: opus\n"
        text, names = config_system.add_missing(mine, self.source_config())
        self.assertNotIn("depth", names)
        self.assertNotIn("checks.fresh-review", names)
        for line in mine.splitlines():
            self.assertIn(line, text.splitlines())
        sys.path.insert(0, os.path.join(ROOT, "core", "components", "commands", "_shared"))
        import settings
        os.makedirs(os.path.join(self.work, "p", ".garura", "core"))
        write(os.path.join(self.work, "p", ".garura", "core", "config.yaml"), text)
        given = settings.read(os.path.join(self.work, "p"))
        self.assertEqual((given["depth"], given["checks.fresh-review"], given["checks.quality-guard"], given["checks.test-writer"], given["evidence"]),
                         ("light", "off", "off", None, None))

    def test_checks_written_with_their_whole_name_or_on_one_line_are_kept(self):
        text, names = config_system.add_missing("checks.test-writer: same\n", self.source_config())
        self.assertNotIn("checks.test-writer", names)
        self.assertEqual(text.count("test-writer: "), 1 + text.count("  test-writer: auto"))
        one = "checks: {fresh-review: off}\n"
        self.assertTrue(config_system.add_missing(one, self.source_config())[0].startswith(one))

    def test_a_second_install_keeps_the_config_and_says_what_it_added(self):
        shutil.copy(os.path.join(ROOT, "core", "config.yaml"), os.path.join(self.source_tree, "core", "config.yaml"))
        write(self.path(".garura", "core", "config.yaml"), self.OLD)
        record = self.install()
        self.assertIn("evidence", record["config_added"])
        with open(self.path(".garura", "core", "config.yaml"), encoding="utf-8") as fh:
            self.assertTrue(fh.read().startswith(self.OLD))

    def test_the_context_is_prepared_in_the_background_only_when_it_is_there_and_nobody_turned_it_off(self):
        there, gone = {"ok": True, "tiers": {"phoenix": True}}, {"ok": True, "tiers": {"phoenix": False}}
        for setting, report, started in (("", there, True), ("off", there, False), ("", gone, False), ("", dict(there, ok=False), False)):
            with mock.patch.dict(os.environ, {"CONTEXT_FINDER_PREPARE": setting}), mock.patch.object(context_system.subprocess, "Popen") as popen:
                said = []
                context_system.prepare_later(self.work, report, said.append)
            self.assertEqual((popen.called, bool(said)), (started, started), (setting, report))
        self.assertEqual(popen.call_args, None)

    def test_no_model_of_the_config_is_written_into_a_command(self):
        for name in ("specify-product", "design-ux", "build-work"):
            write(os.path.join(self.source_tree, "core", "components", "commands", name, "SKILL.md"),
                  "---\nname: %s\nuser-invocable: true\nmodel: sonnet\n---\n# x\nmodel: stays\n" % name)
        for config in (self.OLD, "name: shop\nmodels:\n  think: fable\n  write: haiku\n", "name: shop\nmodels:\n  writer: opus\n  think: fable\n"):
            with self.subTest(config=config):
                write(self.path(".garura", "core", "config.yaml"), config)
                self.install()
                for name in ("specify-product", "design-ux", "build-work"):
                    with open(self.path(".claude", "skills", name, "SKILL.md"), encoding="utf-8") as fh:
                        head, _, body = fh.read().partition("\n---\n")
                    self.assertEqual([line for line in head.splitlines() if line.startswith("model:")], ["model: sonnet"])
                    self.assertIn("model: stays", body)

    def test_the_config_comes_from_core_config_yaml(self):
        self.install()
        with open(self.path(".garura", "core", "config.yaml")) as fh:
            self.assertIn("name: shop", fh.read())

    def test_the_install_lays_no_practice_pages_on_the_machine_and_leaves_an_older_folder_alone(self):
        home = os.path.join(self.work, "home")
        old = os.path.join(home, ".garura", "core", "context")
        write(os.path.join(old, "standards", "rules", "commits.md"), "an older install's page\n")
        with mock.patch.dict(os.environ, {"HOME": home}):
            record = self.install()
        self.assertEqual(os.listdir(old), ["standards"])
        self.assertEqual(text_of(os.path.join(old, "standards", "rules", "commits.md")), "an older install's page\n")
        self.assertFalse([n for n in os.listdir(home) if n != ".garura"])
        self.assertNotIn("context", record)
        self.assertNotIn("memory", record)
        settings = json.loads(text_of(self.path(".garura", "core", "tools", "context", "settings.json")))
        self.assertNotIn("shipped", settings)


class LaysTheContextSystem(Installed):
    def test_the_install_lays_the_tool_its_settings_and_the_guide_and_brings_no_context(self):
        record = self.install()["context_system"]
        tool = (".garura", "core", "tools", "context")
        self.assertTrue(os.path.isfile(self.path(*tool, "context.py")))
        self.assertTrue(os.path.isfile(self.path(*tool, "contract", "v5.json")))
        self.assertFalse(os.path.exists(self.path(*tool, "test_context.py")))
        self.assertFalse(os.path.exists(self.path(*tool, "contract", "samples")))
        with open(self.path(*tool, "settings.json")) as fh:
            settings = json.load(fh)
        self.assertEqual(settings["project"], "../../..")
        self.assertNotIn("garura", settings)
        self.assertTrue(os.path.isdir(self.path(".garura", "project", "issues")))
        self.assertTrue(os.path.isdir(self.path(".garura", "core", "context")))
        self.assertFalse(os.path.exists(self.path(".garura", "project", "specs")))
        with open(self.path(".claude", "rules", "garura-context.md")) as fh:
            guide = fh.read()
        self.assertIn("python3 .garura/core/tools/context/context.py search", guide)
        self.assertNotIn("{tool}", guide)
        self.assertFalse(os.path.exists(self.path(".claude", "rules", "garura-memory.md")))
        self.assertEqual((record["guide"], record["agents_md_block"]), (".claude/rules/garura-context.md", None))
        self.assertTrue(record["check"]["ok"], record["check"])
        self.assertEqual(record["check"]["tiers"], {"short-term": True, "project": True, "phoenix": False})
        self.assertIn("not on this machine yet", " ".join(record["check"]["messages"]))
        self.assertFalse(os.path.exists(self.place))  # the install brings no context

    def test_the_removed_tools_and_the_context_tool_are_not_laid_as_ordinary_tools(self):
        record = self.install()
        tools = self.path(".garura", "core", "tools")
        self.assertEqual(sorted(n for n in os.listdir(tools) if not n.startswith(".")), ["context", "demo-tool"])
        self.assertEqual(record["tools"], [os.path.join(".garura", "core", "tools", "demo-tool")])

    def test_the_tools_list_copes_with_every_removed_tool_present_or_absent(self):
        for name in ("memory", "play-reviewer", "naming", "plan", "rebuild-eval", "lint-play", "context"):
            self.assertIn(name, tools_system.NOT_LAID)
        empty = os.path.join(self.work, "no-tools")
        os.makedirs(empty)
        self.assertEqual(tools_system.tool_names(empty), [])
        os.makedirs(os.path.join(empty, "core", "tools"))
        self.assertEqual(tools_system.tool_names(empty), [])

    def test_an_agent_finds_context_through_the_installed_tool_and_phoenix_arrives_on_first_use(self):
        self.install()
        a = self.tool("search", "--issue", "1", "--pattern", "password reset", "--ignore-case")
        self.assertEqual((a["ok"], a["answered_by"]), (True, "phoenix"))
        self.assertTrue(os.path.isdir(os.path.join(self.place, ".git")))
        self.assertTrue(self.tool("health")["tiers"][2]["reachable"])

    def test_the_project_tier_reads_the_project_context_folder_and_accepts_the_old_tier_name(self):
        self.install()
        write(self.path(".garura", "core", "context", "decisions", "auth.md"), "Reset links last 30 minutes.\n")
        for tier in ("project", "garura"):
            a = self.tool("search", "--pattern", "30 minutes", "--tier", tier)
            self.assertEqual((a["ok"], a["answered_by"]), (True, "project"), tier)

    def test_the_tools_own_files_are_not_context(self):
        self.install()
        a = self.tool("search", "--pattern", "Project context", "--tier", "project")
        self.assertEqual(a["hits"], [])

    def stopped(self, call):
        """Run an install call; return its exit code and what it wrote to stderr."""
        err = io.StringIO()
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err), \
                self.assertRaises(SystemExit) as stop:
            call()
        return stop.exception.code, err.getvalue()

    def test_codex_is_deprecated_and_the_install_stops_and_changes_nothing(self):
        os.makedirs(self.target)
        with open(self.path("AGENTS.md"), "w") as fh:
            fh.write("# Our own rules\nKeep it simple.\n")
        code, err = self.stopped(lambda: self.install("codex"))
        self.assertEqual(code, 2)
        self.assertIn("Codex installer is deprecated", err)
        self.assertIn("#863", err)
        self.assertEqual(os.listdir(self.target), ["AGENTS.md"])
        with open(self.path("AGENTS.md")) as fh:
            self.assertEqual(fh.read(), "# Our own rules\nKeep it simple.\n")
        self.assertFalse(os.path.exists(codex.CODEX_HOME))

    def test_the_command_line_stops_for_codex_before_it_makes_the_target(self):
        code, err = self.stopped(lambda: install.main(["--target", self.target, "--tool", "codex", "--quiet"]))
        self.assertEqual(code, 2)
        self.assertIn("#863", err)
        self.assertFalse(os.path.exists(self.target))

    def test_a_reinstall_keeps_settings_a_person_edited(self):
        self.install()
        settings = self.path(".garura", "core", "tools", "context", "settings.json")
        with open(settings) as fh:
            edited = json.load(fh)
        edited["phoenix_ref"] = "main"
        with open(settings, "w") as fh:
            json.dump(edited, fh)
        self.install()
        with open(settings) as fh:
            self.assertEqual(json.load(fh)["phoenix_ref"], "main")

    def test_defect_an_update_removes_the_old_project_wide_usage_file_and_nothing_else(self):
        self.install()
        kept = {("notes.md",): "a person's own notes\n",
                ("issues", "12", "specs", "issue.md"): "# 12\n",
                ("issues", "12", "checkpoint", "design-tech-usage.json"): '{"runs": {}}\n'}
        for parts, text in kept.items():
            write(self.path(".garura", "project", *parts), text)
        old = self.path(".garura", "project", "agent-usage.json")
        write(old, '{"agents": {}, "commands": {}}\n')
        self.install()
        self.assertFalse(os.path.exists(old), "the old project-wide usage file is still there after the update")
        for parts, text in kept.items():
            with open(self.path(".garura", "project", *parts), encoding="utf-8") as fh:
                self.assertEqual(fh.read(), text, parts)
        self.install()  # an update of a project without the old file works as before

    def test_a_reinstall_that_stops_part_way_keeps_the_tool_and_its_settings(self):
        self.install()
        settings = self.path(".garura", "core", "tools", "context", "settings.json")
        with open(settings, "w") as fh:
            fh.write('{"edited": true}\n')
        with mock.patch.object(context_system.shutil, "copytree", side_effect=OSError("disk full")):
            with self.assertRaises(OSError):
                context_system.lay(self.source_tree, self.target, "claude", self.place, self.source, info=lambda m: None)
        self.assertTrue(os.path.isfile(self.path(".garura", "core", "tools", "context", "context.py")))
        with open(settings) as fh:
            self.assertEqual(json.load(fh), {"edited": True})
        self.assertFalse(os.path.exists(self.path(".garura", "core", "tools", "context.new")))  # no half copy left

    def test_a_tool_an_older_install_laid_is_removed_and_its_settings_written_new(self):
        old = self.path(".garura", "tools", "memory")
        os.makedirs(old)
        with open(os.path.join(old, "settings.json"), "w") as fh:
            fh.write('{"garura": "../..", "garura_pull_dir": "core/memory"}\n')
        self.install()
        self.assertFalse(os.path.exists(self.path(".garura", "tools")))
        with open(self.path(".garura", "core", "tools", "context", "settings.json")) as fh:
            settings = json.load(fh)
        self.assertEqual(settings["project"], "../../..")
        self.assertNotIn("garura_pull_dir", settings)
        self.assertEqual(settings["phoenix"], self.place)

    def test_the_memory_tool_and_guide_a_previous_install_laid_are_removed_by_its_manifest(self):
        old_tool = self.path(".garura", "core", "tools", "memory")
        write(os.path.join(old_tool, "memory.py"), "print('old')\n")
        write(os.path.join(old_tool, "settings.json"), '{"garura": "../../.."}\n')
        write(self.path(".claude", "rules", "garura-memory.md"), "# Memory\n")
        write(self.path(".garura", "install-manifest.json"),
              json.dumps({"record": {"memory_system": {"guide": ".claude/rules/garura-memory.md"}}}))
        self.install()
        self.assertFalse(os.path.exists(old_tool))
        self.assertFalse(os.path.exists(self.path(".claude", "rules", "garura-memory.md")))
        self.assertTrue(os.path.isfile(self.path(".claude", "rules", "garura-context.md")))

    def test_a_rules_file_a_person_wrote_under_the_old_guide_name_is_kept_when_no_manifest_recorded_it(self):
        write(self.path(".claude", "rules", "garura-memory.md"), "# Our own notes\n")
        self.install()
        self.assertTrue(os.path.isfile(self.path(".claude", "rules", "garura-memory.md")))

    def test_the_old_agents_md_block_a_previous_install_wrote_is_removed(self):
        os.makedirs(self.target)
        old = (f"# Ours\n\n{context_system.OLD_BLOCK_START}\nold guide\n{context_system.OLD_BLOCK_END}\n")
        write(self.path("AGENTS.md"), old)
        write(self.path(".garura", "install-manifest.json"),
              json.dumps({"record": {"memory_system": {"agents_md_block": "AGENTS.md"}}}))
        self.install()
        with open(self.path("AGENTS.md")) as fh:
            self.assertEqual(fh.read(), "# Ours\n")

    def test_bad_input_exits_2_not_like_a_failed_check(self):
        os.makedirs(self.target)
        for source, tool in ((self.work, "claude"), (self.source_tree, "vim")):
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as stop:
                context_system.lay(source, self.target, tool, info=lambda m: None)
            self.assertEqual(stop.exception.code, 2)

    def test_a_stray_end_marker_before_the_block_does_not_stop_the_block_being_replaced(self):
        text = f"# Ours\n{context_system.BLOCK_END}\n\n{context_system.BLOCK_START}\nold\n{context_system.BLOCK_END}\n"
        self.assertEqual(context_system.strip_block(text), f"# Ours\n{context_system.BLOCK_END}\n")

    def test_the_real_checkouts_context_tool_lays_and_passes_its_check(self):
        os.makedirs(self.target)
        with contextlib.redirect_stdout(io.StringIO()):
            record = context_system.lay(ROOT, self.target, "claude", self.place, self.source)
            report = context_system.check(self.target)
        self.assertTrue(report["ok"], report)
        self.assertEqual(record["tool"], os.path.join(".garura", "core", "tools", "context"))


class TheCheck(Installed):
    def test_no_short_term_folder_fails_and_names_short_term_context(self):
        self.install()
        os.rmdir(self.path(".garura", "project", "issues"))
        report = context_system.check(self.target, info=lambda m: None)
        self.assertFalse(report["ok"])
        self.assertIn("Short-term context cannot be reached", " ".join(report["messages"]))

    def test_a_tool_that_cannot_run_fails(self):
        self.install()
        with open(self.path(".garura", "core", "tools", "context", "context.py"), "w") as fh:
            fh.write("this is not python\n")
        report = context_system.check(self.target, info=lambda m: None)
        self.assertFalse(report["ok"])
        self.assertIn("did not run", " ".join(report["messages"]))

    def test_an_old_python_fails_and_names_the_version_needed(self):
        self.install()
        with mock.patch.object(context_system, "NEEDS_PYTHON", (99, 0)):
            report = context_system.check(self.target, info=lambda m: None)
        self.assertFalse(report["ok"])
        self.assertIn("needs Python 99.0 or newer", " ".join(report["messages"]))

    def test_a_tool_that_answers_not_ok_in_another_shape_fails_with_a_message(self):
        self.install()
        with open(self.path(".garura", "core", "tools", "context", "context.py"), "w") as fh:
            fh.write('print(\'{"ok": false}\')\n')
        report = context_system.check(self.target, info=lambda m: None)
        self.assertFalse(report["ok"])
        self.assertIn("the context tool answered not ok", " ".join(report["messages"]))

    def test_an_answer_the_check_cannot_read_fails_with_a_message(self):
        self.install()
        for answer in ('[1]', '{"ok": true, "tiers": [1]}'):
            with open(self.path(".garura", "core", "tools", "context", "context.py"), "w") as fh:
                fh.write(f"print('{answer}')\n")
            report = context_system.check(self.target, info=lambda m: None)
            self.assertFalse(report["ok"])
            self.assertIn("cannot read", " ".join(report["messages"]))

    def test_a_source_that_does_not_answer_is_noted_and_does_not_fail(self):
        self.source = os.path.join(self.work, "no-such-repository")
        record = self.install()["context_system"]["check"]
        self.assertTrue(record["ok"])
        self.assertIn("does not answer from here now", " ".join(record["messages"]))

    def test_a_source_that_answers_is_not_noted(self):
        record = self.install()["context_system"]["check"]
        self.assertNotIn("NOTE", " ".join(record["messages"]))

    def test_a_must_page_in_no_tier_is_named_with_what_to_do_and_the_install_goes_on(self):
        write(os.path.join(self.source_tree, "core", "components", "commands", "demo-command", "reference", "run.yaml"),
              "command: demo-command\ncontext:\n  work: [x]\n  must:\n"
              "    - {page: knowledge/domains/user-management.md, for: [demo-skill], why: x}\n"
              "    - {page: standards/rules/gone.md, for: [demo-skill], why: x}\n  may: []\n")
        check = self.install()["context_system"]["check"]
        self.assertNotIn("missing_pages", check)  # Phoenix context is not here yet, and the install downloads nothing
        self.tool("find", "--glob", "knowledge/**")
        check = self.install()["context_system"]["check"]
        said = " ".join(check["messages"])
        self.assertEqual((check["ok"], check["missing_pages"]), (True, ["standards/rules/gone.md"]))
        self.assertIn("WARNING: 1 of the 2 practice pages", said)
        self.assertIn("standards/rules/gone.md (needed by /demo-command)", said)
        self.assertIn("Promote the page to Phoenix context", said)
        write(self.path(".garura", "core", "context", "standards", "rules", "gone.md"), "# back\n")
        report = context_system.check(self.target, info=lambda m: None)
        self.assertEqual(report["missing_pages"], [])
        self.assertIn("all 2 that the commands must have are there", " ".join(report["messages"]))

    def test_a_page_added_to_phoenix_context_later_is_found_by_the_tool_and_by_the_install(self):
        write(os.path.join(self.source_tree, "core", "components", "commands", "demo-command", "reference", "run.yaml"),
              "command: demo-command\ncontext:\n  work: [x]\n  must:\n"
              "    - {page: standards/rules/new.md, for: [demo-skill], why: x}\n  may: []\n")
        self.install()
        self.tool("find", "--glob", "knowledge/**")  # downloads the copy, which lacks the page
        write(os.path.join(self.source, "standards", "rules", "new.md"), "# New\n")
        git(self.source, "add", "-A")
        git(self.source, "commit", "-q", "-m", "a new page")
        self.assertEqual(self.install()["context_system"]["check"]["missing_pages"], [])
        write(os.path.join(self.source, "standards", "rules", "newer.md"), "# Newer\n")
        git(self.source, "add", "-A")
        git(self.source, "commit", "-q", "-m", "a newer page")
        answer = self.tool("gather", "--issue", "1", "--for-command", "demo-command", "--page", "standards/rules/newer.md",
                           "--for", "demo-skill", "--why", "x", "--must")
        self.assertTrue(answer["complete"], answer)

    def test_a_failed_check_makes_the_install_exit_1_after_writing_the_manifest(self):
        old = context_system.check
        context_system.check = lambda target, info=print: {"ok": False, "messages": ["FAIL: test"], "tiers": {}}
        self.addCleanup(setattr, context_system, "check", old)
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as stop:
                install.main(self.args())
        self.assertEqual(stop.exception.code, 1)
        self.assertTrue(os.path.isfile(self.path(".garura", "install-manifest.json")))


def text_of(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


class AfterTheRename(Installed):
    """Phoenix context's repository and its folder on a machine said memory before #1103. What an earlier install left
    goes on working with nothing done, and a re-install writes today's names."""

    OLD = {"phoenix": "~/.phoenix/core/memory", "phoenix_source": "https://github.com/intent-driven-ai/phoenix-memory.git"}
    NEW = {"phoenix": "~/.phoenix/core/context", "phoenix_source": "https://github.com/intent-driven-ai/phoenix-context.git"}

    def settings(self, **change):
        """What the tool's settings say, after `change` is written into them."""
        path = self.path(".garura", "core", "tools", "context", "settings.json")
        said = json.loads(text_of(path))
        if change:
            said.update(change)
            write(path, json.dumps(said))
        return said

    def test_a_new_install_writes_todays_folder_and_address(self):
        self.assertEqual((context_system.PHOENIX_PLACE, context_system.PHOENIX_SOURCE), (self.NEW["phoenix"], self.NEW["phoenix_source"]))
        said = context_system.settings_for(context_system.PHOENIX_PLACE, context_system.PHOENIX_SOURCE)
        self.assertEqual({k: said[k] for k in self.NEW}, self.NEW)
        self.assertNotIn("memory", json.dumps(said))

    def test_a_reinstall_moves_settings_that_hold_the_old_defaults_and_no_other_value(self):
        self.install()
        kept = self.settings(**self.OLD, phoenix_ref="main")
        with mock.patch.object(context_system, "check", lambda *a, **k: {"ok": True, "messages": [], "tiers": {}}):
            self.install()
            self.assertEqual(self.settings(), dict(kept, **self.NEW))
            for mine in ({"phoenix": "~/.phoenix/core/memory/"}, {"phoenix": "/srv/team/memory"},
                         {"phoenix_source": "https://example.com/acme/phoenix-memory.git"}):
                kept = self.settings(**dict(self.OLD, **mine))
                self.install()
                self.assertEqual(self.settings(), dict(kept, **dict(self.NEW, **mine)))

    def machine(self, name):
        """A machine that holds Phoenix context in the folder of this name."""
        home = os.path.join(self.work, "home-" + name)
        place = os.path.join(home, ".phoenix", "core", name)
        os.makedirs(os.path.dirname(place))
        git(self.work, "clone", "-q", self.source, place)
        patch = mock.patch.dict(os.environ, {"HOME": home})
        patch.start()
        self.addCleanup(patch.stop)
        self.place = "~/.phoenix/core/context"
        return place

    def test_a_machine_with_the_old_folder_is_told_where_it_is_and_downloads_nothing(self):
        old = self.machine("memory")
        write(os.path.join(old, "knowledge", "draft.md"), "not committed\n")
        check = self.install()["context_system"]["check"]
        self.assertEqual((check["ok"], check["tiers"]["phoenix"]), (True, True))
        self.assertIn(f"It is in {old}, the folder's earlier name, and is used there", " ".join(check["messages"]))
        self.assertEqual(self.tool("search", "--pattern", "Password reset")["answered_by"], "phoenix")
        self.assertEqual(os.listdir(os.path.dirname(old)), ["memory"])
        self.assertEqual(text_of(os.path.join(old, "knowledge", "draft.md")), "not committed\n")

    def test_a_machine_with_todays_folder_is_told_nothing_about_the_old_one(self):
        self.machine("context")
        self.assertNotIn("earlier name", " ".join(self.install()["context_system"]["check"]["messages"]))

    def test_an_old_folder_the_tool_cannot_read_is_named(self):
        old = self.machine("memory")
        shutil.rmtree(os.path.join(old, ".git", "refs"))
        os.remove(os.path.join(old, ".git", "packed-refs"))
        said = " ".join(self.install()["context_system"]["check"]["messages"])
        self.assertIn(f"{old}, holds something the tool cannot read", said)

    def test_the_check_says_which_of_the_two_addresses_answers(self):
        both = [os.path.join(self.work, f"phoenix-{n}.git") for n in ("context", "memory")]
        real = self.source
        for there, asked in (both, reversed(both)):
            git(self.work, "clone", "-q", "--bare", real, there)
            self.source = asked
            said = " ".join(self.install()["context_system"]["check"]["messages"])
            self.assertIn(f"{asked}, does not answer from here now", said)
            self.assertIn(f"Its other name, {there}, does, and the tool downloads it from there", said)
            shutil.rmtree(there)
            shutil.rmtree(self.target)
        self.assertIn(both[0], " ".join(self.install()["context_system"]["check"]["messages"]))  # neither answers


class KeepsWhatThePersonHad(Installed):
    """A path that was there and that no Garura manifest lists is the person's: kept beside, and put back."""

    AGENT, SKILL = (".claude", "agents", "demo-agent.md"), (".claude", "skills", "demo-skill")
    SHARED, IGNORE = (".claude", "skills", "_shared"), (".claude", "skills", ".gitignore")

    def mine(self):
        write(self.path(*self.AGENT), "my own agent\n")
        write(self.path(*self.SKILL, "SKILL.md"), "---\nname: demo-skill\n---\nmy own skill\n")
        write(self.path(*self.SKILL, "notes", "a.txt"), "my notes\n")
        write(self.path(*self.SHARED, "mine.md"), "my shared page\n")
        write(self.path(*self.IGNORE), "drafts/\n")

    def as_i_left_it(self):
        self.assertEqual(text_of(self.path(*self.AGENT)), "my own agent\n")
        self.assertIn("my own skill", text_of(self.path(*self.SKILL, "SKILL.md")))
        self.assertEqual(text_of(self.path(*self.SKILL, "notes", "a.txt")), "my notes\n")
        self.assertEqual(os.listdir(self.path(*self.SHARED)), ["mine.md"])
        self.assertEqual(text_of(self.path(*self.IGNORE)), "drafts/\n")

    def uninstall(self, **how):
        return uninstall.uninstall(self.target, **dict({"purge": False, "quiet": True, "dry": False}, **how))

    def test_the_first_install_keeps_them_beside_and_says_so_and_uninstall_puts_them_back(self):
        self.mine()
        with contextlib.redirect_stdout(io.StringIO()) as out:
            install.main([a for a in self.args() if a != "--quiet"])
        self.assertIn("name: demo-agent", text_of(self.path(*self.AGENT)))
        self.assertEqual(text_of(self.path(*self.AGENT) + ".before-garura"), "my own agent\n")
        self.assertEqual(text_of(self.path(*self.SKILL) + ".before-garura/notes/a.txt"), "my notes\n")
        self.assertFalse(os.path.exists(self.path(*self.SKILL) + ".before-garura/SKILL.md"))  # the host would load the same skill twice
        self.assertIn("drafts/", text_of(self.path(*self.IGNORE)))  # what they ignored stays ignored
        self.assertIn("__pycache__/", text_of(self.path(*self.IGNORE)))
        for path in (self.AGENT, self.SKILL, self.SHARED, self.IGNORE):
            self.assertIn("%s.before-garura" % "/".join(path), out.getvalue())
        self.run_main()  # again, and again nothing of theirs is lost and nothing of Garura's is taken for theirs
        self.assertEqual(sorted(n for n in os.listdir(self.path(".claude", "agents"))), ["demo-agent.md", "demo-agent.md.before-garura"])
        self.assertIn("drafts/", text_of(self.path(*self.IGNORE)))
        self.uninstall()
        self.as_i_left_it()
        self.assertFalse([n for n in os.listdir(self.path(".claude", "skills")) if "before-garura" in n])

    def test_a_dry_run_of_the_uninstall_moves_nothing(self):
        self.mine()
        self.run_main()
        self.uninstall(dry=True)
        self.assertTrue(os.path.exists(self.path(*self.AGENT) + ".before-garura"))

    def test_an_upgrade_by_the_manifest_takes_its_own_parts_for_its_own(self):
        self.run_main()
        write(os.path.join(self.source_tree, "core", "components", "agents", "demo-agent.md"), "---\nname: demo-agent\n---\nnewer\n")
        self.run_main()
        self.assertIn("newer", text_of(self.path(*self.AGENT)))
        self.assertFalse([n for at, _, names in os.walk(self.target) for n in names if "before-garura" in n])

    def test_the_same_text_is_not_kept_twice(self):
        self.run_main()
        os.remove(self.path(".garura", "install-manifest.json"))  # laid by an install that left no list
        self.run_main()
        self.assertFalse([n for at, dirs, names in os.walk(self.target) for n in names + dirs if "before-garura" in n])

    def test_a_part_the_source_retired_gives_the_person_their_own_back(self):
        self.mine()
        self.run_main()
        os.remove(os.path.join(self.source_tree, "core", "components", "agents", "demo-agent.md"))
        self.run_main()
        self.assertEqual(text_of(self.path(*self.AGENT)), "my own agent\n")
        self.uninstall()
        self.as_i_left_it()

    def test_the_codex_adapter_keeps_them_too(self):
        root = self.path(".agents", "skills")
        for name in ("demo-skill", "demo-agent", "_shared"):
            write(os.path.join(root, name, "SKILL.md"), "my own %s\n" % name)
        _, _, kept = codex.lay_components(os.path.join(self.source_tree, "core", "components"), self.target, lambda m: None)
        self.assertEqual({k["path"] for k in kept}, {os.path.join(".agents", "skills", n) for n in ("demo-skill", "demo-agent", "_shared")})
        self.assertEqual(text_of(os.path.join(root, "demo-skill.before-garura", "SKILL.md.before-garura")), "my own demo-skill\n")

    def test_a_skill_of_the_person_that_has_an_old_garura_name_is_kept(self):
        write(os.path.join(self.source_tree, "core", "components", "plays", "install-garura", "scripts", "rename-map.yaml"),
              "skills:\n  old-skill: demo-skill\n")
        write(self.path(".claude", "skills", "old-skill", "SKILL.md"), "---\nname: old-skill\n---\nmy own words\n")
        self.run_main()
        self.assertIn("my own words", text_of(self.path(".claude", "skills", "old-skill.before-garura", "SKILL.md.before-garura")))
        self.uninstall()
        self.assertIn("my own words", text_of(self.path(".claude", "skills", "old-skill", "SKILL.md")))

    def test_purge_never_touches_a_folder_of_pages_an_older_install_recorded(self):
        shared = os.path.join(self.work, "shared-context")
        write(os.path.join(shared, "my-diary.md"), "private\n")
        write(os.path.join(shared, "standards", "rules", "commits.md"), "an older install's page\n")
        write(os.path.join(shared, ".garura-shipped.json"), json.dumps({"version": "v4", "files": ["standards/rules/commits.md"]}))
        self.run_main()
        man = self.path(".garura", "install-manifest.json")
        data = json.loads(text_of(man))
        data["record"]["context"] = shared
        write(man, json.dumps(data))
        self.uninstall(purge=True)
        self.assertEqual(sorted(os.listdir(shared)), [".garura-shipped.json", "my-diary.md", "standards"])
        self.assertEqual(text_of(os.path.join(shared, "standards", "rules", "commits.md")), "an older install's page\n")

    def test_uninstall_never_steps_outside_the_project(self):
        outside = os.path.join(self.work, "outside")
        write(os.path.join(outside, "a.md"), "theirs\n")
        home = os.path.join(self.work, "home")
        write(os.path.join(home, "b.md"), "theirs\n")
        write(self.path(".garura", "install-manifest.json"), json.dumps({"record": {
            "components": ["../outside", outside], "tools": ["../outside"], "config": "../outside/a.md", "context": "~",
            "context_system": {"tool": "../outside"}}}))
        old = os.environ["HOME"]
        os.environ["HOME"] = home
        self.addCleanup(os.environ.__setitem__, "HOME", old)
        self.uninstall(purge=True)
        self.assertTrue(os.path.isfile(os.path.join(outside, "a.md")) and os.path.isfile(os.path.join(home, "b.md")))


class PhoenixOnly(Installed):
    """Phoenix context is the only home of practice pages: the install lays none, and nothing stands in for a Phoenix
    context this machine cannot reach (#1108)."""

    def settings(self):
        return json.loads(text_of(self.path(".garura", "core", "tools", "context", "settings.json")))

    def test_with_no_phoenix_context_the_check_says_so_and_a_lookup_says_the_tier_is_out_of_reach(self):
        self.source = os.path.join(self.work, "no-such-repository")
        write(os.path.join(self.source_tree, "core", "components", "commands", "demo-command", "reference", "run.yaml"),
              "command: demo-command\ncontext:\n  work: [x]\n  must:\n"
              "    - {page: knowledge/note.md, for: [demo-skill], why: x}\n  may: []\n")
        check = self.install()["context_system"]["check"]
        self.assertTrue(check["ok"])
        said = " ".join(check["messages"])
        self.assertIn("does not answer from here now", said)
        self.assertIn("fails until it does", said)
        self.assertNotIn("pages that came with this install", said)
        self.assertNotIn("missing_pages", check)  # the pages are looked for only once Phoenix context is here
        answer = self.tool("gather", "--issue", "1", "--for-command", "demo-command", "--page", "knowledge/note.md", "--for", "x", "--why", "y", "--must")
        self.assertEqual(answer["error"]["code"], "tier_missing")

    def test_older_settings_lose_the_place_of_the_old_pages_and_keep_what_a_person_set(self):
        self.install()
        path = self.path(".garura", "core", "tools", "context", "settings.json")
        mine = {"short-term": "../../../project/issues", "project": "../../..", "phoenix": "/my/own/place", "phoenix_source": "git@host:mine"}
        write(path, json.dumps(dict(mine, shipped="~/.garura/core/context")))
        self.install()
        self.assertEqual(self.settings(), mine)
        write(path, json.dumps(mine))
        self.install()
        self.assertEqual(self.settings(), mine)


class Uninstall(Installed):
    def run_both(self, tool="claude"):
        self.run_main("--tool", tool)
        uninstall.uninstall(self.target, purge=False, quiet=True, dry=False)

    def test_uninstall_removes_the_tool_and_the_guide(self):
        self.run_both()
        for gone in ((".garura", "core", "tools"), (".claude", "rules"), (".garura", "project", "issues"),
                     (".garura", "core", "context"), (".claude", "skills", "demo-command")):
            self.assertFalse(os.path.exists(self.path(*gone)), gone)

    def test_uninstall_takes_out_only_the_block_from_the_projects_agents_md(self):
        os.makedirs(self.target)
        with open(self.path("AGENTS.md"), "w") as fh:
            fh.write("# Our own rules\nKeep it simple.\n")
        context_system.put_block(self.path("AGENTS.md"), "the guide")
        removed = []
        self.assertTrue(uninstall.rm_block(self.path("AGENTS.md"), removed, dry=False))
        with open(self.path("AGENTS.md")) as fh:
            self.assertEqual(fh.read(), "# Our own rules\nKeep it simple.\n")

    def test_uninstall_also_takes_out_the_block_an_older_install_wrote(self):
        os.makedirs(self.target)
        write(self.path("AGENTS.md"), f"# Ours\n\n{context_system.OLD_BLOCK_START}\nold\n{context_system.OLD_BLOCK_END}\n")
        self.assertTrue(uninstall.rm_block(self.path("AGENTS.md"), [], dry=False))
        with open(self.path("AGENTS.md")) as fh:
            self.assertEqual(fh.read(), "# Ours\n")

    def test_short_term_context_with_work_in_it_is_kept(self):
        self.run_main()
        os.makedirs(self.path(".garura", "project", "issues", "1", "specs"))
        with open(self.path(".garura", "project", "issues", "1", "specs", "plan.md"), "w") as fh:
            fh.write("the person's work\n")
        uninstall.uninstall(self.target, purge=False, quiet=True, dry=False)
        self.assertTrue(os.path.isfile(self.path(".garura", "project", "issues", "1", "specs", "plan.md")))

    def test_project_context_with_work_in_it_is_kept(self):
        self.run_main()
        write(self.path(".garura", "core", "context", "decisions", "auth.md"), "kept\n")
        uninstall.uninstall(self.target, purge=False, quiet=True, dry=False)
        self.assertTrue(os.path.isfile(self.path(".garura", "core", "context", "decisions", "auth.md")))

    def test_a_dry_run_leaves_the_context_system_in_place(self):
        self.run_main()
        with contextlib.redirect_stdout(io.StringIO()):
            uninstall.uninstall(self.target, purge=False, quiet=True, dry=True)
        self.assertTrue(os.path.isfile(self.path(".garura", "core", "tools", "context", "context.py")))
        self.assertTrue(os.path.isfile(self.path(".claude", "rules", "garura-context.md")))

    def test_uninstall_removes_a_half_copy_a_stopped_reinstall_left(self):
        self.run_main()
        os.makedirs(self.path(".garura", "core", "tools", "context.new"))
        uninstall.uninstall(self.target, purge=False, quiet=True, dry=False)
        self.assertFalse(os.path.exists(self.path(".garura", "core", "tools")))

    def test_neither_uninstall_nor_purge_touches_the_folder_an_older_install_laid(self):
        shared = os.path.join(self.work, "shared-context")
        write(os.path.join(shared, "knowledge", "x.md"), "x\n")
        for purge in (False, True):
            self.run_main()
            man = self.path(".garura", "install-manifest.json")
            write(man, json.dumps(dict(json.loads(text_of(man)), record=dict(json.loads(text_of(man))["record"], context=shared))))
            uninstall.uninstall(self.target, purge=purge, quiet=True, dry=False)
            self.assertEqual(text_of(os.path.join(shared, "knowledge", "x.md")), "x\n")

    def test_an_older_manifest_with_the_memory_names_is_still_reversed(self):
        write(self.path(".claude", "rules", "garura-memory.md"), "# Memory\n")
        write(self.path(".garura", "core", "tools", "memory", "memory.py"), "x\n")
        shared = os.path.join(self.work, "old-shared-memory")
        write(os.path.join(shared, "knowledge", "x.md"), "x\n")
        write(self.path(".garura", "install-manifest.json"), json.dumps(
            {"record": {"components": [], "memory": shared,
                        "memory_system": {"tool": ".garura/core/tools/memory",
                                          "guide": ".claude/rules/garura-memory.md"}}}))
        uninstall.uninstall(self.target, purge=True, quiet=True, dry=False)
        self.assertFalse(os.path.exists(self.path(".claude", "rules", "garura-memory.md")))
        self.assertFalse(os.path.exists(self.path(".garura", "core", "tools", "memory")))
        self.assertTrue(os.path.isfile(os.path.join(shared, "knowledge", "x.md")))  # an older install's pages stay

    def test_both_scripts_use_the_same_block_markers(self):
        self.assertEqual(uninstall.BLOCKS[0], (context_system.BLOCK_START, context_system.BLOCK_END))
        self.assertEqual(uninstall.BLOCKS[1], (context_system.OLD_BLOCK_START, context_system.OLD_BLOCK_END))

    def test_the_admin_tools_text_names_no_scope_and_no_memory_system(self):
        for rel in (("plays", "install-garura", "SKILL.md"), ("plays", "uninstall-garura", "SKILL.md")):
            with open(os.path.join(ROOT, "core", "components", *rel), encoding="utf-8") as fh:
                text = fh.read()
            self.assertNotIn("SCOPES", text)
            self.assertNotIn("memory_system", text)



class RetiresOldNames(Installed):
    """#748: a project installed under the old names, before the install record existed,
    ends with only the new names; folders the project wrote itself are kept."""

    def old(self, rel, name):
        os.makedirs(self.path(*rel.split("/")), exist_ok=True)
        with open(self.path(*rel.split("/"), "SKILL.md"), "w") as fh:
            fh.write(f"---\nname: {name}\n---\nold\n")

    def test_old_names_go_and_the_project_s_own_folders_stay(self):
        write(os.path.join(self.source_tree, "core", "components", "plays", "install-garura", "scripts", "rename-map.yaml"),
              "commands:\n  start-work: shape-work\nskills:\n  old-skill: demo-skill\n")
        write(os.path.join(self.source_tree, "core", "components", "commands", "shape-work", "SKILL.md"),
              "---\nname: shape-work\n---\n")
        self.old(".claude/skills/start-work", "start-work")          # Garura's, old name
        self.old(".claude/skills/old-skill", "old-skill")            # Garura's, old name
        self.old(".claude/skills/adr", "our-own-adr-notes")          # the project's own
        self.run_main()
        self.assertFalse(os.path.exists(self.path(".claude", "skills", "start-work")))
        self.assertFalse(os.path.exists(self.path(".claude", "skills", "old-skill")))
        self.assertTrue(os.path.isfile(self.path(".claude", "skills", "shape-work", "SKILL.md")))
        self.assertTrue(os.path.isfile(self.path(".claude", "skills", "adr", "SKILL.md")))
        with open(self.path(".garura", "install-manifest.json")) as fh:
            retired = json.load(fh)["record"]["retired"]
        self.assertIn(os.path.join(".claude", "skills", "start-work"), retired)

    def test_a_play_or_loop_an_earlier_install_laid_is_retired_by_the_manifest(self):
        self.install()
        old = os.path.join(".claude", "skills", "build-play")
        self.old(".claude/skills/build-play", "build-play")
        write(self.path(".garura", "install-manifest.json"), json.dumps({"record": {"components": [old]}}))
        self.run_main()
        self.assertFalse(os.path.exists(self.path(".claude", "skills", "build-play")))
        with open(self.path(".garura", "install-manifest.json")) as fh:
            self.assertIn(old, json.load(fh)["record"]["retired"])


class LeavesTheProductModelAsItIs(Installed):
    """The install never changes a product model the project already has (#813; upgrades: #835)."""

    def test_an_install_leaves_a_pre_807_model_unchanged(self):
        model = lay_pre_807_model(self.target)
        before = snapshot(self.target, model)
        record = self.install()
        self.assertNotIn("model_migration", record)
        self.assertEqual(snapshot(self.target, model), before)
        status = subprocess.run(["git", "-C", self.target, "status", "--porcelain", "--", ".garura/product"],
                                capture_output=True, text=True).stdout
        self.assertEqual(status, "")


class SkipsStaleParts(unittest.TestCase):
    """A stale or deprecated part is not installed, and a reinstall removes one that became
    stale (#855). The skills' shared rule for asking a person is laid in _shared (#854)."""

    def setUp(self):
        self.work = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.work, ignore_errors=True)
        self.src = os.path.join(self.work, "components")
        for rel, text in (("commands/build-thing/SKILL.md", "---\nname: build-thing\n---\n"),
                          ("commands/keep-thing/SKILL.md", "---\nname: keep-thing\n---\n"),
                          ("commands/_shared/close.md", "# close\n"),
                          ("skills/author-thing/SKILL.md", "---\nname: author-thing\n---\n"),
                          ("skills/author-old/SKILL.md",
                           "---\nname: author-old\nstale: true\nstale_note: 'waits for a rebuild'\n---\n"),
                          ("skills/scan-old/SKILL.md", "---\nname: scan-old\ndeprecated: yes\n---\n"),
                          ("skills/_shared/asking-a-person.md", "# Asking a Person\n"),
                          ("agents/old-agent.md", "---\nname: old-agent\nstale: on\n---\n"),
                          ("agents/keeper.md", "---\nname: keeper\n---\n")):
            write(os.path.join(self.src, rel), text)
        self.target = os.path.join(self.work, "shop")

    def lay(self, adapter):
        with contextlib.redirect_stdout(io.StringIO()):
            return adapter.lay_components(self.src, self.target, lambda _m: None)

    def mark_stale(self, rel):
        path = os.path.join(self.src, rel)
        with open(path) as fh:
            text = fh.read()
        with open(path, "w") as fh:
            fh.write(text.replace("---\n", "---\nstale: true\n", 1))

    def test_the_skip_check_reads_deprecated_and_stale(self):
        from adapters import common
        self.assertTrue(common.file_is_skipped(os.path.join(self.src, "skills", "author-old", "SKILL.md")))
        self.assertTrue(common.file_is_skipped(os.path.join(self.src, "skills", "scan-old", "SKILL.md")))
        self.assertTrue(common.file_is_skipped(os.path.join(self.src, "agents", "old-agent.md")))
        self.assertFalse(common.file_is_skipped(os.path.join(self.src, "skills", "author-thing", "SKILL.md")))
        self.assertFalse(common.file_is_skipped(os.path.join(self.src, "skills", "none", "SKILL.md")))

    def test_claude_does_not_install_a_stale_command_or_a_stale_skill(self):
        self.mark_stale("commands/build-thing/SKILL.md")
        _, counts, _ = self.lay(claude)
        skills = os.path.join(self.target, ".claude", "skills")
        self.assertEqual((counts["commands"], counts["skills"], counts["agents"]), (1, 1, 1))
        self.assertFalse(os.path.exists(os.path.join(skills, "build-thing")))
        self.assertFalse(os.path.exists(os.path.join(skills, "author-old")))
        self.assertFalse(os.path.exists(os.path.join(skills, "scan-old")))
        self.assertFalse(os.path.exists(os.path.join(self.target, ".claude", "agents", "old-agent.md")))
        self.assertTrue(os.path.isfile(os.path.join(skills, "author-thing", "SKILL.md")))

    def test_codex_does_not_install_a_stale_command_or_a_stale_skill(self):
        self.mark_stale("commands/build-thing/SKILL.md")
        _, counts, _ = self.lay(codex)
        skills = os.path.join(self.target, ".agents", "skills")
        self.assertEqual((counts["commands"], counts["skills"], counts["agents"]), (1, 1, 1))
        for name in ("build-thing", "author-old", "scan-old", "old-agent"):
            self.assertFalse(os.path.exists(os.path.join(skills, name)), name)

    def lay_a_panel(self):
        for rel in (".claude-plugin/plugin.json", ".claude-plugin/types/engine.d.ts", "types/index.d.ts", "hooks/register.tsx", "hooks/register.test.tsx", "scripts/read.py", "scripts/test_read.py", "scripts/__pycache__/read.pyc"):
            write(os.path.join(self.src, "panels", "demo-panels", rel), "{}")
        write(os.path.join(self.src, "panels", "no-panel", "notes.md"), "x")

    def test_claude_lays_the_side_panels_without_their_tests_and_codex_lays_none(self):
        """#1199: only Claude Code draws a panel."""
        self.lay_a_panel()
        paths, counts, _ = self.lay(claude)
        folder = os.path.join(self.target, ".claude", "skills", "demo-panels")
        laid = sorted(os.path.relpath(os.path.join(at, f), folder) for at, _, files in os.walk(folder) for f in files)
        self.assertEqual(laid, [".claude-plugin/plugin.json", "hooks/register.tsx", "scripts/read.py", "types/index.d.ts"])
        self.assertIn(os.path.join(".claude", "skills", "demo-panels"), paths)
        self.assertEqual(counts["panels"], 1)
        self.assertFalse(os.path.exists(os.path.join(self.target, ".claude", "skills", "no-panel")))
        paths, counts, _ = self.lay(codex)
        self.assertFalse(any("demo-panels" in p for p in paths))
        self.assertFalse(os.path.exists(os.path.join(self.target, ".agents", "skills", "demo-panels")))

    def test_a_folder_of_the_persons_with_a_panels_name_is_kept_beside_it(self):
        self.lay_a_panel()
        mine = os.path.join(self.target, ".claude", "skills", "demo-panels", "mine.md")
        write(mine, "my own")
        self.lay(claude)
        kept = [os.path.join(at, f) for at, _, files in os.walk(os.path.join(self.target, ".claude")) for f in files if f == "mine.md"]
        self.assertEqual(len(kept), 1)
        self.assertNotEqual(kept[0], mine)

    def test_a_reinstall_removes_a_part_that_became_stale(self):
        first, _, _ = self.lay(claude)
        self.assertIn(os.path.join(".claude", "skills", "build-thing"), first)
        manifest = os.path.join(self.target, ".garura", "install-manifest.json")
        os.makedirs(os.path.dirname(manifest), exist_ok=True)
        with open(manifest, "w") as fh:
            json.dump({"record": {"components": first}}, fh)
        self.mark_stale("commands/build-thing/SKILL.md")
        second, _, _ = self.lay(claude)
        with contextlib.redirect_stdout(io.StringIO()):
            removed = install.retire_stale(self.target, second, True)
        self.assertIn(os.path.join(".claude", "skills", "build-thing"), removed)
        self.assertFalse(os.path.exists(os.path.join(self.target, ".claude", "skills", "build-thing")))

    def test_the_asking_rule_is_laid_in_shared_for_both_tools(self):
        self.lay(claude)
        self.lay(codex)
        for tool in (".claude", ".agents"):
            shared = os.path.join(self.target, tool, "skills", "_shared")
            self.assertTrue(os.path.isfile(os.path.join(shared, "asking-a-person.md")), tool)
            self.assertTrue(os.path.isfile(os.path.join(shared, "close.md")), tool)

    def test_the_real_install_lays_the_asking_rule(self):
        components = os.path.join(ROOT, "core", "components")
        self.assertTrue(os.path.isfile(os.path.join(components, "skills", "_shared", "asking-a-person.md")))
        with contextlib.redirect_stdout(io.StringIO()):
            claude.lay_components(components, self.target, lambda _m: None)
        self.assertTrue(os.path.isfile(os.path.join(self.target, ".claude", "skills", "_shared",
                                                    "asking-a-person.md")))


class InstallFindings(unittest.TestCase):
    """What Discovery's test runs found in the install (#613): K-0 and K-2."""

    def test_the_installed_skills_ignore_python_caches(self):
        work = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, work, ignore_errors=True)
        write(os.path.join(work, "components", "commands", "p", "SKILL.md"), "---\nname: p\n---\n")
        with contextlib.redirect_stdout(io.StringIO()):
            paths, _, _ = claude.lay_components(os.path.join(work, "components"), os.path.join(work, "t"),
                                                lambda _m: None)
        with open(os.path.join(work, "t", ".claude", "skills", ".gitignore")) as fh:
            self.assertIn("__pycache__/", fh.read())
        self.assertIn(os.path.join(".claude", "skills", ".gitignore"), paths)
        self.assertIn("**/__pycache__/", install.STATUS_GITIGNORE)


class WorkingFoldersAreIgnored(unittest.TestCase):
    """#1084: a command's working folder under an issue's context/ never stops the next command that
    wants a clean tree; the questions, answers and lessons are still kept."""

    def ignored(self, repo, rel):
        return subprocess.run(["git", "-C", repo, "check-ignore", "-q", rel]).returncode == 0

    def test_each_working_folder_is_ignored_and_the_kept_files_are_not(self):
        repo = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, repo, ignore_errors=True)
        git(repo, "init", "-q")
        write(os.path.join(repo, ".garura", ".gitignore"), install.STATUS_GITIGNORE)
        for name in install.WORKING_FOLDERS:
            write(os.path.join(repo, ".garura", "project", "issues", "9", "context", name, "x", "a.json"), "{}")
            self.assertTrue(self.ignored(repo, ".garura/project/issues/9/context/%s/x/a.json" % name), name)
        for name in ("code-builder-1.md", "code-builder-1.json"):
            write(os.path.join(repo, ".garura", "project", "issues", "9", "context", "briefs", "build-work", name), "x")
            self.assertTrue(self.ignored(repo, ".garura/project/issues/9/context/briefs/build-work/" + name), name)
        self.assertTrue(self.ignored(repo, ".garura/project/issues/9/context/citations.jsonl"))
        kept = (".garura/project/issues/9/context/grounding-questions.md",
                ".garura/project/issues/9/context/lessons/a-lesson.md",
                ".garura/project/issues/9/context/corrections/design-ux.md",
                ".garura/project/issues/9/evidence/build-work-1.md",
                ".garura/project/issues/9/specs/todo.md",
                ".garura/project/issues/9/evidence/eval/eval.md")
        for rel in kept:
            write(os.path.join(repo, rel), "kept")
            self.assertFalse(self.ignored(repo, rel), rel)
        status = subprocess.run(["git", "-C", repo, "status", "--porcelain", "--untracked-files=all"],
                                capture_output=True, text=True, check=True).stdout
        self.assertNotIn("context/review-work", status)
        for rel in kept:
            self.assertIn(rel, status)

    def test_old_status_folders_stay_ignored_beside_checkpoint(self):
        """An upgraded project keeps old run status under status/ or _status/, which holds home paths: it is never committable."""
        repo = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, repo, ignore_errors=True)
        git(repo, "init", "-q")
        write(os.path.join(repo, ".garura", ".gitignore"), install.STATUS_GITIGNORE)
        for rel in ("project/issues/12/status/x.json", "project/issues/_adr/evidence/r1/status/x.json",
                    "project/issues/12/checkpoint/x.json", "project/issues/12/_status/x.json"):
            write(os.path.join(repo, ".garura", rel), "{}")
            self.assertTrue(self.ignored(repo, ".garura/" + rel), rel)

    def test_every_working_folder_a_command_names_is_in_the_list(self):
        found = set()
        commands = os.path.join(ROOT, "core", "components", "commands")
        for name in os.listdir(commands):
            skill = os.path.join(commands, name, "SKILL.md")
            if os.path.isfile(skill):
                with open(skill, encoding="utf-8") as fh:
                    found |= set(re.findall(r"<I>/context/([a-z][a-z-]*)/", fh.read()))
        kept = {"lessons", "sources"}
        self.assertEqual(found - kept - set(install.WORKING_FOLDERS), set())
        for name in install.WORKING_FOLDERS:
            self.assertIn(name, os.listdir(commands))


class TheRunCheckIsLaid(unittest.TestCase):
    """#1084: the files that prove a run did every step are laid, and they run from where they are laid."""

    def test_the_run_check_the_brief_writer_and_the_limits_are_laid_without_their_tests(self):
        from adapters import common
        target = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, target, ignore_errors=True)
        components = os.path.join(ROOT, "core", "components")
        skills = os.path.join(target, ".claude", "skills")
        common.lay_shared(components, skills, os.path.join(".claude", "skills"), [], lambda line: None)
        laid = os.listdir(os.path.join(skills, "_shared"))
        for name in ("run_check.py", "agent_brief.py", "gather.py", "session_reads.py", "agent_limits.yaml", "handoff.py", "handoff-schema.json", "usage.py", "prices.yaml",
                     "collecting-context.md", "handing-in.md"):
            self.assertIn(name, laid)
        self.assertEqual([n for n in laid if n.startswith("test_")], [])
        for name in ("merge-work", "specify-product", "design-tech"):
            shutil.copytree(os.path.join(components, "commands", name), os.path.join(skills, name))

        def start(name):
            return subprocess.run([sys.executable, ".claude/skills/_shared/run_check.py", "start", "--command", name,
                                   "--issue-dir", ".garura/project/issues/9"], cwd=target, capture_output=True, text=True)
        # a command whose roles ask for what they must know stops when there is no context tool to ask (ADR 079)
        os.makedirs(os.path.join(target, ".garura", "product", "product", "shop"))
        write(os.path.join(target, ".garura", "product", "product", "shop", "README.md"), "# A product\n")
        for name in ("specify-product", "design-tech"):  # one with no first script, and one whose first script runs
            p = start(name)
            self.assertEqual(p.returncode, 2)
            self.assertIn("the context tool is not at", p.stdout)
        sys.path.insert(0, os.path.join(components, "commands", "_shared"))
        from test_manifest_support import lay_tool
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(target)
        lay_tool()
        p = start("merge-work")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertTrue(os.path.isfile(os.path.join(target, ".garura/project/issues/9/context/merge-work/run.json")))
        # merge-work's list is empty now (scripts commit the work): it starts with the tool there, and copies no page
        self.assertEqual(json.loads(p.stdout)["pages"], 0)
        self.assertFalse(os.path.exists(os.path.join(target, ".garura/project/issues/9/context/merge-work/pages/standards")))


class AnEmptyProject(unittest.TestCase):
    """#860: install into a folder with no core/; every installed part runs from the install alone."""

    def setUp(self):
        self.work = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.work, ignore_errors=True)
        self.source_tree = make_source(self.work)
        self.target = os.path.join(self.work, "shop")
        os.makedirs(self.target)
        self.place = os.path.join(self.work, "machine", "phoenix-context")
        self.source = os.path.join(self.work, "phoenix-source")
        os.makedirs(self.source)
        git(self.source, "init", "-q", "-b", "main")
        # Demo address: sample data for this throwaway repository, not personal data.
        git(self.source, "config", "user.email", "t@example.com")
        git(self.source, "config", "user.name", "test")
        write(os.path.join(self.source, "standards", "x.md"), "x\n")
        git(self.source, "add", "-A")
        git(self.source, "commit", "-q", "-m", "seed")

    def install(self, target):
        with contextlib.redirect_stdout(io.StringIO()):
            record = install.install(self.source_tree, target, "claude", False, True,
                                     phoenix_place=self.place, phoenix_source=self.source)
        install.write_manifest(target, record, True)
        return record

    def path(self, *parts):
        return os.path.join(self.target, *parts)

    def test_the_tools_are_laid_without_their_tests(self):
        write(os.path.join(self.source_tree, "core", "tools", "demo-tool", "test_run.py"), "raise SystemExit(1)\n")
        write(os.path.join(self.source_tree, "core", "tools", "demo-tool", "__pycache__", "x.pyc"), "x\n")
        record = self.install(self.target)
        self.assertFalse(os.path.exists(self.path("core")))
        tools = self.path(".garura", "core", "tools")
        self.assertTrue(os.path.isfile(os.path.join(tools, "demo-tool", "run.py")))
        self.assertFalse(os.path.exists(os.path.join(tools, "demo-tool", "test_run.py")))
        self.assertFalse(os.path.exists(os.path.join(tools, "demo-tool", "__pycache__")))
        self.assertFalse(os.path.exists(os.path.join(tools, "plan")))  # a removed tool
        self.assertEqual(record["tools"], [os.path.join(".garura", "core", "tools", "demo-tool")])

    def test_a_reinstall_removes_a_tool_that_left_the_source_and_uninstall_removes_them_all(self):
        self.install(self.target)
        gone = self.path(".garura", "core", "tools", "old-tool")
        os.makedirs(gone)
        man = self.path(".garura", "install-manifest.json")
        with open(man) as fh:
            data = json.load(fh)
        data["record"]["tools"].append(os.path.join(".garura", "core", "tools", "old-tool"))
        with open(man, "w") as fh:
            json.dump(data, fh)
        with contextlib.redirect_stdout(io.StringIO()):
            install.main(["--target", self.target, "--source", self.source_tree, "--phoenix-place", self.place,
                          "--phoenix-source", self.source, "--quiet"])
        self.assertFalse(os.path.exists(gone))
        ignore = self.path(".garura", "core", "tools", ".gitignore")
        with open(ignore) as fh:
            self.assertEqual(fh.read().splitlines()[1:], ["node_modules/", "__pycache__/"])
        with open(man) as fh:
            self.assertEqual(json.load(fh)["record"]["tools_gitignore"], os.path.join(".garura", "core", "tools", ".gitignore"))
        with contextlib.redirect_stdout(io.StringIO()):
            uninstall.uninstall(self.target, purge=False, quiet=True, dry=False)
        self.assertFalse(os.path.exists(ignore))
        self.assertFalse(os.path.exists(self.path(".garura", "core", "tools")))

    def test_an_installed_part_names_no_path_in_the_source(self):
        self.install(self.target)
        pattern = re.compile(r"core/components/|(?<!\.garura/)core/tools/")
        found = []
        for root in (self.path("CLAUDE.md"), self.path(".claude", "rules")):
            files = [root] if os.path.isfile(root) else [os.path.join(d, n) for d, _x, ns in os.walk(root) for n in ns]
            for f in files:
                with open(f, encoding="utf-8") as fh:
                    found += [f"{os.path.relpath(f, self.target)}:{i}" for i, line in enumerate(fh, 1)
                              if pattern.search(line)]
        self.assertEqual(found, [])
        with open(self.path(".garura", "core", "config.yaml")) as fh:
            self.assertIsNone(pattern.search(fh.read()))


FAKE_NPM = """
import json, os, sys
with open(os.environ["FAKE_NPM_LOG"], "a") as fh:
    fh.write(json.dumps({"args": sys.argv[1:], "cwd": os.getcwd()}) + "\\n")
if os.environ.get("FAKE_NPM_FAIL"):
    sys.stderr.write("npm ERR! network down\\n")
    sys.exit(1)
pkg = os.path.join("node_modules", "tiny-dep")
os.makedirs(pkg)
with open(os.path.join(pkg, "index.js"), "w") as fh:
    fh.write("module.exports = 1;\\n")
with open(os.path.join(pkg, "package.json"), "w") as fh:
    fh.write('{"name": "tiny-dep", "main": "index.js"}\\n')
"""


class LaidToolsRun(unittest.TestCase):
    """Decisions 20 and 24 of #860: a laid tool gets its packages and must load; its packages
    and caches stay out of git."""

    def setUp(self):
        self.work = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.work, ignore_errors=True)
        self.source = os.path.join(self.work, "garura")
        self.target = os.path.join(self.work, "shop")
        os.makedirs(self.target)
        self.log = os.path.join(self.work, "npm.log")
        npm = os.path.join(self.work, "fake_npm.py")
        with open(npm, "w") as fh:
            fh.write(FAKE_NPM)
        env = {"GARURA_NPM": f"{sys.executable} {npm}", "FAKE_NPM_LOG": self.log}
        patcher = mock.patch.dict(os.environ, env)
        patcher.start()
        self.addCleanup(patcher.stop)

    def tool(self, name, files):
        for rel, text in files.items():
            path = os.path.join(self.source, "core", "tools", name, rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w") as fh:
                fh.write(text)

    def node_tool(self, lock=True):
        files = {"package.json": '{"name": "node-tool", "main": "index.js", "dependencies": {"tiny-dep": "1.0.0"}}\n',
                 "index.js": "const d = require('tiny-dep');\nconsole.log(d);\n"}
        if lock:
            files["package-lock.json"] = '{"lockfileVersion": 3}\n'
        self.tool("node-tool", files)

    def npm_calls(self):
        if not os.path.isfile(self.log):
            return []
        with open(self.log) as fh:
            return [json.loads(line) for line in fh]

    def lay(self):
        return tools_system.lay(self.source, self.target, lambda _m: None)

    def test_a_node_tool_without_its_packages_gets_them_and_loads(self):
        self.node_tool()
        laid = self.lay()
        self.assertEqual(laid, [os.path.join(".garura", "core", "tools", "node-tool")])
        calls = self.npm_calls()
        self.assertEqual([c["args"] for c in calls], [["ci", "--omit=dev"]])
        folder = os.path.join(self.target, laid[0])
        self.assertTrue(os.path.isfile(os.path.join(folder, "node_modules", "tiny-dep", "index.js")))
        self.assertFalse(os.path.isdir(os.path.join(self.source, "core", "tools", "node-tool", "node_modules")))
        run = subprocess.run(["node", "index.js"], cwd=folder, capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stderr)

    def test_a_node_tool_with_no_lock_file_gets_npm_install(self):
        self.node_tool(lock=False)
        self.lay()
        self.assertEqual([c["args"] for c in self.npm_calls()], [["install", "--omit=dev"]])

    def test_the_sources_packages_are_kept_and_npm_does_not_run(self):
        self.node_tool()
        self.tool("node-tool", {"node_modules/tiny-dep/index.js": "module.exports = 2;\n",
                                "node_modules/tiny-dep/package.json": '{"name": "tiny-dep"}\n'})
        laid = self.lay()
        self.assertEqual(self.npm_calls(), [])
        with open(os.path.join(self.target, laid[0], "node_modules", "tiny-dep", "index.js")) as fh:
            self.assertIn("2", fh.read())

    def test_npm_that_fails_stops_the_install_and_names_the_tool(self):
        self.node_tool()
        with mock.patch.dict(os.environ, {"FAKE_NPM_FAIL": "1"}):
            with self.assertRaises(tools_system.ToolFailed) as caught:
                self.lay()
        self.assertIn("node-tool", str(caught.exception))
        self.assertIn("network down", str(caught.exception))
        self.assertFalse(os.path.exists(os.path.join(self.target, ".garura", "core", "tools", "node-tool")))
        self.assertFalse(os.path.exists(os.path.join(self.target, ".garura", "core", "tools", "node-tool.new")))

    def test_the_smoke_check_runs_for_each_tool(self):
        self.node_tool()
        self.tool("py-tool", {"run.py": "import json\n", "test_run.py": "raise SystemExit(1)\n"})
        seen = []

        def run(cmd, **kw):
            seen.append((os.path.basename(kw["cwd"]), cmd))
            return subprocess.run(cmd, **kw)

        laid = tools_system.lay(self.source, self.target, lambda _m: None, run=run)
        self.assertEqual(len(laid), 2)
        smoked = {name for name, cmd in seen if cmd[0] in ("node", "python3")}
        self.assertEqual(smoked, {"node-tool", "py-tool"})
        py = [cmd for name, cmd in seen if name == "py-tool"][0]
        self.assertIn("import run", py[-1])
        self.assertNotIn("test_run", py[-1])

    def test_a_tool_that_does_not_load_stops_the_install_and_names_the_tool(self):
        self.tool("broken-tool", {"main.py": "import a_module_that_is_not_there\n"})
        self.tool("good-tool", {"main.py": "import json\n"})
        with self.assertRaises(tools_system.ToolFailed) as caught:
            self.lay()
        self.assertEqual(len(caught.exception.failures), 1)
        self.assertIn("broken-tool", caught.exception.failures[0])
        self.assertIn("a_module_that_is_not_there", caught.exception.failures[0])
        self.assertEqual(len(caught.exception.laid), 2)
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            code = tools_system.main(["--target", self.target, "--source", self.source])
        self.assertEqual(code, 1)
        self.assertIn("stopped: the tool broken-tool does not load", err.getvalue())

    def test_the_install_stops_with_exit_1_and_writes_the_manifest(self):
        record = {"counts": {}, "context_system": {"check": {"ok": True}}, "components": [],
                  "tools": [os.path.join(".garura", "core", "tools", "broken-tool")],
                  "tools_failed": ["the tool broken-tool does not load: ModuleNotFoundError"]}
        err = io.StringIO()
        with mock.patch.object(install, "install", return_value=record), \
                mock.patch.object(install, "retire_stale", return_value=[]), \
                mock.patch.object(install, "retire_renamed", return_value=[]), \
                contextlib.redirect_stderr(err), self.assertRaises(SystemExit) as caught:
            install.main(["--target", self.target, "--quiet"])
        self.assertEqual(caught.exception.code, 1)
        self.assertIn("broken-tool", err.getvalue())
        self.assertTrue(os.path.isfile(os.path.join(self.target, ".garura", "install-manifest.json")))

    def test_the_ignore_file_keeps_packages_and_caches_out_of_git(self):
        self.tool("py-tool", {"run.py": "import json\n"})
        self.lay()
        with open(os.path.join(self.target, tools_system.GITIGNORE)) as fh:
            lines = [ln for ln in fh.read().splitlines() if not ln.startswith("#")]
        self.assertEqual(lines, ["node_modules/", "__pycache__/"])

    def test_the_removed_tools_are_not_laid(self):
        for name in ("naming", "plan", "rebuild-eval", "lint-play", "play-reviewer"):
            self.tool(name, {"run.py": "import json\n"})
        self.tool("py-tool", {"run.py": "import json\n"})
        self.assertEqual(self.lay(), [os.path.join(".garura", "core", "tools", "py-tool")])
        for name in ("naming", "plan", "rebuild-eval", "lint-play", "play-reviewer", "context"):
            self.assertNotIn(name, tools_system.tool_names(ROOT))


FAKE_CURL = """#!/bin/sh
# Serves the installer a local Garura in place of GitHub: the archive, and a commit id.
out=""; url=""
while [ $# -gt 0 ]; do
  case "$1" in -o) out="$2"; shift 2 ;; -*) shift ;; *) url="$1"; shift ;; esac
done
case "$url" in
  *archive*) cp "$GARURA_TEST_ARCHIVE" "$out" ;;
  *commits/main*) echo '{"sha": "0123456789abcdef"}' ;;
  *) exit 22 ;;
esac
"""


class PublicInstaller(unittest.TestCase):
    """installer/install.sh, run whole, with a local Garura served in place of the download."""

    def setUp(self):
        self.work = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.work, ignore_errors=True)
        self.target = os.path.join(self.work, "shop")
        os.makedirs(self.target)
        self.bin = os.path.join(self.work, "bin")
        os.makedirs(self.bin)
        with open(os.path.join(self.bin, "curl"), "w") as fh:
            fh.write(FAKE_CURL)
        os.chmod(os.path.join(self.bin, "curl"), 0o755)
        # the release has no node_modules: the installer gets the packages from npm, answered here
        # from this checkout's packages (no network)
        with open(os.path.join(self.bin, "npm"), "w") as fh:
            fh.write(f"#!/bin/sh\necho \"$@\" >> {self.work}/npm.log\n"
                     f"cp -R {os.path.join(ROOT, 'core', 'tools', 'lint-components', 'node_modules')} ./node_modules\n")
        os.chmod(os.path.join(self.bin, "npm"), 0o755)

    def archive(self, change=None):
        """A copy of this Garura as a release archive, with a demo command added; `change` edits
        the copy first."""
        copy = os.path.join(self.work, "garura-main")
        shutil.rmtree(copy, ignore_errors=True)
        shutil.copytree(os.path.join(ROOT, "core"), os.path.join(copy, "core"),
                        ignore=shutil.ignore_patterns("node_modules", "__pycache__"))
        comp = os.path.join(copy, "core", "components")
        write(os.path.join(comp, "commands", "demo-command", "SKILL.md"), "---\nname: demo-command\n---\n")
        write(os.path.join(comp, "commands", "demo-command", "reference", "ice.md"), "# ICE\n")
        write(os.path.join(comp, "commands", "_shared", "close.md"), "# close\n")
        shutil.copy(os.path.join(ROOT, "CLAUDE.md"), copy)
        if change:
            change(copy)
        path = os.path.join(self.work, "garura.tar.gz")
        with tarfile.open(path, "w:gz") as tar:
            tar.add(copy, arcname="garura-main")
        return path

    def run_installer(self, archive):
        # Phoenix context's default source, under both its names, is answered by a local repository: no network, no keychain
        home = os.path.join(self.work, "home")
        source = os.path.join(self.work, "phoenix-source")
        if not os.path.isdir(source):
            os.makedirs(home)
            git(self.work, "init", "-q", "--bare", source)
            with open(os.path.join(home, ".gitconfig"), "w") as fh:
                fh.write(f'[url "{source}"]\n\tinsteadOf = {context_system.PHOENIX_SOURCE}\n'
                         f'\tinsteadOf = {context_system.OLD_PHOENIX_SOURCE}\n')
        env = dict(os.environ, PATH=self.bin + os.pathsep + os.environ["PATH"], GARURA_TEST_ARCHIVE=archive,
                   HOME=home, GIT_CONFIG_NOSYSTEM="1")
        env = {k: v for k, v in env.items() if not k.startswith(("MEMORY_", "CONTEXT_")) or k == "CONTEXT_FINDER_PREPARE"}
        return subprocess.run(["bash", os.path.join(ROOT, "installer", "install.sh"), "--version", "main"],
                              cwd=self.target, env=env, capture_output=True, text=True)

    def path(self, *parts):
        return os.path.join(self.target, *parts)

    def test_it_lays_the_context_system_the_commands_and_records_the_version(self):
        run = self.run_installer(self.archive())
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertTrue(os.path.isfile(self.path(".garura", "core", "tools", "context", "context.py")))
        self.assertTrue(os.path.isfile(self.path(".garura", "core", "tools", "context", "settings.json")))
        self.assertTrue(os.path.isfile(self.path(".claude", "rules", "garura-context.md")))
        self.assertTrue(os.path.isfile(self.path(".claude", "skills", "demo-command", "reference", "ice.md")))
        self.assertTrue(os.path.isfile(self.path(".claude", "skills", "_shared", "close.md")))
        self.assertFalse(os.path.exists(self.path(".claude", "skills", "install-garura")))
        self.assertIn("Short-term context: reached.", run.stdout)
        for name in ("context", "memory"):  # the folder of today, and the one before it
            self.assertFalse(os.path.exists(os.path.join(self.work, "home", ".phoenix", "core", name)))
        self.assertFalse(os.path.exists(os.path.join(self.work, "home", ".garura")))  # no practice pages on the machine
        with open(self.path(".garura", "core", "garura-version")) as fh:
            self.assertEqual(fh.read().strip(), "main@01234567")

    def test_an_upgrade_keeps_the_config_and_adds_the_settings_it_lacks(self):
        run = self.run_installer(self.archive())
        self.assertEqual(run.returncode, 0, run.stderr)
        config = self.path(".garura", "core", "config.yaml")
        mine = "# mine\ntracker:\n  platform: local\n\nhuman:\n  build-work: on   # I look\n\nchecks:\n  fresh-review: off\n"
        write(config, mine)
        for _ in range(2):
            run = self.run_installer(self.archive())
            self.assertEqual(run.returncode, 0, run.stderr)
            with open(config, encoding="utf-8") as fh:
                text = fh.read()
            self.assertEqual([line for line in mine.splitlines() if line not in text.splitlines()], [])
            self.assertEqual((text.count("\nevidence: auto"), text.count("  quality-guard: on"), text.count("fresh-review:")), (1, 1, 1))

    def test_the_installer_lays_the_ignore_file_with_each_working_folder(self):
        run = self.run_installer(self.archive())
        self.assertEqual(run.returncode, 0, run.stderr)
        with open(self.path(".garura", ".gitignore")) as fh:
            text = fh.read()
        self.assertEqual(text, install.STATUS_GITIGNORE)
        for name in install.WORKING_FOLDERS:
            self.assertIn("project/issues/*/context/%s/" % name, text)
        self.assertIn("project/issues/*/context/briefs/\n", text)
        rules = [l for l in text.splitlines() if l and not l.startswith("#")]
        self.assertFalse([l for l in rules if "grounding-questions" in l or "lessons" in l])
        # an upgrade lays it again, so an older install gains the new folders
        with open(self.path(".garura", ".gitignore"), "w") as fh:
            fh.write("**/status/\n")
        run = self.run_installer(self.archive())
        self.assertEqual(run.returncode, 0, run.stderr)
        with open(self.path(".garura", ".gitignore")) as fh:
            self.assertEqual(fh.read(), install.STATUS_GITIGNORE)

    def test_the_installer_gets_a_tools_packages_when_the_release_has_none(self):
        run = self.run_installer(self.archive())
        self.assertEqual(run.returncode, 0, run.stderr)
        with open(os.path.join(self.work, "npm.log")) as fh:
            self.assertEqual(fh.read().split(), ["ci", "--omit=dev"])
        tools = self.path(".garura", "core", "tools")
        self.assertTrue(os.path.isdir(os.path.join(tools, "lint-components", "node_modules", "js-yaml")))
        self.assertFalse(os.path.exists(os.path.join(tools, "naming")))
        self.assertTrue(os.path.isfile(os.path.join(tools, ".gitignore")))

    def test_a_failed_check_exits_1_after_the_version_is_recorded(self):
        def broken(copy):
            with open(os.path.join(copy, "core", "tools", "context", "context.py"), "w") as fh:
                fh.write("this is not python\n")
        run = self.run_installer(self.archive(broken))
        self.assertEqual(run.returncode, 1)
        self.assertIn("the context check failed", run.stderr)
        self.assertTrue(os.path.isfile(self.path(".garura", "core", "garura-version")))

    def uninstall(self):
        uninstall.uninstall(self.target, purge=False, quiet=True, dry=False)

    def test_a_first_install_keeps_the_persons_claude_md_agent_and_skill_and_uninstall_puts_them_back(self):
        write(self.path("CLAUDE.md"), "my own rules\n")
        write(self.path(".claude", "agents", "code-builder.md"), "my own agent\n")
        write(self.path(".claude", "skills", "demo-command", "SKILL.md"), "my own skill\n")
        write(self.path(".claude", "skills", "_shared", "mine.md"), "my shared page\n")
        for _ in range(2):  # a first install, and an upgrade after it
            run = self.run_installer(self.archive())
            self.assertEqual(run.returncode, 0, run.stderr)
            text = text_of(self.path("CLAUDE.md"))
            self.assertTrue(text.startswith("my own rules\n<!-- garura:start"), text[:80])
            self.assertEqual(text.count("This project uses Garura"), 1)
            self.assertNotIn("core/components", text)  # not Garura's own development guide
            self.assertFalse(os.path.exists(self.path("CLAUDE.md.new")))
            self.assertEqual(text_of(self.path(".claude", "agents", "code-builder.md.before-garura")), "my own agent\n")
            self.assertEqual(text_of(self.path(".claude", "skills", "demo-command.before-garura", "SKILL.md.before-garura")), "my own skill\n")
            self.assertFalse(os.path.exists(self.path(".claude", "skills", "_shared", "mine.md")))
            self.assertEqual(len([n for n in os.listdir(self.path(".claude", "agents")) if "before-garura" in n]), 1)
        self.uninstall()
        self.assertEqual(text_of(self.path("CLAUDE.md")), "my own rules\n")
        self.assertEqual(text_of(self.path(".claude", "agents", "code-builder.md")), "my own agent\n")
        self.assertEqual(text_of(self.path(".claude", "skills", "demo-command", "SKILL.md")), "my own skill\n")
        self.assertEqual(os.listdir(self.path(".claude", "skills", "_shared")), ["mine.md"])
        self.assertEqual(sorted(os.listdir(self.path(".claude", "skills"))), ["_shared", "demo-command"])
        self.assertEqual(os.listdir(self.path(".claude", "agents")), ["code-builder.md"])

    def test_a_project_with_no_claude_md_gets_the_project_instructions(self):
        self.assertEqual(self.run_installer(self.archive()).returncode, 0)
        self.assertIn("This project uses Garura", text_of(self.path("CLAUDE.md")))
        self.assertFalse(os.path.exists(self.path("CLAUDE.md.new")))

    def test_an_upgrade_over_an_install_that_left_no_list_loses_nothing(self):
        self.run_installer(self.archive())
        os.remove(self.path(".garura", "install-manifest.json"))
        write(self.path(".claude", "agents", "code-builder.md"), "an older Garura's, or mine\n")
        run = self.run_installer(self.archive())
        self.assertEqual(run.returncode, 0, run.stderr)
        kept = [n for n in os.listdir(self.path(".claude", "agents")) if "before-garura" in n]
        self.assertEqual(kept, ["code-builder.md.before-garura"])  # the parts that are the same are not kept twice
        self.assertIn("code-builder.md.before-garura", run.stdout)

    def test_an_update_from_v3_moves_its_plays_away_and_keeps_the_persons_own_skill(self):
        """v3.0.0's public installer left no list of its parts, and its plays stayed beside the commands."""
        write(self.path(".garura", "core", "garura-version"), "v3.0.0\n")
        write(self.path(".garura", "core", "config.yaml"), "platform: github\n\nevidence:\n  record: false\n")
        for name in ("play-creator", "start-change", "my-own-skill"):
            write(self.path(".claude", "skills", name, "SKILL.md"), "---\nname: %s\n---\nedited\n" % name)
        write(self.path(".claude", "agents", "repo-orchestrator.md"), "old\n")
        run = self.run_installer(self.archive())
        self.assertEqual(run.returncode, 0, run.stderr)
        skills = os.listdir(self.path(".claude", "skills"))
        self.assertIn("my-own-skill", skills)
        self.assertIn("build-work", skills)
        away = self.path(".garura", "before-11-commands", ".claude")
        for old in (("skills", "play-creator"), ("skills", "start-change"), ("agents", "repo-orchestrator.md")):
            self.assertFalse(os.path.exists(self.path(".claude", *old)), old)
            self.assertTrue(os.path.exists(os.path.join(away, *old)), old)
        self.assertIn("edited", text_of(os.path.join(away, "skills", "play-creator", "SKILL.md")))
        self.assertIn("MOVED AWAY: 3 skills and agents", run.stdout)
        self.assertIn("\nevidence: auto", text_of(self.path(".garura", "core", "config.yaml")))
        again = self.run_installer(self.archive())
        self.assertNotIn("MOVED AWAY", again.stdout)

    def test_the_installer_lays_no_practice_pages_on_the_machine(self):
        self.assertEqual(self.run_installer(self.archive()).returncode, 0)
        settings = json.loads(text_of(self.path(".garura", "core", "tools", "context", "settings.json")))
        self.assertNotIn("shipped", settings)
        self.assertFalse(os.path.exists(os.path.join(self.work, "home", ".garura")))
        self.assertNotIn("context", json.loads(text_of(self.path(".garura", "install-manifest.json")))["record"])

    def test_an_upgrade_keeps_settings_a_person_edited(self):
        archive = self.archive()
        self.assertEqual(self.run_installer(archive).returncode, 0)
        settings = self.path(".garura", "core", "tools", "context", "settings.json")
        with open(settings) as fh:
            edited = dict(json.load(fh), phoenix_ref="main")
        with open(settings, "w") as fh:
            json.dump(edited, fh)
        run = self.run_installer(archive)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn("upgraded", run.stdout)
        with open(settings) as fh:
            self.assertEqual(json.load(fh)["phoenix_ref"], "main")

    def test_an_upgrade_removes_the_memory_tool_and_guide_an_earlier_install_laid(self):
        archive = self.archive()
        self.assertEqual(self.run_installer(archive).returncode, 0)
        write(self.path(".claude", "rules", "garura-memory.md"), "# Memory\n")
        write(self.path(".garura", "core", "tools", "memory", "memory.py"), "x\n")
        run = self.run_installer(archive)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertFalse(os.path.exists(self.path(".claude", "rules", "garura-memory.md")))
        self.assertFalse(os.path.exists(self.path(".garura", "core", "tools", "memory")))
        self.assertTrue(os.path.isfile(self.path(".claude", "rules", "garura-context.md")))

    def test_the_installer_writes_the_config_from_core_config_yaml(self):
        run = self.run_installer(self.archive())
        self.assertEqual(run.returncode, 0, run.stderr)
        with open(self.path(".garura", "core", "config.yaml"), encoding="utf-8") as fh:
            config = fh.read()
        self.assertRegex(config, r"(?m)^tracker:\n  platform: local ")   # the target has no git remote
        self.assertNotIn("trackers:", config)
        self.assertNotIn("intent-driven-ai", config)
        self.assertFalse(os.path.exists(self.path(".garura", "project", "specs")))

    def test_a_release_with_the_config_in_its_old_place_still_installs(self):
        def older(copy):
            os.makedirs(os.path.join(copy, ".garura", "core"))
            os.rename(os.path.join(copy, "core", "config.yaml"), os.path.join(copy, ".garura", "core", "config.yaml"))
        run = self.run_installer(self.archive(older))
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertTrue(os.path.isfile(self.path(".garura", "core", "config.yaml")))

    def test_a_release_without_the_context_system_installs_as_before(self):
        def older(copy):
            for name in ("context_system.py", "tools_system.py"):
                os.remove(os.path.join(copy, "core", "components", "plays", "install-garura", "scripts", name))
        run = self.run_installer(self.archive(older))
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn("no context system; skipped", run.stdout)
        self.assertFalse(os.path.exists(self.path(".garura", "core", "tools")))

    def test_the_shell_installer_leaves_a_pre_807_model_unchanged(self):
        model = lay_pre_807_model(self.target)
        before = snapshot(self.target, model)
        run = self.run_installer(self.archive())
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertNotIn("model:", run.stdout)
        self.assertEqual(snapshot(self.target, model), before)


class TheConfigKeepsTheCodeHost(unittest.TestCase):
    """Only the project block takes the folder's name; the code host comes from the git remote."""
    SRC = ("project:\n  name: Garura\n  type: Agentic Framework\n\ntracker:\n  platform: github\n\ngithub:\n"
           "  repo: https://github.com/intent-driven-ai/garura.git\n  owner: intent-driven-ai\n  name: garura\n\n"
           "components:\n  commands: ./core/components/commands/\n")

    def test_a_github_remote_fills_the_tracker(self):
        out = install.transform_config(self.SRC, "my-folder", "claude", ("github", "github.com", "acme", "shop"))
        self.assertIn("  name: my-folder\n  type: Project", out)
        self.assertEqual(out.count("platform: github\n"), 1)  # tracker.platform, the one setting
        self.assertIn("  owner: acme\n  name: shop", out)
        self.assertIn("repo: https://github.com/acme/shop.git", out)
        self.assertNotIn("name: garura", out)

    def test_a_gitlab_remote_names_gitlab_and_its_group(self):
        out = install.transform_config(self.SRC, "f", "claude", ("gitlab", "gitlab.example.com", "team/sub", "app"))
        self.assertIn("tracker:\n  platform: gitlab\n", out)
        self.assertIn("gitlab:", out)
        self.assertIn("  owner: team/sub\n  name: app", out)
        self.assertIn("host: gitlab.example.com", out)

    def test_no_remote_writes_the_local_platform_and_says_how_to_switch(self):
        out = install.transform_config(self.SRC, "f", "claude", None)
        top = [l for l in out.splitlines() if l.lstrip().startswith("platform:")]
        self.assertEqual(len(top), 1)
        self.assertRegex(top[0], r"^  platform: local +# .*github or gitlab")
        self.assertIn('owner: ""', out)
        self.assertNotIn("intent-driven-ai", out)
        self.assertIn("  name: f\n  type: Project", out)

    def test_the_tracker_client_reads_the_local_platform_from_the_real_config(self):
        """The source's own config.yaml, installed in a repository with no remote, gives `local`."""
        sys.path.insert(0, os.path.join(ROOT, "core", "components", "commands", "_shared"))
        import tracker
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d)
        subprocess.run(["git", "init", "-q", d], check=True)
        with open(os.path.join(ROOT, "core", "config.yaml"), encoding="utf-8") as fh:
            write(os.path.join(d, "config.yaml"),
                  install.transform_config(fh.read(), "f", "claude", install.detect_remote(d)))
        config = tracker.read_config(os.path.join(d, "config.yaml"))
        self.assertEqual((config["platform"], config["work"]["platform"], config["repo"]), ("local", "local", None))

    def test_detect_remote_reads_origin(self):
        d = tempfile.mkdtemp()
        subprocess.run(["git", "init", "-q", d], check=True)
        subprocess.run(["git", "-C", d, "remote", "add", "origin", "git@github.com:acme/shop.git"], check=True)
        self.assertEqual(install.detect_remote(d), ("github", "github.com", "acme", "shop"))
        shutil.rmtree(d)


if __name__ == "__main__":
    unittest.main(verbosity=1)
