#!/usr/bin/env python3
"""Tests for context.py. Run from the tool's folder: python3 test_context.py

Every answer the tool gives is also put through the contract check (shape and answer
rules), so the tool cannot drift from contract/v6.json.
"""

import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "contract"))
import check_contract as cc  # noqa: E402
import context  # noqa: E402
import test_pull  # noqa: E402
from test_pull import git, scratch, write  # noqa: E402


class Tiers(test_pull.Tiers):
    """The Phoenix side's throwaway repository, plus a project whose short-term folder sits
    inside project context's root (as the project's own Garura folder holds both)."""

    def setUp(self):
        super().setUp()
        write(self.phoenix, "knowledge/domains/user-management.md",
              "# User management\n## Sign-in\n- Lock the account after five failed sign-ins.\n"
              "## Passwords\n- A reset link expires after one hour.\n")
        self.commit("user management")
        self.project = scratch(self)
        self.garura = os.path.join(self.project, "g")
        self.short = os.path.join(self.garura, "issues")
        os.makedirs(self.short)
        self.env = {"CONTEXT_SHORT_TERM_ROOT": self.short, "CONTEXT_PROJECT_ROOT": self.garura,
                    "CONTEXT_PHOENIX_ROOT": self.phoenix, "CONTEXT_PHOENIX_REF": "main"}

    def ask(self, command, request, env=None):
        """One answer, checked against the contract before the test sees it."""
        answers = context.run(command, request, self.env if env is None else env)
        spec = context.CONTRACT["commands"][command]
        for a in answers:
            if cc.validate(request, spec["request"], context.CONTRACT):
                # a request the contract refuses: the answer must be that refusal
                self.assertEqual(cc.validate(a, spec["response"], context.CONTRACT), [], a)
                self.assertEqual(a["error"]["code"], "bad_request", a)
                continue
            problems = cc.check_sample({"command": command, "request": request, "response": a}, context.CONTRACT)
            self.assertEqual(problems, [], (command, request, a))
        return answers[0]


class LookupOrder(Tiers):
    def test_nothing_anywhere_looks_in_every_tier(self):
        a = self.ask("search", {"issue": 7, "pattern": "checkout"})
        self.assertEqual((a["looked_in"], a["answered_by"], a["hits"]),
                         (["short-term", "project", "phoenix"], None, []))

    def test_goes_up_to_phoenix(self):
        a = self.ask("search", {"issue": 7, "pattern": "reset link"})
        self.assertEqual(a["answered_by"], "phoenix")
        self.assertEqual(a["hits"][0]["path"], "knowledge/domains/user-management.md")
        self.assertEqual(a["hits"][0]["line"], 5)

    def test_the_lowest_tier_answers_first(self):
        write(self.garura, "core/context/decisions/auth.md", "Reset link expires after 30 minutes here.\n")
        write(self.short, "7/notes.md", "reset link: ask the person\n")
        a = self.ask("search", {"issue": 7, "pattern": "reset link", "ignore_case": True})
        self.assertEqual((a["looked_in"], a["answered_by"]), (["short-term"], "short-term"))
        self.assertEqual(a["hits"][0]["path"], "7/notes.md")

    def test_every_tier_does_not_stop(self):
        write(self.garura, "core/context/decisions/auth.md", "Reset link expires after 30 minutes here.\n")
        a = self.ask("search", {"issue": 7, "pattern": "reset link", "ignore_case": True, "every_tier": True})
        self.assertEqual(a["answered_by"], "project")
        self.assertEqual([h["tier"] for h in a["hits"]], ["project", "phoenix"])

    def test_one_tier_only(self):
        a = self.ask("search", {"issue": 7, "pattern": "reset link", "tier": "project"})
        self.assertEqual((a["looked_in"], a["answered_by"]), (["project"], None))

    def test_tier_and_every_tier_is_refused(self):
        a = self.ask("search", {"issue": 7, "pattern": "x", "tier": "project", "every_tier": True})
        self.assertEqual(a["error"]["code"], "bad_request")

    def test_find_by_glob(self):
        a = self.ask("find", {"issue": 7, "glob": "**/user-management.md"})
        self.assertEqual(a["answered_by"], "phoenix")
        self.assertEqual(a["matches"][0]["version"], self.ask("health", {})["tiers"][2]["version"])

    def test_max_truncates(self):
        a = self.ask("search", {"issue": 7, "pattern": "e", "tier": "phoenix", "max": 2})
        self.assertEqual((len(a["hits"]), a["truncated"]), (2, True))

    def test_fixed_text_and_a_bad_pattern(self):
        self.assertEqual(self.ask("search", {"issue": 7, "pattern": "(one", "fixed": True})["answered_by"], None)
        self.assertEqual(self.ask("search", {"issue": 7, "pattern": "(one"})["error"]["code"], "bad_request")


class ShortTerm(Tiers):
    def setUp(self):
        super().setUp()
        write(self.short, "613/specs/plan.md", "old notes about the reset link\n")

    def test_another_issue_never_answers(self):
        a = self.ask("search", {"issue": 7, "pattern": "reset link"})
        self.assertEqual(a["answered_by"], "phoenix")

    def test_short_term_is_not_garura_context(self):
        a = self.ask("find", {"issue": 7, "glob": "**/plan.md", "tier": "project"})
        self.assertEqual(a["matches"], [])

    def test_reading_another_issue_is_refused(self):
        a = self.ask("read", {"issue": 7, "tier": "short-term", "path": "613/specs/plan.md"})
        self.assertEqual(a["error"]["code"], "bad_request")

    def test_paths_that_step_outside_are_refused(self):
        for command, request in (("find", {"issue": 7, "glob": "../613/**"}),
                                 ("search", {"issue": 7, "pattern": "x", "glob": "../613/**"}),
                                 ("read", {"issue": 7, "tier": "project", "path": "../x.md"})):
            self.assertEqual(self.ask(command, request)["error"]["code"], "bad_request", command)

    def test_own_issue_paths_carry_the_issue(self):
        write(self.short, "7/specs/plan.md", "the plan\n")
        a = self.ask("find", {"issue": 7, "glob": "specs/*.md"})
        self.assertEqual([m["path"] for m in a["matches"]], ["7/specs/plan.md"])


class AnIssueNamedByAKey(Tiers):
    """An issue may be PAY-123 on a tracker that names its issues so (#1203)."""

    def test_its_own_folder_answers_and_no_other(self):
        write(self.short, "PAY-12/specs/plan.md", "the plan of the reset link\n")
        write(self.short, "PAY-123/specs/plan.md", "another reset link\n")
        a = self.ask("find", {"issue": "PAY-12", "glob": "specs/*.md"})
        self.assertEqual([m["path"] for m in a["matches"]], ["PAY-12/specs/plan.md"])
        self.assertEqual(self.ask("read", {"issue": "PAY-12", "tier": "short-term", "path": "PAY-123/specs/plan.md"})["error"]["code"], "bad_request")

    def test_a_context_update_is_kept_and_found_with_the_issue(self):
        request = {"issue": "PAY-12", "missing": "How long a reset link lasts", "target_tier": "short-term", "target_path": "PAY-12/context/answers/reset.md",
                   "draft": "One hour.", "draft_source": "person", "sources": [], "requested_by": "Dana (fix-work)"}
        made = self.ask("propose", request)["update"]
        self.assertEqual(made["issue"], "PAY-12")
        decided = self.ask("decide", {"id": made["id"], "verdict": "approve", "by": "Dana", "reply": "yes", "decided_in": "session"})
        self.assertTrue(decided["ok"], decided)

    def test_what_is_no_issue_is_refused(self):
        for issue in ("pay-12", "PAY-12\n", "PAY", "PAY-0", "../PAY-12", "PAY-12/x", 0):
            self.assertEqual(self.ask("find", {"issue": issue, "glob": "*"})["error"]["code"], "bad_request", issue)

    def test_every_command_that_takes_an_issue_takes_a_key(self):
        for argv in (["find", "--glob", "x"], ["search", "--pattern", "x"], ["read", "--tier", "project", "--path", "x.md"], ["citations"],
                     ["have", "--role", "tech-lead"], ["used", "--role", "tech-lead", "--for-command", "x", "--id", "cPAY-12-0123456789ab"]):
            got = context.parse([argv[0], "--issue", "PAY-12", *argv[1:]])
            self.assertIn("PAY-12", repr(got), argv[0])

    def test_two_decisions_of_one_issue_have_names_of_their_own(self):
        text = self.ask("read", {"issue": "PAY-12", "tier": "phoenix", "path": "knowledge/domains/user-management.md", "start": 5, "end": 5})["text"]
        step = {"asked": "q", "found": "f", "source": {"tier": "phoenix", "path": "knowledge/domains/user-management.md", "start": 5, "end": 5,
                                                         "fingerprint": cc.fingerprint(text)}}
        ids = [self.ask("cite", {"issue": "PAY-12", "question": q, "answer": "a", "decided_by": "test agent", "trace": [step]})["citation_id"] for q in ("one", "two")]
        self.assertEqual(len(set(ids)), 2)
        self.assertEqual([r["citation_id"] for r in self.ask("citations", {"issue": "PAY-12"})["records"]], ids)

    def test_a_flag_takes_a_number_or_a_key(self):
        self.assertEqual([context.an_issue(t) for t in ("12", "PAY-12")], [12, "PAY-12"])
        with self.assertRaises(context.argparse.ArgumentTypeError):
            context.an_issue("the link")


