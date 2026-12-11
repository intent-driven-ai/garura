"""Tests for the scripts /design-architecture and /design-surface share (#1082). The two plays hold
the same scripts, byte for byte. Run from either scripts folder or from the repo root:
    python3 -m unittest test_design_plays
    python3 -m unittest core/components/plays/design-architecture/scripts/test_design_plays.py
"""

import copy
import filecmp
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
FIX = os.path.join(HERE, "fixtures")
PLAYS = os.path.normpath(os.path.join(HERE, "..", ".."))
AT = "2026-12-11T10:00:00Z"
FOLDERS = {"architecture": ".garura/product/arch", "surfaces": ".garura/product/ux"}
RUN_DIRS = {"architecture": "design-architecture", "surfaces": "design-surface"}


def run(script, *args, cwd=None):
    proc = subprocess.run([sys.executable, os.path.join(HERE, script), *args],
                          capture_output=True, text=True, cwd=cwd)
    return proc.returncode, proc.stdout, proc.stderr


def load_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def load_yaml(path):
    with open(path, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def save_yaml(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        yaml.safe_dump(data, fh, sort_keys=False)


def save_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2)


def read_bytes(path):
    with open(path, "rb") as fh:
        return fh.read()


def read_text(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def git(repo, *args):
    return subprocess.run(["git", "-C", repo, "-c", "user.name=Tester", "-c", "user.email=t@example.com",
                           *args], capture_output=True, text=True, check=True).stdout.strip()


class Base(unittest.TestCase):
    kind = "architecture"

    def setUp(self):
        self.repo = tempfile.mkdtemp()
        shutil.copytree(os.path.join(FIX, "project"), self.repo, dirs_exist_ok=True)
        git(self.repo, "init", "-q", "-b", "main")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-q", "-m", "project")
        self.folder = os.path.join(self.repo, FOLDERS[self.kind])
        self.w = os.path.join(self.repo, ".garura", "project", "issues", "12", "context", RUN_DIRS[self.kind])
        os.makedirs(self.w)

    def tearDown(self):
        shutil.rmtree(self.repo, ignore_errors=True)

    # --- helpers -------------------------------------------------------------------------

    def fixture(self, name):
        return load_yaml(os.path.join(FIX, self.kind, name))

    def gathered(self):
        return load_json(os.path.join(FIX, self.kind, "gathered.json"))

    def put(self, proposal, gathered=None):
        save_yaml(os.path.join(self.w, "proposal.yaml"), proposal)
        save_json(os.path.join(self.w, "gathered.json"), gathered or self.gathered())

    def check_proposal(self):
        out = os.path.join(self.w, "proposal-check.json")
        code, _, err = run("check_proposal.py", "--kind", self.kind, "--proposal", os.path.join(self.w, "proposal.yaml"),
                           "--gathered", os.path.join(self.w, "gathered.json"), "--current-dir", self.folder,
                           "--repo", self.repo, "--out", out)
        self.assertIn(code, (0, 1), err)
        return code, load_json(out)

    def confirm(self, answers, by="the architect"):
        save_json(os.path.join(self.w, "answers.json"), answers)
        out = os.path.join(self.w, "confirmation.json")
        code, _, err = run("record_confirmation.py", "--kind", self.kind,
                           "--proposal", os.path.join(self.w, "proposal.yaml"),
                           "--answers", os.path.join(self.w, "answers.json"), "--by", by, "--at", AT, "--out", out)
        self.assertIn(code, (0, 1), err)
        return code, load_json(out)

    def write_version(self, date="2026-12-11"):
        out = os.path.join(self.w, "write.json")
        code, stdout, err = run("write_version.py", "--kind", self.kind,
                                "--proposal", os.path.join(self.w, "proposal.yaml"),
                                "--confirmation", os.path.join(self.w, "confirmation.json"),
                                "--folder", self.folder, "--date", date, "--out", out)
        return code, (load_json(out) if code == 0 else stdout + err)

    def check_version_file(self):
        out = os.path.join(self.w, f"{self.kind}-check.json")
        code, _, err = run("check_version_file.py", "--kind", self.kind, "--folder", self.folder,
                           "--repo", self.repo, "--out", out)
        self.assertIn(code, (0, 1), err)
        return code, load_json(out)

    def check_versions(self, start):
        out = os.path.join(self.w, "version-check.json")
        code, _, err = run("check_versions.py", "--kind", self.kind, "--folder", self.folder,
                           "--start-head", start, "--repo", self.repo, "--out", out)
        self.assertIn(code, (0, 1), err)
        return code, load_json(out)

    def check_scope(self, start):
        out = os.path.join(self.w, "scope-check.json")
        code, _, err = run("check_scope.py", "--kind", self.kind, "--start-head", start, "--repo", self.repo,
                           "--out", out)
        self.assertIn(code, (0, 1), err)
        return code, load_json(out)

    def first_version(self, fixture="proposal-v1.yaml", by="the architect"):
        """Run a whole first version: check, confirm all, write. Returns the version file."""
        self.put(self.fixture(fixture))
        code, report = self.check_proposal()
        self.assertEqual(code, 0, report["problems"])
        code, _ = self.confirm({"all": "confirm"}, by=by)
        self.assertEqual(code, 0)
        code, report = self.write_version()
        self.assertEqual(code, 0, report)
        self.assertTrue(report["written"])
        return report

    def assert_problem(self, report, *words):
        joined = "\n".join(report["problems"])
        self.assertFalse(report["ok"])
        for word in words:
            self.assertIn(word, joined)


# --- architecture ------------------------------------------------------------------------

class FirstArchitecture(Base):
    def test_proposal_confirm_all_writes_version_one(self):
        start = git(self.repo, "rev-parse", "HEAD")
        report = self.first_version()
        self.assertEqual(report["version"], 1)
        doc = load_yaml(os.path.join(self.folder, "architecture-v001.yaml"))
        self.assertIsNone(doc["replaces"])
        self.assertEqual([p["id"] for p in doc["parts"]], ["web", "api", "db"])
        for part in doc["parts"]:
            self.assertEqual(part["confirmed_by"], "the architect")
            self.assertEqual(part["confirmed_at"], AT)
            self.assertNotIn("status", part)
        self.assertEqual(doc["proposed_not_confirmed"], [])
        self.assertEqual(load_yaml(os.path.join(self.folder, "_current.yaml")), {"version": 1})
        md = read_text(os.path.join(self.folder, "architecture-v001.md"))
        self.assertIn("# Architecture, version 1", md)
        self.assertIn("| web | serves the booking pages | Next.js 15.1 |", md)
        self.assertEqual(self.check_version_file()[0], 0)
        self.assertEqual(self.check_versions(start)[0], 0)
        code, scope = self.check_scope(start)
        self.assertEqual(code, 0, scope["problems"])

    def test_code_already_decides_source_is_the_project_file(self):
        self.first_version()
        doc = load_yaml(os.path.join(self.folder, "architecture-v001.yaml"))
        db = next(p for p in doc["parts"] if p["id"] == "db")
        self.assertEqual(db["source"], "project:docker-compose.yml:2-3")

    def test_write_refuses_to_overwrite_a_version_file(self):
        self.first_version()
        with open(os.path.join(self.folder, "architecture-v002.md"), "w", encoding="utf-8") as fh:
            fh.write("left over\n")
        code, out = self.write_version()
        self.assertEqual(code, 2)
        self.assertIn("never overwritten", out)

    def test_nothing_confirmed_writes_nothing(self):
        self.put(self.fixture("proposal-v1.yaml"))
        self.confirm({"all": "send_back"})
        code, report = self.write_version()
        self.assertEqual(code, 0)
        self.assertFalse(report["written"])
        self.assertFalse(os.path.exists(self.folder))

    def test_confirmation_for_another_proposal_is_refused(self):
        self.put(self.fixture("proposal-v1.yaml"))
        self.confirm({"all": "confirm"})
        proposal = self.fixture("proposal-v1.yaml")
        proposal["parts"][0]["reasons"] = "changed after the person answered"
        save_yaml(os.path.join(self.w, "proposal.yaml"), proposal)
        code, out = self.write_version()
        self.assertEqual(code, 2)
        self.assertIn("different proposal", out)


class GapWithMemoryUpdate(Base):
    def test_gap_names_its_memory_update_and_holds_no_answer(self):
        self.first_version()
        doc = load_yaml(os.path.join(self.folder, "architecture-v001.yaml"))
        self.assertEqual(doc["gaps"], [{"need": "a message queue for reminders", "memory_update": "mu-queue-1"}])
        self.assertEqual(self.check_version_file()[0], 0)

    def test_gap_holding_an_answer_fails(self):
        proposal = self.fixture("proposal-v1.yaml")
        proposal["gaps"][0]["technology"] = {"product": "RabbitMQ", "version": "4.0"}
        self.put(proposal)
        self.assert_problem(self.check_proposal()[1], "holds an answer")

    def test_gap_with_an_update_this_run_did_not_raise_fails(self):
        proposal = self.fixture("proposal-v1.yaml")
        proposal["gaps"][0]["memory_update"] = "mu-other-9"
        self.put(proposal)
        self.assert_problem(self.check_proposal()[1], "did not raise")

    def test_gap_with_no_update_id_and_to_raise_left_fail(self):
        proposal = self.fixture("proposal-v1.yaml")
        proposal["gaps"][0]["memory_update"] = None
        proposal["to_raise"] = [{"need": "a message queue for reminders"}]
        self.put(proposal)
        self.assert_problem(self.check_proposal()[1], "names no memory update", "to_raise")

    def test_gap_in_force_with_an_answer_fails_the_version_check(self):
        self.first_version()
        path = os.path.join(self.folder, "architecture-v001.yaml")
        doc = load_yaml(path)
        doc["gaps"][0]["answer"] = "RabbitMQ"
        save_yaml(path, doc)
        self.assert_problem(self.check_version_file()[1], "holds an answer")


class UpdateToVersionTwo(Base):
    def setUp(self):
        super().setUp()
        self.first_version()
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-q", "-m", "architecture v1")
        self.start = git(self.repo, "rev-parse", "HEAD")
        self.v1_bytes = read_bytes(os.path.join(self.folder, "architecture-v001.yaml"))

    def test_update_keeps_v1_byte_for_byte_and_only_new_items_are_asked(self):
        self.put(self.fixture("proposal-v2.yaml"))
        code, report = self.check_proposal()
        self.assertEqual(code, 0, report["problems"])
        self.assertEqual(report["proposed"], ["part:search", "seam:api->search"])
        self.assertIn("part:web", report["kept"])
        code, conf = self.confirm({"all": "confirm"})
        self.assertEqual(code, 0)
        self.assertEqual(conf["confirmed"], ["part:search", "seam:api->search"])
        code, report = self.write_version(date="2026-12-12")
        self.assertEqual(code, 0, report)
        self.assertEqual(report["version"], 2)
        doc = load_yaml(os.path.join(self.folder, "architecture-v002.yaml"))
        self.assertEqual(doc["replaces"], 1)
        self.assertEqual([p["id"] for p in doc["parts"]], ["web", "api", "db", "search"])
        self.assertEqual(doc["parts"][0]["confirmed_at"], AT)
        self.assertEqual(len(doc["changes"]), 2)
        self.assertEqual(load_yaml(os.path.join(self.folder, "_current.yaml")), {"version": 2})
        self.assertEqual(read_bytes(os.path.join(self.folder, "architecture-v001.yaml")), self.v1_bytes)
        self.assertEqual(self.check_version_file()[0], 0)
        code, versions = self.check_versions(self.start)
        self.assertEqual(code, 0, versions["problems"])
        self.assertIn(".garura/product/arch/architecture-v001.yaml", versions["unchanged_since_start"])
        self.assertEqual(versions["in_force"], 2)
        self.assertEqual(self.check_scope(self.start)[0], 0)

    def test_answer_for_a_kept_item_is_an_error(self):
        self.put(self.fixture("proposal-v2.yaml"))
        code, conf = self.confirm({"all": "confirm", "part:web": "confirm"})
        self.assertEqual(code, 1)
        self.assert_problem(conf, "kept from the version in force")

    def test_kept_item_that_differs_from_the_version_in_force_fails(self):
        proposal = self.fixture("proposal-v2.yaml")
        proposal["parts"][0]["technology"]["version"] = "16.0"
        proposal["changes"].append({"what": "moved web to Next.js 16", "replaced": "web", "why": "a newer release"})
        self.put(proposal)
        self.assert_problem(self.check_proposal()[1], "part:web carries the confirmation")

    def test_changed_item_not_named_in_changes_fails(self):
        proposal = self.fixture("proposal-v2.yaml")
        proposal["changes"] = [proposal["changes"][1]]
        self.put(proposal)
        self.assert_problem(self.check_proposal()[1], "part:search is added since version 1")

    def test_replaces_must_name_the_version_in_force(self):
        proposal = self.fixture("proposal-v2.yaml")
        proposal["replaces"] = None
        self.put(proposal)
        self.assert_problem(self.check_proposal()[1], "replaces is None, but version 1 is in force")

    def test_source_on_a_waiting_memory_update_fails(self):
        gathered = self.gathered()
        gathered["memory_updates_raised"][1]["status"] = "waiting"
        self.put(self.fixture("proposal-v2.yaml"), gathered)
        self.assert_problem(self.check_proposal()[1], "has not approved")

    def test_edited_old_version_fails(self):
        self.put(self.fixture("proposal-v2.yaml"))
        self.confirm({"all": "confirm"})
        self.write_version(date="2026-12-12")
        path = os.path.join(self.folder, "architecture-v001.yaml")
        with open(path, "a", encoding="utf-8") as fh:
            fh.write("# edited\n")
        self.assert_problem(self.check_versions(self.start)[1], "architecture-v001.yaml was edited")

    def test_lost_old_version_fails(self):
        os.remove(os.path.join(self.folder, "architecture-v001.md"))
        self.assert_problem(self.check_versions(self.start)[1], "architecture-v001.md existed", "is gone")

    def test_write_outside_the_folder_fails_the_scope_check(self):
        with open(os.path.join(self.repo, "package.json"), "a", encoding="utf-8") as fh:
            fh.write("\n")
        os.makedirs(os.path.join(self.repo, ".garura", "product", "model"))
        with open(os.path.join(self.repo, ".garura", "product", "model", "page.md"), "w") as fh:
            fh.write("a page\n")
        code, report = self.check_scope(self.start)
        self.assertEqual(code, 1)
        self.assertEqual(report["outside"], [".garura/product/model/page.md", "package.json"])

    def test_commit_during_the_run_fails_the_scope_check(self):
        with open(os.path.join(self.folder, "note.txt"), "w") as fh:
            fh.write("x\n")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-q", "-m", "too early")
        self.assert_problem(self.check_scope(self.start)[1], "not the start commit")


class SentBack(Base):
    def test_sent_back_choice_ends_under_proposed_not_confirmed(self):
        self.put(self.fixture("proposal-v1.yaml"))
        code, conf = self.confirm({"all": "confirm", "part:db": "send_back",
                                   "notes": {"part:db": "check the hosting first"}})
        self.assertEqual(code, 0)
        self.assertIn("part:db", conf["not_confirmed"])
        code, report = self.write_version()
        self.assertEqual(code, 0, report)
        doc = load_yaml(os.path.join(self.folder, "architecture-v001.yaml"))
        self.assertEqual([p["id"] for p in doc["parts"]], ["web", "api"])
        self.assertEqual([f"{s['from']}->{s['to']}" for s in doc["seams"]], ["web->api"])
        left = {e["item"]: e for e in doc["proposed_not_confirmed"]}
        self.assertEqual(left["part:db"], {"item": "part:db", "answer": "sent_back", "note": "check the hosting first"})
        self.assertEqual(left["seam:api->db"]["answer"], "sent_back")
        self.assertIn("part:db is not in force", left["seam:api->db"]["note"])
        code, report = self.check_version_file()
        self.assertEqual(code, 0, report["problems"])

    def test_unknown_key_in_answers_fails(self):
        self.put(self.fixture("proposal-v1.yaml"))
        code, conf = self.confirm({"part:cache": "confirm"})
        self.assertEqual(code, 1)
        self.assert_problem(conf, "does not have")

    def test_no_answer_fails(self):
        self.put(self.fixture("proposal-v1.yaml"))
        code, conf = self.confirm({})
        self.assertEqual(code, 1)
        self.assert_problem(conf, "no answer")


class ArchitectureStructure(Base):
    def proposal(self):
        return self.fixture("proposal-v1.yaml")

    def test_part_with_no_job_fails(self):
        p = self.proposal()
        p["parts"][1]["job"] = ""
        self.put(p)
        self.assert_problem(self.check_proposal()[1], "part:api has no job")

    def test_two_parts_with_one_job_fail(self):
        p = self.proposal()
        p["parts"][2]["job"] = "Serves the booking pages"
        self.put(p)
        self.assert_problem(self.check_proposal()[1], "hold the same job")

    def test_technology_with_no_version_number_fails(self):
        p = self.proposal()
        p["parts"][0]["technology"]["version"] = "latest"
        self.put(p)
        self.assert_problem(self.check_proposal()[1], "part:web names no technology version")

    def test_seam_to_a_missing_part_fails(self):
        p = self.proposal()
        p["seams"][1]["to"] = "cache"
        self.put(p)
        self.assert_problem(self.check_proposal()[1], "names the part 'cache', which is not a part")

    def test_seam_that_says_nothing_crosses_fails(self):
        p = self.proposal()
        p["seams"][0]["crosses"] = " "
        self.put(p)
        self.assert_problem(self.check_proposal()[1], "does not say what crosses it")

    def test_architecture_for_one_slice_fails(self):
        p = self.proposal()
        p["parts"][0]["job"] = "serves the booking pages for sl-booking only"
        self.put(p)
        self.assert_problem(self.check_proposal()[1], "speaks of one slice")

    def test_bad_source_form_fails(self):
        p = self.proposal()
        p["parts"][0]["source"] = "https://nextjs.org/docs"
        self.put(p)
        self.assert_problem(self.check_proposal()[1], "part:web has a source in no allowed form")

    def test_project_source_file_that_does_not_exist_fails(self):
        p = self.proposal()
        p["parts"][0]["source"] = "project:web/package.json:1-3"
        self.put(p)
        self.assert_problem(self.check_proposal()[1], "which does not exist")

    def test_project_source_past_the_end_of_the_file_fails(self):
        p = self.proposal()
        p["parts"][0]["source"] = "project:package.json:3-90"
        self.put(p)
        self.assert_problem(self.check_proposal()[1], "which has 7 lines")

    def test_memory_source_not_gathered_fails(self):
        p = self.proposal()
        p["style"]["source"] = "memory:phoenix:knowledge/architecture/microservices.md:1-5"
        self.put(p)
        self.assert_problem(self.check_proposal()[1], "not one of the learnings gathered")

    def test_memory_source_outside_the_gathered_lines_fails(self):
        p = self.proposal()
        p["style"]["source"] = "memory:phoenix:knowledge/architecture/modular-monolith.md:25-35"
        self.put(p)
        self.assert_problem(self.check_proposal()[1], "not one of the learnings gathered")

    def test_item_with_no_status_and_no_confirmation_fails(self):
        p = self.proposal()
        del p["parts"][0]["status"]
        self.put(p)
        self.assert_problem(self.check_proposal()[1], "part:web is neither marked status: proposed")

    def test_unconfirmed_item_in_force_fails_the_version_check(self):
        self.first_version()
        path = os.path.join(self.folder, "architecture-v001.yaml")
        doc = load_yaml(path)
        del doc["parts"][0]["confirmed_by"]
        save_yaml(path, doc)
        self.assert_problem(self.check_version_file()[1], "part:web is in force with no person's confirmation")


# --- surfaces ----------------------------------------------------------------------------

class FirstSurfaces(Base):
    kind = "surfaces"

    def test_first_surfaces_confirm_all_writes_version_one(self):
        start = git(self.repo, "rev-parse", "HEAD")
        report = self.first_version(by="the product owner")
        self.assertEqual(report["version"], 1)
        doc = load_yaml(os.path.join(self.folder, "surfaces-v001.yaml"))
        self.assertEqual([s["id"] for s in doc["surfaces"]], ["booking-web", "clinic-cli"])
        web = doc["surfaces"][0]
        self.assertEqual(web["confirmed_by"], "the product owner")
        self.assertEqual([g["serves"] for g in web["guidelines"]], ["p1", "profile:accessibility-aa"])
        self.assertEqual(doc["surfaces"][1]["source"], "project:package.json:6-6")
        self.assertEqual(doc["gaps"][0]["memory_update"], "mu-mobile-1")
        md = read_text(os.path.join(self.folder, "surfaces-v001.md"))
        self.assertIn("## Surface booking-web: guidelines", md)
        code, report = self.check_version_file()
        self.assertEqual(code, 0, report["problems"])
        self.assertEqual(self.check_versions(start)[0], 0)
        self.assertEqual(self.check_scope(start)[0], 0)

    def test_guideline_serving_nothing_fails(self):
        p = self.fixture("proposal-v1.yaml")
        p["surfaces"][0]["guidelines"][0]["serves"] = "p9"
        self.put(p)
        self.assert_problem(self.check_proposal()[1], "guideline:booking-web/g1 serves 'p9'")

    def test_guideline_serving_a_property_of_another_surface_fails(self):
        p = self.fixture("proposal-v1.yaml")
        p["surfaces"][1]["properties"][0]["id"] = "p2"
        p["surfaces"][1]["guidelines"][0]["serves"] = "p2"
        p["surfaces"][0]["guidelines"][0]["serves"] = "p2"
        self.put(p)
        self.assert_problem(self.check_proposal()[1], "guideline:booking-web/g1 serves 'p2'")

    def test_kind_not_in_the_list_fails(self):
        p = self.fixture("proposal-v1.yaml")
        p["surfaces"][0]["kind"] = "mobile_app"
        self.put(p)
        self.assert_problem(self.check_proposal()[1], "surface:booking-web has the kind 'mobile_app'")

    def test_surface_with_no_opener_fails(self):
        p = self.fixture("proposal-v1.yaml")
        p["surfaces"][1]["opened_by"] = ""
        self.put(p)
        self.assert_problem(self.check_proposal()[1], "surface:clinic-cli does not say who opens it")

    def test_surface_with_no_guideline_passes_only_with_its_own_gap(self):
        p = self.fixture("proposal-v1.yaml")
        p["surfaces"][1]["guidelines"] = []
        self.put(p)
        self.assert_problem(self.check_proposal()[1], "surface:clinic-cli has no guidelines")
        p["gaps"].append({"need": "clinic-cli: how long an export may take", "memory_update": "mu-mobile-1"})
        self.put(p)
        code, report = self.check_proposal()
        self.assertEqual(code, 0, report["problems"])

    def test_gap_naming_the_surface_without_its_prefix_does_not_count(self):
        p = self.fixture("proposal-v1.yaml")
        p["surfaces"][1]["guidelines"] = []
        p["gaps"].append({"need": "how long a clinic-cli export may take", "memory_update": "mu-mobile-1"})
        self.put(p)
        self.assert_problem(self.check_proposal()[1], "surface:clinic-cli has no guidelines")

    def test_surface_sent_back_takes_its_properties_and_guidelines_with_it(self):
        self.put(self.fixture("proposal-v1.yaml"))
        self.confirm({"all": "confirm", "surface:clinic-cli": "drop"}, by="the product owner")
        code, report = self.write_version()
        self.assertEqual(code, 0, report)
        doc = load_yaml(os.path.join(self.folder, "surfaces-v001.yaml"))
        self.assertEqual([s["id"] for s in doc["surfaces"]], ["booking-web"])
        left = {e["item"]: e["answer"] for e in doc["proposed_not_confirmed"]}
        self.assertEqual(left, {"surface:clinic-cli": "dropped", "property:clinic-cli/p1": "sent_back",
                                "guideline:clinic-cli/g1": "sent_back"})
        self.assertEqual(self.check_version_file()[0], 0)

    def test_surface_update_adds_a_property_and_keeps_v1(self):
        self.first_version(by="the product owner")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-q", "-m", "surfaces v1")
        start = git(self.repo, "rev-parse", "HEAD")
        v1 = load_yaml(os.path.join(self.folder, "surfaces-v001.yaml"))
        p = copy.deepcopy(v1)
        p.update({"version": 2, "replaces": 1, "proposed_not_confirmed": []})
        p["surfaces"][0]["properties"].append({
            "id": "p2", "text": "works on a phone screen", "reasons": "receptionists now book from the front desk tablet",
            "source": "memory:garura:standards/surfaces/web-dashboard.md:30-34", "status": "proposed"})
        p["changes"] = [{"what": "added property booking-web/p2", "replaced": None,
                         "why": "the page must now work on a phone screen"}]
        self.put(p)
        code, report = self.check_proposal()
        self.assertEqual(code, 0, report["problems"])
        self.assertEqual(report["proposed"], ["property:booking-web/p2"])
        self.confirm({"all": "confirm"}, by="the product owner")
        code, report = self.write_version(date="2026-12-12")
        self.assertEqual(code, 0, report)
        self.assertEqual(self.check_version_file()[0], 0)
        code, versions = self.check_versions(start)
        self.assertEqual(code, 0, versions["problems"])
        self.assertEqual(self.check_scope(start)[0], 0)

    def test_two_answers_for_one_property_fail_the_version_check(self):
        start = git(self.repo, "rev-parse", "HEAD")
        self.first_version(by="the product owner")
        path = os.path.join(self.folder, "surfaces-v001.yaml")
        doc = load_yaml(path)
        doc["surfaces"][0]["properties"].append(copy.deepcopy(doc["surfaces"][0]["properties"][0]))
        save_yaml(path, doc)
        self.assert_problem(self.check_versions(start)[1], "Two answers are in force for property booking-web/p1")


# --- the two plays hold one set of scripts -----------------------------------------------

class SameScripts(unittest.TestCase):
    def test_both_plays_hold_identical_script_sets(self):
        a = os.path.join(PLAYS, "design-architecture", "scripts")
        b = os.path.join(PLAYS, "design-surface", "scripts")
        self.assertTrue(os.path.isdir(a) and os.path.isdir(b))

        def files(root):
            out = []
            for folder, dirs, names in os.walk(root):
                dirs[:] = [d for d in dirs if d != "__pycache__"]
                for name in names:
                    if not name.endswith(".pyc"):
                        out.append(os.path.relpath(os.path.join(folder, name), root))
            return sorted(out)

        self.assertEqual(files(a), files(b))
        _, mismatch, errors = filecmp.cmpfiles(a, b, files(a), shallow=False)
        self.assertEqual(mismatch + errors, [])


if __name__ == "__main__":
    unittest.main()