class WithoutAnIssue(Tiers):
    """Version 2: work can look things up before its issue exists."""

    def test_the_lookup_starts_at_garura_context(self):
        write(self.short, "7/notes.md", "reset link: ask the person\n")
        a = self.ask("search", {"pattern": "reset link"})
        self.assertEqual((a["looked_in"], a["answered_by"]), (["project", "phoenix"], "phoenix"))

    def test_nothing_found_looks_in_garura_and_phoenix(self):
        a = self.ask("find", {"glob": "**/nothing.md"})
        self.assertEqual((a["looked_in"], a["answered_by"]), (["project", "phoenix"], None))

    def test_short_term_needs_an_issue(self):
        self.assertEqual(self.ask("search", {"pattern": "x", "tier": "short-term"})["error"]["code"], "bad_request")
        a = self.ask("read", {"tier": "short-term", "path": "7/notes.md"})
        self.assertEqual(a["error"]["code"], "bad_request")

    def test_a_phoenix_read_needs_no_issue(self):
        a = self.ask("read", {"tier": "phoenix", "path": "standards/rules/commits.md"})
        self.assertEqual(a["text"], "# Commits\nSubject under 72.")


class Read(Tiers):
    def test_exact_lines_and_fingerprint(self):
        a = self.ask("read", {"issue": 7, "tier": "phoenix", "path": "knowledge/domains/user-management.md",
                              "start": 2, "end": 3})
        self.assertEqual(a["text"], "## Sign-in\n- Lock the account after five failed sign-ins.")
        self.assertEqual(a["fingerprint"], cc.fingerprint(a["text"]))

    def test_whole_file_by_default(self):
        a = self.ask("read", {"issue": 7, "tier": "phoenix", "path": "standards/rules/commits.md"})
        self.assertEqual((a["start"], a["end"], a["text"]), (1, 2, "# Commits\nSubject under 72."))

    def test_refusals(self):
        path = "standards/rules/commits.md"
        for request, code in (({"start": 2, "end": 1}, "bad_request"), ({"start": 1, "end": 9}, "out_of_range"),
                              ({"path": "standards/missing.md"}, "not_found")):
            req = {"issue": 7, "tier": "phoenix", "path": path} | request
            self.assertEqual(self.ask("read", req)["error"]["code"], code, request)


def tree(root):
    """Every file under a folder, as paths relative to it."""
    return sorted(os.path.relpath(os.path.join(d, n), root) for d, _, names in os.walk(root) for n in names)


class NothingIsCopied(Tiers):
    """The tool reads Phoenix context and never copies a file from it (ADR 039)."""

    def test_a_phoenix_read_writes_nothing_into_garura_context(self):
        before = tree(self.garura)
        a = self.ask("read", {"issue": 7, "tier": "phoenix", "path": "knowledge/domains/user-management.md"})
        self.assertTrue(a["ok"])
        self.assertNotIn("saved_to", a)
        self.assertNotIn("not_saved", a)
        self.assertEqual(tree(self.garura), before)

    def test_the_next_lookup_still_answers_from_phoenix(self):
        self.ask("read", {"issue": 7, "tier": "phoenix", "path": "knowledge/domains/user-management.md"})
        self.assertEqual(self.ask("search", {"issue": 7, "pattern": "reset link"})["answered_by"], "phoenix")

    def test_there_is_no_pull_command(self):
        self.assertNotIn("pull", context.COMMANDS)
        self.assertNotIn("pulled", context.COMMANDS)


class Gather(Tiers):
    """gather copies the pages one run needs into its issue's folder, with where each came from."""

    PAGE = "standards/rules/commits.md"

    def gather(self, *pages, issue=12, fresh=None, work="build-work"):
        request = {"for_command": work, "pages": [
            p if isinstance(p, dict) else {"page": p, "for": ["commit-files"], "why": "a test", "must": True} for p in pages]}
        if issue is not None:
            request["issue"] = issue
        if fresh is not None:
            request["fresh"] = fresh
        return self.ask("gather", request)

    def copied(self, page, issue="12", work="build-work"):
        with open(os.path.join(self.short, issue, "context", work, "pages", page), encoding="utf-8") as fh:
            return fh.read()

    def listed(self, issue="12", work="build-work"):
        with open(os.path.join(self.short, issue, "context", work, "gather.json"), encoding="utf-8") as fh:
            return json.load(fh)

    def test_a_page_is_copied_whole_with_its_source(self):
        a = self.gather(self.PAGE)
        self.assertEqual((a["ok"], a["complete"], a["missing"]), (True, True, []))
        self.assertEqual(self.copied(self.PAGE), "# Commits\nSubject under 72.\n")
        entry = self.listed()["pages"][0]
        self.assertEqual((entry["tier"], entry["path"], entry["version"]), ("phoenix", self.PAGE, a["pages"][0]["version"]))
        self.assertTrue(entry["version"])
        self.assertEqual(entry["fingerprint"], context.fingerprint(self.copied(self.PAGE)))
        self.assertEqual((entry["for"], entry["why"], entry["must"]), (["commit-files"], "a test", True))

    def test_the_first_tier_that_holds_the_page_wins(self):
        self.gather(self.PAGE)
        write(self.garura, "core/context/" + self.PAGE, "the project's own\n")
        a = self.gather(self.PAGE)
        self.assertEqual((a["pages"][0]["tier"], self.copied(self.PAGE)), ("project", "the project's own\n"))
        write(self.short, "12/context/" + self.PAGE, "the issue's own\n")
        a = self.gather(self.PAGE)
        self.assertEqual((a["pages"][0]["tier"], self.copied(self.PAGE)), ("short-term", "the issue's own\n"))
        self.assertEqual(self.gather(self.PAGE, issue=13)["pages"][0]["tier"], "project")

    def test_a_page_no_tier_holds_is_named_and_the_others_are_copied(self):
        a = self.gather(self.PAGE, "standards/rules/gone.md")
        self.assertEqual((a["ok"], a["complete"]), (True, False))
        self.assertEqual([m["page"] for m in a["missing"]], ["standards/rules/gone.md"])
        self.assertEqual(self.listed()["missing"], a["missing"])
        self.copied(self.PAGE)
        may = {"page": "standards/rules/gone.md", "for": ["x"], "why": "only if it is there"}
        self.assertTrue(self.gather(may, issue=14)["complete"])
        write(self.garura, "core/context/standards/rules/gone.md", "back\n")
        self.assertTrue(self.gather("standards/rules/gone.md")["complete"])
        self.assertEqual(self.listed()["missing"], [])

    def test_an_unchanged_page_keeps_its_copy_and_a_changed_source_gives_a_fresh_one(self):
        self.gather(self.PAGE)
        path = os.path.join(self.short, "12/context/build-work/pages", self.PAGE)
        os.utime(path, (1000, 1000))
        self.gather(self.PAGE)
        self.assertEqual(os.path.getmtime(path), 1000)
        write(self.phoenix, self.PAGE, "# Commits\nSubject under 50.\n")
        self.commit("shorter")
        before = self.listed()["pages"][0]["fingerprint"]
        self.gather(self.PAGE)
        self.assertIn("under 50", self.copied(self.PAGE))
        self.assertNotEqual(self.listed()["pages"][0]["fingerprint"], before)
        write(os.path.dirname(path), os.path.basename(path), "changed by hand\n")
        self.gather(self.PAGE)
        self.assertIn("under 50", self.copied(self.PAGE))

    def test_a_second_call_adds_and_fresh_begins_again(self):
        self.gather(self.PAGE)
        more = {"page": self.PAGE, "for": ["author-lessons"], "why": "chosen"}
        self.gather(more, {"page": "standards/templates/adr.md", "for": ["author-decision"], "why": "chosen"})
        entries = {e["page"]: e for e in self.listed()["pages"]}
        self.assertEqual((entries[self.PAGE]["for"], entries[self.PAGE]["must"], entries[self.PAGE]["why"]),
                         (["commit-files", "author-lessons"], True, "a test"))
        self.gather(self.PAGE, fresh=True)
        self.assertEqual([e["page"] for e in self.listed()["pages"]], [self.PAGE])
        self.assertFalse(os.path.exists(os.path.join(self.short, "12/context/build-work/pages/standards/templates")))

    def test_a_run_with_no_issue_keeps_its_pages_under_unfiled(self):
        a = self.gather(self.PAGE, issue=None, work="specify-product")
        self.assertEqual(a["list"], "_unfiled/context/specify-product/gather.json")
        self.copied(self.PAGE, "_unfiled", "specify-product")

    def test_a_lookup_never_answers_from_a_copy(self):
        self.gather(self.PAGE)
        found = self.ask("find", {"issue": 12, "glob": "**/commits.md"})
        self.assertEqual(found["answered_by"], "phoenix")
        hits = self.ask("search", {"issue": 12, "pattern": "Subject under"})
        self.assertEqual(hits["answered_by"], "phoenix")
        read = self.ask("read", {"issue": 12, "tier": "short-term", "path": "12/context/build-work/pages/" + self.PAGE})
        self.assertEqual(read["error"]["code"], "not_found")

    def test_a_tier_out_of_reach_is_never_a_missing_page(self):
        env = dict(self.env, CONTEXT_PHOENIX_ROOT=os.path.join(self.project, "none"))
        request = {"issue": 12, "for_command": "build-work", "pages": [{"page": self.PAGE, "for": ["x"], "why": "y", "must": True}]}
        a = self.ask("gather", request, env)
        self.assertEqual(a["error"]["code"], "tier_missing")
        self.assertFalse(os.path.exists(os.path.join(self.short, "12")))

    def test_the_command_line_exits_1_when_a_must_page_is_missing(self):
        def run(*flags):
            with mock.patch.dict(os.environ, self.env), contextlib.redirect_stdout(io.StringIO()) as out:
                return context.main(["gather", "--issue", "12", "--for-command", "build-work", "--for", "x", "--why", "y", *flags]), out
        self.assertEqual(run("--page", self.PAGE, "--must")[0], 0)
        code, out = run("--page", self.PAGE, "--page", "knowledge/none.md", "--must")
        self.assertEqual(code, 1)
        self.assertEqual([m["page"] for m in json.loads(out.getvalue())["missing"]], ["knowledge/none.md"])
        self.assertEqual(run("--page", "knowledge/no-one.md")[0], 0)
        self.assertEqual(run("--page", "../outside.md")[0], 1)


class GaruraFolders(Tiers):
    """Project context is its folders, in order: core/context, then the product model (product) of the product the
    work is on (#1137). Nothing else in its root is project context."""

    def setUp(self):
        super().setUp()
        write(self.garura, "core/context/decisions/auth.md", "Reset link: 30 minutes, the project's rule.\n")
        write(self.garura, "product/product/shop/intents/reset.md", "Reset link: the intent says one hour.\n")
        write(self.garura, "user-provided/notes.md", "Reset link: what a person typed in as evidence.\n")
        write(self.garura, "defect-report/body.md", "Reset link: a defect report.\n")
        write(self.garura, "core/config.yaml", "reset link: a setting, not context\n")

    def test_core_context_answers_before_the_product_model(self):
        a = self.ask("search", {"issue": 7, "pattern": "reset link", "ignore_case": True, "tier": "project"})
        self.assertEqual([h["path"] for h in a["hits"]],
                         ["core/context/decisions/auth.md", "product/product/shop/intents/reset.md"])
        found = self.ask("find", {"glob": "**/*.md", "tier": "project"})["matches"]
        self.assertEqual([m["path"] for m in found],
                         ["core/context/decisions/auth.md", "product/product/shop/intents/reset.md"])

    def test_nothing_else_in_the_root_is_garura_context(self):
        a = self.ask("search", {"issue": 7, "pattern": "reset link", "ignore_case": True, "tier": "project"})
        self.assertFalse(any(h["path"].startswith(("user-provided/", "defect-report/", "core/config"))
                             for h in a["hits"]))
        for path in ("user-provided/notes.md", "defect-report/body.md", "core/config.yaml"):
            self.assertEqual(self.ask("read", {"tier": "project", "path": path})["error"]["code"], "not_found", path)
        self.assertEqual(self.ask("read", {"tier": "project", "path": "product/product/shop/intents/reset.md"})["text"],
                         "Reset link: the intent says one hour.")

    def test_with_several_products_the_model_read_is_the_one_the_work_is_on(self):
        write(self.garura, "product/product/clinic/intents/reset.md", "Reset link: the clinic's intent says a day.\n")

        def project_hits(request):
            a = self.ask("search", dict({"pattern": "reset link", "ignore_case": True, "tier": "project"}, **request))
            return [h["path"] for h in a["hits"]]
        # none named and none kept: no product model is read, never another product's
        self.assertEqual(project_hits({"issue": 7}), ["core/context/decisions/auth.md"])
        self.assertEqual(project_hits({"issue": 7, "product": "clinic"}),
                         ["core/context/decisions/auth.md", "product/product/clinic/intents/reset.md"])
        write(self.short, "7/checkpoint/product.json", '{"product": "shop"}')  # what the issue's run kept
        self.assertEqual(project_hits({"issue": 7}), ["core/context/decisions/auth.md", "product/product/shop/intents/reset.md"])
        self.assertEqual(self.ask("read", {"issue": 7, "tier": "project", "path": "product/product/clinic/intents/reset.md"})
                         ["error"]["code"], "not_found")
        self.assertEqual(self.ask("read", {"tier": "project", "path": "product/product/clinic/intents/reset.md", "product": "clinic"})
                         ["text"], "Reset link: the clinic's intent says a day.")
        self.assertEqual(self.ask("find", {"glob": "**/*.md", "tier": "project", "product": "Not A Name"})["error"]["code"],
                         "bad_request")

    def test_a_model_kept_directly_in_the_product_folder_is_read_where_it_is(self):
        os.rename(os.path.join(self.garura, "product", "product", "shop", "intents"), os.path.join(self.garura, "product", "product", "intents"))
        write(self.garura, "product/product/_index.yaml", "features: []\n")
        found = self.ask("find", {"glob": "**/*.md", "tier": "project"})["matches"]
        self.assertEqual([m["path"] for m in found], ["core/context/decisions/auth.md", "product/product/intents/reset.md"])

    def test_the_decision_records_are_the_products_too(self):
        settings = context.for_product(dict(context.load_settings(self.env), decisions="/g/product/arch/{product}/adr"), {"product": "shop"})
        self.assertEqual(settings["decisions"], "/g/product/arch/shop/adr")
        self.assertEqual(settings["project_folders"], ["core/context", "product/product/shop"])

    def test_the_folders_are_a_setting(self):
        env = dict(self.env, CONTEXT_PROJECT_FOLDERS="product, user-provided")
        a = self.ask("search", {"issue": 7, "pattern": "reset link", "ignore_case": True, "tier": "project"}, env)
        self.assertEqual([h["path"] for h in a["hits"]],
                         ["product/product/shop/intents/reset.md", "user-provided/notes.md"])

    def test_the_folders_in_a_settings_file(self):
        write(self.project, "context-settings.json",
              '{"short-term": "g/issues", "project": "g", "project_folders": ["product"], "phoenix": "%s", '
              '"phoenix_ref": "main"}' % self.phoenix)
        env = {"CONTEXT_SETTINGS": os.path.join(self.project, "context-settings.json")}
        a = self.ask("find", {"glob": "**/*.md", "tier": "project"}, env)
        self.assertEqual([m["path"] for m in a["matches"]], ["product/product/shop/intents/reset.md"])

    def test_a_folder_outside_the_root_is_refused(self):
        for folders in ("../elsewhere", "core/./context", "/abs"):
            env = dict(self.env, CONTEXT_PROJECT_FOLDERS=folders)
            self.assertEqual(self.ask("health", {}, env)["error"]["code"], "settings_missing", folders)

    def test_a_link_out_of_a_folder_reaches_nothing(self):
        os.symlink(os.path.join(self.garura, "user-provided"), os.path.join(self.garura, "product", "product", "shop", "evidence"))
        self.assertFalse(self.ask("read", {"tier": "project", "path": "product/product/shop/evidence/notes.md"}).get("ok"))


class ApprovedPhoenixOnly(Tiers):
    def test_an_unmerged_change_is_not_read(self):
        git(self.phoenix, "checkout", "-q", "-b", "promote-proposal")
        write(self.phoenix, "knowledge/domains/user-management.md", "- Reset links never expire.\n")
        self.commit("proposal, not approved")
        a = self.ask("search", {"issue": 7, "pattern": "never expire"})
        self.assertEqual(a["answered_by"], None)

    def test_a_working_tree_edit_is_not_read(self):
        write(self.phoenix, "knowledge/domains/new.md", "- Unapproved note.\n")
        self.assertEqual(self.ask("search", {"issue": 7, "pattern": "Unapproved"})["answered_by"], None)
        self.assertEqual(self.ask("find", {"issue": 7, "glob": "**/new.md"})["matches"], [])


class Settings(Tiers):
    def test_no_settings(self):
        self.assertEqual(self.ask("health", {}, env={})["error"]["code"], "settings_missing")

    def test_a_missing_tier_is_an_error_not_nothing(self):
        env = dict(self.env)
        del env["CONTEXT_PHOENIX_ROOT"]
        a = self.ask("search", {"issue": 7, "pattern": "nothing here"}, env)
        self.assertEqual((a["error"]["code"], a["error"]["tier"]), ("tier_missing", "phoenix"))

    def test_health_reports_an_unreachable_tier(self):
        env = dict(self.env, CONTEXT_PROJECT_ROOT=os.path.join(self.project, "missing"))
        tiers = {t["tier"]: t["reachable"] for t in self.ask("health", {}, env)["tiers"]}
        self.assertEqual(tiers, {"short-term": True, "project": False, "phoenix": True})

    def test_no_approved_version(self):
        env = dict(self.env, CONTEXT_PHOENIX_REF="origin/main")
        a = self.ask("search", {"issue": 7, "pattern": "reset link"}, env)
        self.assertEqual((a["error"]["code"], a["error"]["tier"]), ("tier_missing", "phoenix"))

    def test_a_settings_file(self):
        write(self.project, "context-settings.json",
              '{"short-term": "g/issues", "project": "g", "phoenix": "%s", "phoenix_ref": "main"}' % self.phoenix)
        env = {"CONTEXT_SETTINGS": os.path.join(self.project, "context-settings.json")}
        self.assertEqual(self.ask("search", {"issue": 7, "pattern": "reset link"}, env)["answered_by"], "phoenix")

    def test_another_engine_is_one_setting_away(self):
        env = dict(self.env, CONTEXT_ENGINE="server")
        self.assertEqual(self.ask("health", {}, env)["error"]["code"], "settings_missing")

    def test_a_request_the_contract_refuses(self):
        self.assertEqual(self.ask("search", {"issue": 7})["error"]["code"], "bad_request")
        self.assertEqual(context.run("find", {"issue": 7, "glob": "*", "extra": 1}, self.env)[0]["error"]["code"],
                         "bad_request")


class AfterAnInstall(Tiers):
    """An install writes the settings beside the tool and brings no context: Phoenix context is
    downloaded the first time a command needs it, and the tool's own folder is not context."""

    def beside(self, text):
        write(self.project, "tool/settings.json", text)
        path, old = os.path.join(self.project, "tool", "settings.json"), context.SETTINGS_BESIDE
        context.SETTINGS_BESIDE = path
        self.addCleanup(setattr, context, "SETTINGS_BESIDE", old)

    def first_use_env(self, source):
        self.place = os.path.join(scratch(self), "machine", "phoenix-context")
        return dict(self.env, CONTEXT_PHOENIX_ROOT=self.place, CONTEXT_PHOENIX_SOURCE=source,
                    CONTEXT_PHOENIX_REF="origin/main")

    def test_the_settings_file_beside_the_tool(self):
        self.beside('{"short-term": "../g/issues", "project": "../g", "phoenix": "%s", "phoenix_ref": "main"}'
                    % self.phoenix)
        self.assertEqual(self.ask("search", {"issue": 7, "pattern": "reset link"}, env={})["answered_by"], "phoenix")

    def test_the_environment_comes_before_the_file_beside_the_tool(self):
        self.beside('{"project": "nowhere"}')
        tiers = {t["tier"]: t["reachable"] for t in self.ask("health", {})["tiers"]}
        self.assertEqual(tiers, {"short-term": True, "project": True, "phoenix": True})

    def test_phoenix_context_is_downloaded_the_first_time_it_is_needed(self):
        env = self.first_use_env(self.phoenix)
        tiers = {t["tier"]: t["reachable"] for t in self.ask("health", {}, env)["tiers"]}
        self.assertEqual((tiers["phoenix"], os.path.exists(self.place)), (False, False))  # health only reports
        self.assertEqual(self.ask("search", {"issue": 7, "pattern": "reset link"}, env)["answered_by"], "phoenix")
        self.assertTrue(os.path.isdir(os.path.join(self.place, ".git")))
        self.assertTrue(self.ask("health", {}, env)["tiers"][2]["reachable"])

    def test_a_failed_download_names_phoenix_context_and_leaves_nothing(self):
        env = self.first_use_env(os.path.join(self.project, "no-such-repository"))
        a = self.ask("search", {"issue": 7, "pattern": "reset link"}, env)
        self.assertEqual((a["error"]["code"], a["error"]["tier"]), ("tier_missing", "phoenix"))
        self.assertIn("downloading it failed", a["error"]["message"])
        self.assertEqual(os.listdir(os.path.dirname(self.place)), [])

    def test_a_download_with_no_answer_stops_at_its_time_limit_with_its_helpers(self):
        env, bin_dir = self.first_use_env(self.phoenix), scratch(self)
        helper = os.path.join(bin_dir, "helper.pid")
        with open(os.path.join(bin_dir, "git"), "w") as fh:  # a clone that hangs, as a password helper does
            fh.write(f'#!/bin/sh\nif [ "$1" = clone ]; then sleep 60 & echo $! > {helper}; sleep 60; fi\n'
                     f'exec {shutil.which("git")} "$@"\n')
        os.chmod(os.path.join(bin_dir, "git"), 0o755)
        path = bin_dir + os.pathsep + os.environ["PATH"]
        with mock.patch.dict(os.environ, {"PATH": path}), mock.patch.object(context.phoenix_git, "DOWNLOAD_SECONDS", 1):
            a = self.ask("search", {"issue": 7, "pattern": "reset link"}, env)
        self.assertEqual((a["error"]["code"], a["error"]["tier"]), ("tier_missing", "phoenix"))
        self.assertIn("no answer from", a["error"]["message"])
        self.assertEqual(os.listdir(os.path.dirname(self.place)), [])
        with open(helper) as fh:
            pid = int(fh.read())
        with self.assertRaises(ProcessLookupError):  # the helper was stopped too
            os.kill(pid, 0)

    def test_a_source_that_looks_like_an_option_is_not_read_as_one(self):
        env, seen = self.first_use_env("--upload-pack=touch here"), []
        real = context.phoenix_git.subprocess.Popen

        def record(cmd, *a, **kw):
            seen.append(cmd)
            return real(cmd, *a, **kw)
        with mock.patch.object(context.phoenix_git.subprocess, "Popen", record):
            a = self.ask("search", {"issue": 7, "pattern": "reset link"}, env)
        self.assertEqual((a["error"]["code"], a["error"]["tier"]), ("tier_missing", "phoenix"))
        clone = next(c for c in seen if c[:2] == ["git", "clone"])
        self.assertEqual(clone[clone.index("--upload-pack=touch here") - 1], "--")
        self.assertFalse(os.path.exists(self.place))

    def test_a_download_that_cannot_be_put_in_its_place_says_why(self):
        env = self.first_use_env(self.phoenix)
        with mock.patch.object(context.phoenix_git.os, "rename", side_effect=PermissionError("not allowed")):
            a = self.ask("search", {"issue": 7, "pattern": "reset link"}, env)
        self.assertEqual(a["error"]["code"], "tier_missing")
        self.assertIn("could not be put in its place", a["error"]["message"])
        self.assertEqual(os.listdir(os.path.dirname(self.place)), [])

    def machine_with_the_old_folder(self):
        """A machine that downloaded Phoenix context before its folder was called context."""
        core = os.path.join(scratch(self), ".phoenix", "core")
        self.old, self.new = os.path.join(core, "memory"), os.path.join(core, "context")
        context.phoenix_git.download(self.phoenix, self.old)
        return dict(self.env, CONTEXT_PHOENIX_ROOT=self.new, CONTEXT_PHOENIX_REF="origin/main",
                    CONTEXT_PHOENIX_SOURCE=os.path.join(self.project, "never-asked"))

    def test_a_machine_with_the_old_folder_keeps_working_with_no_second_download(self):
        env = self.machine_with_the_old_folder()
        write(self.old, "standards/rules/commits.md", "an edit not committed\n")
        with mock.patch.object(context.phoenix_git, "download", side_effect=AssertionError("downloaded again")):
            self.assertTrue(self.ask("health", {}, env)["tiers"][2]["reachable"])
            self.assertEqual(self.ask("search", {"issue": 7, "pattern": "reset link"}, env)["answered_by"], "phoenix")
        self.assertFalse(os.path.lexists(self.new))
        with open(os.path.join(self.old, "standards/rules/commits.md")) as fh:
            self.assertEqual(fh.read(), "an edit not committed\n")

    def test_settings_that_name_the_old_folder_find_the_new_one(self):
        env = self.machine_with_the_old_folder()
        os.rename(self.old, self.new)  # a person renamed it
        write(self.project, "old.json", json.dumps({"short-term": self.short, "project": self.garura, "phoenix": self.old,
                                                    "phoenix_source": env["CONTEXT_PHOENIX_SOURCE"]}))
        for old_env in (dict(env, CONTEXT_PHOENIX_ROOT=self.old), {"CONTEXT_SETTINGS": os.path.join(self.project, "old.json")}):
            self.assertEqual(self.ask("search", {"issue": 7, "pattern": "reset link"}, old_env)["answered_by"], "phoenix")
        self.assertFalse(os.path.lexists(self.old))

    def test_two_first_runs_at_once_on_a_machine_with_the_old_folder_both_answer(self):
        env = dict({k: v for k, v in os.environ.items() if not k.startswith(("MEMORY_", "CONTEXT_"))},
                   **self.machine_with_the_old_folder())
        runs = [subprocess.Popen([sys.executable, os.path.join(HERE, "context.py"), "search", "--issue", "7", "--pattern", "reset link"],
                                 env=env, stdout=subprocess.PIPE, text=True) for _ in range(6)]
        for run in runs:
            self.assertEqual(json.loads(run.communicate()[0])["answered_by"], "phoenix")
        self.assertEqual(os.listdir(os.path.dirname(self.old)), ["memory"])

    def test_the_tools_own_folder_is_not_garura_context(self):
        tool = os.path.join(self.garura, "core", "tools", "context")
        write(tool, "README.md", "Reset link: the tool's own words, not context.\n")
        old = context.TOOL_FOLDER
        context.TOOL_FOLDER = tool
        self.addCleanup(setattr, context, "TOOL_FOLDER", old)
        for env in (self.env, dict(self.env, CONTEXT_PROJECT_FOLDERS="core")):  # even inside a folder setting
            a = self.ask("search", {"issue": 7, "pattern": "reset link", "ignore_case": True, "tier": "project"}, env)
            self.assertEqual(a["hits"], [])
            self.assertEqual(self.ask("find", {"glob": "**", "tier": "project"}, env)["matches"], [])
            self.assertEqual(self.ask("read", {"tier": "project", "path": "core/tools/context/README.md"}, env)
                             ["error"]["code"], "not_found")


class PhoenixOnly(Gather):
    """Phoenix context is the only home of practice pages: when it cannot be reached nothing stands in for it, and
    a page it lacks is named as missing. Pages an earlier install laid on the machine are never read."""

    ONLY = "knowledge/review/security.md"

    def setUp(self):
        super().setUp()
        self.old = scratch(self)  # what an earlier install laid on the machine, and its old setting
        write(self.old, self.PAGE, "# Commits, as an earlier install laid them\n")
        write(self.old, self.ONLY, "# Security\nAn old reset link rule.\n")
        write(self.old, ".garura-shipped.json", '{"version": "v4.0.0", "files": ["standards/rules/commits.md"]}')
        self.env["CONTEXT_SHIPPED_ROOT"] = self.old

    def out_of_reach(self):
        """A machine whose clone of Phoenix context is refused."""
        self.place = os.path.join(scratch(self), "machine", "phoenix")
        self.env.update(CONTEXT_PHOENIX_ROOT=self.place, CONTEXT_PHOENIX_SOURCE=os.path.join(self.project, "no-such-repository"),
                        CONTEXT_PHOENIX_REF="origin/main")

    def old_pages(self):
        found = {}
        for dirpath, _, names in os.walk(self.old):
            for name in names:
                with open(os.path.join(dirpath, name), encoding="utf-8") as fh:
                    found[os.path.relpath(os.path.join(dirpath, name), self.old)] = fh.read()
        return found

    def test_with_no_phoenix_context_every_lookup_says_the_tier_is_out_of_reach(self):
        self.out_of_reach()
        before = self.old_pages()
        a = self.gather(self.PAGE, self.ONLY)
        self.assertEqual((a["error"]["code"], "downloading it failed" in a["error"]["message"]), ("tier_missing", True))
        self.assertEqual(self.ask("find", {"issue": 12, "glob": "knowledge/**/*.md"})["error"]["code"], "tier_missing")
        self.assertEqual(self.ask("search", {"issue": 12, "pattern": "reset link"})["error"]["code"], "tier_missing")
        self.assertEqual(self.ask("read", {"issue": 12, "tier": "phoenix", "path": self.ONLY})["error"]["code"], "tier_missing")
        tier = self.ask("health", {})["tiers"][2]
        self.assertEqual((tier["reachable"], tier["version"], "note" in tier), (False, None, False))
        self.assertFalse(os.path.exists(self.place))
        self.assertFalse(os.path.exists(os.path.join(self.short, "12")))
        self.assertEqual(self.old_pages(), before)  # left as it was: never read, never written

    def test_a_copy_with_no_approved_version_is_out_of_reach_too(self):
        self.env["CONTEXT_PHOENIX_REF"] = "origin/nowhere"
        self.assertEqual(self.gather(self.PAGE)["error"]["code"], "tier_missing")

    def test_a_page_phoenix_lacks_is_missing_and_never_comes_from_an_old_install(self):
        here = context.phoenix_git.version(self.phoenix, "main")
        a = self.gather(self.PAGE, self.ONLY)
        self.assertEqual([(p["page"], p["version"]) for p in a["pages"]], [(self.PAGE, here)])
        self.assertEqual(([m["page"] for m in a["missing"]], a["complete"]), ([self.ONLY], False))
        self.assertEqual(self.copied(self.PAGE), "# Commits\nSubject under 72.\n")
        self.assertEqual(self.ask("find", {"issue": 12, "glob": "**/security.md"})["matches"], [])
        self.assertEqual(self.ask("search", {"issue": 12, "pattern": "old reset link"})["hits"], [])
        self.assertEqual(self.ask("read", {"issue": 12, "tier": "phoenix", "path": self.ONLY})["error"]["code"], "not_found")
        self.assertEqual(self.ask("find", {"issue": 12, "glob": "**/.garura-shipped.json"})["matches"], [])

    def test_phoenix_is_brought_up_to_date_before_a_page_is_named_missing(self):
        copy = os.path.join(scratch(self), "copy")
        context.phoenix_git.download(self.phoenix, copy)
        write(self.phoenix, self.ONLY, "# Security, newer\n")
        now = self.commit("a newer page")
        self.env.update(CONTEXT_PHOENIX_ROOT=copy, CONTEXT_PHOENIX_REF="origin/main")
        a = self.gather(self.ONLY, self.PAGE)
        self.assertEqual((a["complete"], {p["version"] for p in a["pages"]}), (True, {now}))
        self.assertEqual(self.copied(self.ONLY), "# Security, newer\n")

    def test_the_project_still_answers_first_while_phoenix_is_out_of_reach(self):
        self.out_of_reach()
        write(self.garura, "core/context/" + self.ONLY, "the project's own\n")
        self.assertEqual(self.gather(self.ONLY)["pages"][0]["tier"], "project")

    def test_an_old_setting_for_the_pages_of_an_install_changes_nothing(self):
        self.out_of_reach()
        write(self.project, "settings.json", json.dumps({"short-term": self.short, "project": self.garura, "phoenix": self.place,
                                                         "phoenix_source": "no-such", "shipped": self.old}))
        env = {"CONTEXT_SETTINGS": os.path.join(self.project, "settings.json")}
        self.assertEqual(self.ask("find", {"issue": 12, "glob": "**/security.md"}, env)["error"]["code"], "tier_missing")


class Updates(Tiers):
    """A gap, a context update, a person's word, the write — all in the issue's short-term context."""

    def raise_update(self, **extra):
        request = {"issue": 7, "missing": "How long a reset link lasts in this product.",
                   "target_tier": "short-term", "target_path": "7/context/answers/reset-link.md",
                   "draft": "A reset link lasts 30 minutes in this product.", "draft_source": "web",
                   "sources": [], "requested_by": "test agent"} | extra
        return self.ask("propose", request)["update"]

    def decide(self, uid, verdict="approve"):
        return self.ask("decide", {"id": uid, "verdict": verdict, "by": "a person", "reply": verdict,
                                   "decided_in": "review-tool"})

    def test_a_person_can_decide_in_a_session(self):
        # until the review tool is built, a person types the decision in a session (ADR 036)
        uid = self.raise_update()["id"]
        answer = self.ask("decide", {"id": uid, "verdict": "approve", "by": "a person", "reply": "approve",
                                     "decided_in": "session"})
        self.assertEqual((answer["update"]["status"], answer["update"]["decided_in"]), ("approved", "session"))
        refused = context.run("decide", {"id": uid, "verdict": "approve", "by": "a person", "reply": "approve",
                                        "decided_in": "chat"}, self.env)[0]
        self.assertEqual(refused["error"]["code"], "bad_request")

    def test_the_whole_way_in_one_issue(self):
        gap = self.ask("search", {"issue": 7, "pattern": "30 minutes"})
        self.assertEqual(gap["answered_by"], None)
        update = self.raise_update()
        self.assertEqual((update["status"], update["blocking"]), ("waiting", False))
        self.assertEqual(self.ask("search", {"issue": 7, "pattern": "30 minutes"})["answered_by"], None)
        self.assertEqual(self.decide(update["id"])["update"]["status"], "approved")
        applied = self.ask("apply", {"id": update["id"]})
        self.assertEqual(applied["written"]["path"], "7/context/answers/reset-link.md")
        found = self.ask("search", {"issue": 7, "pattern": "30 minutes"})
        self.assertEqual((found["answered_by"], found["hits"][0]["path"]),
                         ("short-term", "7/context/answers/reset-link.md"))
        self.assertEqual(self.ask("search", {"issue": 8, "pattern": "30 minutes"})["answered_by"], None)

    def test_a_waiting_draft_is_never_found_or_read(self):
        update = self.raise_update()
        self.assertEqual(self.ask("search", {"issue": 7, "pattern": "30 minutes"})["answered_by"], None)
        self.assertEqual(self.ask("find", {"issue": 7, "glob": "**/mu-*.json"})["matches"], [])
        stored = f"7/review/context-updates/{update['id']}.json"
        self.assertEqual(self.ask("read", {"issue": 7, "tier": "short-term", "path": stored})["error"]["code"],
                         "not_found")

    def test_a_rejected_update_writes_nothing(self):
        update = self.raise_update()
        self.decide(update["id"], "reject")
        self.assertEqual(self.ask("apply", {"id": update["id"]})["error"]["code"], "not_approved")
        self.assertFalse(os.path.exists(os.path.join(self.short, "7/context/answers/reset-link.md")))

    def test_nothing_is_written_before_a_person_decides(self):
        update = self.raise_update()
        self.assertEqual(self.ask("apply", {"id": update["id"]})["error"]["code"], "not_approved")

    def test_a_person_decides_once_and_it_is_applied_once(self):
        update = self.raise_update()
        self.decide(update["id"])
        self.assertEqual(self.decide(update["id"])["error"]["code"], "wrong_state")
        self.ask("apply", {"id": update["id"]})
        self.assertEqual(self.ask("apply", {"id": update["id"]})["error"]["code"], "wrong_state")

    def test_a_target_that_changed_is_not_written_over(self):
        update = self.raise_update()
        self.decide(update["id"])
        write(self.short, "7/context/answers/reset-link.md", "someone wrote here first\n")
        self.assertEqual(self.ask("apply", {"id": update["id"]})["error"]["code"], "changed")

    def test_an_update_stays_in_its_issue(self):
        a = self.ask("propose", {"issue": 7, "missing": "x", "target_tier": "short-term",
                                 "target_path": "8/context/x.md", "draft": "x", "draft_source": "person",
                                 "sources": [], "requested_by": "test agent"})
        self.assertEqual(a["error"]["code"], "bad_request")

    def test_an_update_never_writes_into_the_updates_folder(self):
        a = self.ask("propose", {"issue": 7, "missing": "x", "target_tier": "short-term",
                                 "target_path": "7/review/context-updates/mu-20261018-001.json", "draft": "x",
                                 "draft_source": "person", "sources": [], "requested_by": "test agent"})
        self.assertEqual(a["error"]["code"], "bad_request")

    def test_an_update_never_targets_phoenix_or_a_place_outside_project_context(self):
        for tier, path in (("phoenix", "knowledge/x.md"), ("project", "7/x.md"), ("project", "product/product/x.md"),
                           ("project", "core/context/learning/rules/x.md"), ("project", "core/context/../x.md"),
                           ("project", "core/context/knowledge/x.json")):
            a = self.ask("propose", {"issue": 7, "missing": "x", "target_tier": tier, "target_path": path,
                                     "draft": "x", "draft_source": "person", "sources": [],
                                     "requested_by": "test agent"})
            self.assertEqual(a["error"]["code"], "bad_request", (tier, path))


    def test_listing_and_blocking(self):
        first = self.raise_update(blocking=True)
        second = self.raise_update(target_path="7/context/answers/other.md")
        self.decide(second["id"])
        waiting = self.ask("updates", {"status": "waiting"})["updates"]
        self.assertEqual([(u["id"], u["blocking"]) for u in waiting], [(first["id"], True)])
        self.assertEqual(len(self.ask("updates", {})["updates"]), 2)
        self.assertNotEqual(first["id"], second["id"])

    def test_an_unknown_update(self):
        self.assertEqual(self.ask("apply", {"id": "mu-20000101-001"})["error"]["code"], "not_found")


class ProjectUpdates(Tiers):
    """A lesson a person approved is written to project context, where a later issue's lookup finds it; nothing else is."""

    PAGE = "core/context/knowledge/technology/compare-dates.md"

    def raise_update(self, **extra):
        request = {"issue": 7, "missing": "A lesson of merged work: compare dates as dates.", "target_tier": "project",
                   "target_path": self.PAGE, "draft": "# Compare dates as dates\nParse a date before comparing it.\n",
                   "draft_source": "context", "sources": [], "requested_by": "learn-work"} | extra
        return self.ask("propose", request)

    def decide(self, uid, verdict="approve"):
        return self.ask("decide", {"id": uid, "verdict": verdict, "by": "the tech lead", "reply": "yes", "decided_in": "session"})

    def test_an_approved_lesson_lands_in_project_context_and_a_later_issue_finds_it(self):
        update = self.raise_update()["update"]
        self.assertEqual((update["status"], update["target_tier"]), ("waiting", "project"))
        self.assertEqual(self.ask("search", {"issue": 8, "pattern": "Parse a date"})["answered_by"], None)
        self.decide(update["id"])
        applied = self.ask("apply", {"id": update["id"]})
        self.assertEqual((applied["written"]["tier"], applied["written"]["path"]), ("project", self.PAGE))
        self.assertTrue(os.path.isfile(os.path.join(self.garura, self.PAGE)))
        found = self.ask("search", {"issue": 8, "pattern": "Parse a date"})
        self.assertEqual((found["answered_by"], found["hits"][0]["path"]), ("project", self.PAGE))
        self.assertEqual(self.ask("find", {"glob": "core/context/knowledge/**", "tier": "project"})["matches"][0]["path"], self.PAGE)
        # the update itself is kept in the issue's short-term context, never in project context
        self.assertTrue(os.listdir(os.path.join(self.short, "7", "review", "context-updates")))

    def test_nothing_reaches_project_context_without_a_persons_yes(self):
        update = self.raise_update()["update"]
        self.assertEqual(self.ask("apply", {"id": update["id"]})["error"]["code"], "not_approved")
        self.decide(update["id"], "reject")
        self.assertEqual(self.ask("apply", {"id": update["id"]})["error"]["code"], "not_approved")
        self.assertFalse(os.path.exists(os.path.join(self.garura, "core")))

    def test_research_a_person_has_not_seen_never_goes_to_project_context(self):
        for source in ("web", "model"):
            self.assertEqual(self.raise_update(draft_source=source)["error"]["code"], "bad_request", source)

    def test_a_page_that_changed_since_the_lesson_was_proposed_is_not_written_over(self):
        write(self.garura, self.PAGE, "# Compare dates\nThe old advice.\n")
        update = self.raise_update()["update"]
        self.decide(update["id"])
        write(self.garura, self.PAGE, "# Compare dates\nSomeone changed it.\n")
        self.assertEqual(self.ask("apply", {"id": update["id"]})["error"]["code"], "changed")


class Citations(Tiers):
    """Every decision names the context it came from, as a trace of steps, and a check reads each
    step's source again."""

    def step(self, tier, path, start, end, asked="What does context say?", found="It says so."):
        text = self.ask("read", {"issue": 7, "tier": tier, "path": path, "start": start, "end": end})["text"]
        return {"asked": asked, "found": found,
                "source": {"tier": tier, "path": path, "start": start, "end": end, "fingerprint": cc.fingerprint(text)}}

    def cite(self, trace, **extra):
        return self.ask("cite", {"issue": 7, "question": "How long does a reset link last?",
                                 "answer": "One hour.", "decided_by": "test agent", "play": "/specify-domains",
                                 "trace": trace} | extra)

    def test_a_decision_is_recorded_and_checked(self):
        a = self.cite([self.step("phoenix", "knowledge/domains/user-management.md", 5, 5)])
        self.assertEqual(a["stored"], {"tier": "short-term", "path": "7/context/citations.jsonl"})
        listed = self.ask("citations", {"issue": 7, "check": True})
        self.assertEqual(([r["citation_id"] for r in listed["records"]], listed["problems"]), ([a["citation_id"]], []))

    def test_nothing_is_recorded_from_a_wrong_or_missing_source(self):
        bad = self.step("phoenix", "knowledge/domains/user-management.md", 5, 5)
        bad["source"]["fingerprint"] = cc.fingerprint("x")
        self.assertEqual(self.cite([bad])["error"]["code"], "changed")
        gone = {"asked": "q", "found": "f", "source": {"tier": "phoenix", "path": "knowledge/none.md", "start": 1,
                                                       "end": 1, "fingerprint": cc.fingerprint("x")}}
        self.assertEqual(self.cite([self.step("phoenix", "standards/rules/commits.md", 1, 1), gone])["error"]["code"],
                         "not_found")
        self.assertEqual(self.ask("citations", {"issue": 7})["records"], [])

    def test_the_check_names_the_step_whose_source_changed_or_went(self):
        self.cite([self.step("phoenix", "standards/rules/commits.md", 1, 1),
                   self.step("phoenix", "knowledge/domains/user-management.md", 5, 5)])
        self.cite([self.step("phoenix", "standards/rules/commits.md", 2, 2)])
        write(self.phoenix, "knowledge/domains/user-management.md", "# User management\n\n\n\n- Links last 30 minutes.\n")
        git(self.phoenix, "rm", "-q", "standards/rules/commits.md")
        self.commit("context moved on")
        problems = self.ask("citations", {"issue": 7, "check": True})["problems"]
        self.assertEqual(sorted((p["problem"], p["step"]) for p in problems),
                         [("source_changed", 2), ("source_missing", 1), ("source_missing", 1)])
        changed = next(p for p in problems if p["problem"] == "source_changed")
        self.assertEqual((changed["source"]["text"], changed["now"]),
                         ("- A reset link expires after one hour.", "- Links last 30 minutes."))
        self.assertEqual(changed["now_around"], {"start": 2, "end": 5, "text": "\n\n\n- Links last 30 minutes."})
        missing = next(p for p in problems if p["problem"] == "source_missing")
        self.assertEqual((missing["now"], missing["now_around"]), (None, None))

    def test_the_record_keeps_each_step_with_what_the_agent_read_in_its_place(self):
        self.cite([self.step("phoenix", "standards/rules/commits.md", 2, 2, asked="What is the subject limit?",
                             found="72 characters."),
                   self.step("phoenix", "knowledge/domains/user-management.md", 5, 5)])
        trace = self.ask("citations", {"issue": 7})["records"][0]["trace"]
        self.assertEqual([(st["asked"], st["found"]) for st in trace],
                         [("What is the subject limit?", "72 characters."), ("What does context say?", "It says so.")])
        src = trace[1]["source"]
        self.assertEqual(src["text"], "- A reset link expires after one hour.")
        self.assertEqual(src["around"], {"start": 2, "end": 5, "text": "## Sign-in\n- Lock the account after five "
                                         "failed sign-ins.\n## Passwords\n- A reset link expires after one hour."})
        self.assertEqual(trace[0]["source"]["around"], {"start": 1, "end": 2, "text": "# Commits\nSubject under 72."})
        self.assertEqual(src["version"], self.ask("health", {})["tiers"][2]["version"])

    def test_a_decision_with_no_trace_is_a_problem(self):
        os.makedirs(os.path.join(self.short, "7", "context"))
        with open(os.path.join(self.short, "7", "context", "citations.jsonl"), "w") as fh:
            fh.write(json.dumps({"citation_id": "cite-20261018-001", "issue": 7, "play": None, "question": "q",
                                 "answer": "a", "decided_by": "someone", "decided_at": "2026-10-18T00:00:00Z",
                                 "trace": [], "from_update": None}) + "\n")
        problems = self.ask("citations", {"issue": 7, "check": True})["problems"]
        self.assertEqual([(p["problem"], p["step"], p["source"]) for p in problems], [("no_source", None, None)])

    def test_a_decision_from_an_approved_update(self):
        u = self.ask("propose", {"issue": 7, "missing": "Reset link length here.", "target_tier": "short-term",
                                 "target_path": "7/context/answers/reset.md", "draft": "Thirty minutes here.",
                                 "draft_source": "person", "sources": [], "requested_by": "test agent"})["update"]
        self.assertEqual(self.cite([self.step("phoenix", "standards/rules/commits.md", 1, 1)],
                                   from_update=u["id"])["error"]["code"], "not_approved")
        self.ask("decide", {"id": u["id"], "verdict": "approve", "by": "a person", "reply": "yes",
                            "decided_in": "review-tool"})
        self.ask("apply", {"id": u["id"]})
        self.assertEqual(self.cite([self.step("phoenix", "standards/rules/commits.md", 1, 1)],
                                   from_update=u["id"])["error"]["code"], "bad_request")
        ok = self.cite([self.step("phoenix", "standards/rules/commits.md", 1, 1),
                        self.step("short-term", "7/context/answers/reset.md", 1, 1)], from_update=u["id"])
        self.assertTrue(ok["ok"])
        # the agent did not name the update, but a step rests on its written file: the record names it
        self.assertTrue(self.cite([self.step("short-term", "7/context/answers/reset.md", 1, 1)])["ok"])
        records = self.ask("citations", {"issue": 7})["records"]
        self.assertEqual(records[-1]["from_update"], u["id"])
        # it reads only this issue's updates, and an unreadable update file never stops a cite
        folder = os.path.join(self.short, "7", "review", "context-updates")
        for name, text in (("mu-20260101-901.json", '{"update": "not an object"}'), ("mu-20260101-902.json", "{cut")):
            with open(os.path.join(folder, name), "w") as fh:
                fh.write(text)
        self.assertTrue(self.cite([self.step("short-term", "7/context/answers/reset.md", 1, 1)])["ok"])
        other = self.cite([self.step("phoenix", "standards/rules/commits.md", 1, 1)], issue=8)
        self.assertTrue(other["ok"])
        self.assertIsNone(self.ask("citations", {"issue": 8})["records"][-1]["from_update"])

    def test_an_unreadable_line_stops_only_its_own_issue(self):
        os.makedirs(os.path.join(self.short, "8", "context"))
        with open(os.path.join(self.short, "8", "context", "citations.jsonl"), "w") as fh:
            fh.write('{"citation_id": "cite-2026')
        self.assertTrue(self.cite([self.step("phoenix", "standards/rules/commits.md", 1, 1)])["ok"])
        broken = self.ask("citations", {"issue": 8, "check": True})["error"]
        self.assertEqual((broken["code"], broken["tier"]), ("unreadable", "short-term"))
        self.assertIn("8/context/citations.jsonl line 1", broken["message"])
        again = self.ask("cite", {"issue": 8, "question": "q", "answer": "a", "decided_by": "test agent",
                                  "trace": [self.step("phoenix", "standards/rules/commits.md", 1, 1)]})
        self.assertEqual(again["error"]["code"], "unreadable")

    def test_a_line_that_is_json_but_not_a_record_is_unreadable(self):
        folder = os.path.join(self.short, "8", "context")
        os.makedirs(folder)
        step_without_source = {"citation_id": "cite-20261019-001", "trace": [{"asked": "q", "found": "f"}]}
        line_as_text = {"citation_id": "cite-20261019-002", "trace": [{"asked": "q", "found": "f", "source": {
            "tier": "phoenix", "path": "a.md", "start": "1", "end": 1, "fingerprint": cc.fingerprint("x")}}]}
        for line in ("null", "[1]", '{"play": "/x"}', json.dumps(step_without_source), json.dumps(line_as_text)):
            with open(os.path.join(folder, "citations.jsonl"), "w") as fh:
                fh.write(line + "\n")
            self.assertEqual(self.ask("citations", {"issue": 8, "check": True})["error"]["code"], "unreadable", line)

    def test_a_failed_write_names_short_term_context(self):
        folder = os.path.join(self.short, "7")
        os.makedirs(folder)
        os.chmod(folder, 0o500)
        self.addCleanup(os.chmod, folder, 0o700)
        a = self.cite([self.step("phoenix", "standards/rules/commits.md", 1, 1)])
        self.assertEqual((a["error"]["code"], a["error"]["tier"]), ("tier_missing", "short-term"))
        self.assertTrue(a["error"]["message"].startswith("Short-term context cannot be written"))

    def test_a_decision_is_not_context(self):
        self.cite([self.step("phoenix", "knowledge/domains/user-management.md", 5, 5)],
                  answer="A remembered answer, only in the decision record.")
        self.assertEqual(self.ask("search", {"issue": 7, "pattern": "remembered answer"})["answered_by"], None)

    def test_listing_one_play(self):
        self.cite([self.step("phoenix", "standards/rules/commits.md", 1, 1)], play="/specify-domains")
        self.cite([self.step("phoenix", "standards/rules/commits.md", 1, 1)], play="/specify-capabilities")
        self.assertEqual([r["play"] for r in self.ask("citations", {"issue": 7, "play": "/specify-capabilities"})["records"]],
                         ["/specify-capabilities"])


class HiddenWhateverTheSpelling(Tiers):
    """A waiting draft and a decision record are never read, and an issue's short-term context is
    never read through project context, however the path is spelled (the #676 review)."""

    def setUp(self):
        super().setUp()
        self.draft = self.ask("propose", {"issue": 7, "missing": "Reset link length.", "target_tier": "short-term",
                                          "target_path": "7/context/answers/reset.md", "draft": "Thirty minutes.",
                                          "draft_source": "model", "sources": [],
                                          "requested_by": "test agent"})["update"]
        write(self.short, "7/notes.md", "a short-term note\n")
        step = {"asked": "q", "found": "f", "source": {"tier": "phoenix", "path": "standards/rules/commits.md",
                                                     "start": 1, "end": 1, "fingerprint": cc.fingerprint("# Commits")}}
        self.ask("cite", {"issue": 7, "question": "q", "answer": "a", "decided_by": "test agent", "trace": [step]})

    def read(self, tier, path, issue=7):
        return self.ask("read", {"issue": issue, "tier": tier, "path": path})

    def test_odd_spellings_are_refused(self):
        name = self.draft["id"] + ".json"
        for path in (f"7/review/./context-updates/{name}", f"7/review//context-updates/{name}",
                     "7/context/./citations.jsonl", "7/notes.md/"):
            self.assertEqual(self.read("short-term", path)["error"]["code"], "bad_request", path)
        self.assertEqual(self.read("project", "./issues/7/notes.md")["error"]["code"], "bad_request")

    def test_other_letter_case_and_links_reach_nothing_hidden(self):
        name = self.draft["id"] + ".json"
        for path in (f"7/Review/context-updates/{name}", f"7/review/Context-Updates/{name}", "7/Context/citations.jsonl"):
            self.assertFalse(self.read("short-term", path).get("ok"), path)
        os.symlink(os.path.join(self.short, "7", "review"), os.path.join(self.short, "7", "drafts"))
        self.assertFalse(self.read("short-term", f"7/drafts/context-updates/{name}").get("ok"))
        self.assertFalse(self.read("project", "issues/7/notes.md").get("ok"))
        self.assertFalse(self.read("project", "Issues/7/notes.md").get("ok"))
        self.assertEqual(self.read("short-term", "7/notes.md")["text"], "a short-term note")

    def test_a_path_with_a_control_character_is_refused(self):
        for path in ("7/notes\x00.md", "7/notes.md\n", "7/no\ntes.md"):
            self.assertEqual(self.read("short-term", path)["error"]["code"], "bad_request", repr(path))

    def test_find_and_search_never_list_a_draft_in_another_letter_case(self):
        os.makedirs(os.path.join(self.short, "9", "Review", "context-updates"))
        self.ask("propose", {"issue": 9, "missing": "Gift cards.", "target_tier": "short-term",
                             "target_path": "9/context/answers/gift.md", "draft": "A secret draft line.",
                             "draft_source": "model", "sources": [], "requested_by": "test agent"})
        hits = self.ask("search", {"issue": 9, "pattern": "secret draft", "tier": "short-term"})["hits"]
        files = self.ask("find", {"issue": 9, "glob": "**", "tier": "short-term"})["matches"]
        self.assertEqual(([h["path"] for h in hits], [m["path"] for m in files if "ontext-updates" in m["path"]]), ([], []))

    def test_short_term_context_given_through_a_link_is_still_not_garura_context(self):
        link = os.path.join(self.project, "short-term-link")
        os.symlink(self.short, link)
        env = dict(self.env, CONTEXT_SHORT_TERM_ROOT=link)
        self.assertFalse(self.ask("read", {"issue": 7, "tier": "project", "path": "issues/7/notes.md"}, env=env).get("ok"))
        self.assertEqual(self.ask("find", {"issue": 7, "glob": "issues/**", "tier": "project"}, env=env)["matches"], [])

    def test_a_decision_never_rests_on_a_draft_or_a_decision(self):
        for path in (f"7/review/context-updates/{self.draft['id']}.json", "7/context/citations.jsonl",
                     f"7/Review/context-updates/{self.draft['id']}.json"):
            step = {"asked": "q", "found": "f", "source": {"tier": "short-term", "path": path, "start": 1, "end": 1,
                                                         "fingerprint": cc.fingerprint("x")}}
            a = self.ask("cite", {"issue": 7, "question": "q", "answer": "a", "decided_by": "test agent", "trace": [step]})
            self.assertEqual(a["error"]["code"], "not_found", path)


class CommandLine(Tiers):
    """Every command line gets a JSON answer, even one the tool cannot read."""

    def main(self, argv):
        old = dict(os.environ)
        os.environ.update(self.env)
        try:
            with contextlib.redirect_stdout(io.StringIO()) as out:
                code = context.main(argv)
        finally:
            os.environ.clear()
            os.environ.update(old)
        return code, [json.loads(line) for line in out.getvalue().splitlines()]

    def test_pull_is_not_a_command(self):
        with contextlib.redirect_stderr(io.StringIO()) as err:
            code, answers = self.main(["pull", "standards/rules/commits.md"])
        self.assertEqual((code, answers), (2, []))
        self.assertIn("Commands:", err.getvalue())

    def test_flags_and_a_whole_request_give_the_same_answer(self):
        _, by_flags = self.main(["search", "--issue", "7", "--pattern", "reset link"])
        _, by_request = self.main(["search", "--request", '{"issue": 7, "pattern": "reset link"}'])
        self.assertEqual(by_flags, by_request)
        self.assertEqual(by_flags[0]["answered_by"], "phoenix")

    def test_what_the_tool_cannot_read_is_bad_request(self):
        for argv in (["search", "--issue", "7", "--max", "many"], ["search", "--issue", "7", "--pattern", "x", "--tier", "nowhere"],
                     ["find", "--request", "{bad"], ["find", "--request", "[1]"], ["read", "--issue", "abc"]):
            code, answers = self.main(argv)
            self.assertEqual((code, answers[0]["error"]["code"]), (1, "bad_request"), argv)


class OldNames(unittest.TestCase):
    """The names an earlier install used still work."""

    def test_the_old_tier_name_is_an_alias_for_project(self):
        request = {"issue": 7, "pattern": "x", "tier": "garura"}
        context.check_request("search", request)
        self.assertEqual(request["tier"], "project")

    def test_the_old_environment_names_are_read_when_the_new_ones_are_not_set(self):
        env = {"MEMORY_GARURA_ROOT": "/tmp/p", "MEMORY_GARURA_FOLDERS": "core/context"}
        self.assertEqual(context.env_value(env, "CONTEXT_PROJECT_ROOT"), "/tmp/p")
        self.assertEqual(context.env_value(env, "CONTEXT_PROJECT_FOLDERS"), "core/context")
        self.assertEqual(context.env_value({**env, "CONTEXT_PROJECT_ROOT": "/new"}, "CONTEXT_PROJECT_ROOT"), "/new")


class Boundary(unittest.TestCase):
    def test_nothing_in_the_folder_names_a_project(self):
        self.assertEqual(cc.check_boundary(), [])


if __name__ == "__main__":
    unittest.main(verbosity=1)
