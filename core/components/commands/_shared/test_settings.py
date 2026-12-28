#!/usr/bin/env python3
"""The settings that decide how much work a run does: each value of each one, what auto gives at each
depth, a value the person set, a risky part at light, and what a run writes down at each value of
`evidence`.

    python3 test_settings.py
"""
import json
import os
import sys
import unittest
import unittest.mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import agent_brief  # noqa: E402
import approvals  # noqa: E402
import depth  # noqa: E402
import run_check  # noqa: E402
import settings  # noqa: E402
import test_depth  # noqa: E402
from test_manifest_support import PAGE, Project, call, write  # noqa: E402

AT = {  # the table the product owner approved: auto at light, standard, deep
    "evidence": ("off", "summary", "full"),
    "checks.fresh-review": ("off", "once", "twice"),
    "checks.reviewer-thinking": ("low", "medium", "high"),
    "checks.code-reviewers": ("1", "3", "4"),
    "checks.test-writer": ("same", "separate", "separate"),
    "checks.hidden-tests": ("off", "all", "all"),
    "checks.quality-bar": ("end", "checkpoint", "every-task"),
    "checks.quality-guard": ("on", "on", "on"),
    "checks.doubt-check": ("off", "once", "twice"),
    "checks.test-scope": ("checkpoint", "checkpoint", "branch"),
    "checks.test-level": ("unit", "unit", "interface"),
    "screen-flows": ("wires", "wireframes", "designed"),
}
USED_BY = {"evidence": "learn-work", "checks.fresh-review": "design-tech", "checks.reviewer-thinking": "review-work",
           "checks.code-reviewers": "review-work", "checks.test-writer": "build-work", "checks.hidden-tests": "shape-work",
           "checks.quality-bar": "build-work", "checks.quality-guard": "review-work", "checks.doubt-check": "build-work", "checks.test-scope": "fix-work", "checks.test-level": "build-work", "screen-flows": "design-ux"}


def line(name, value):
    """A setting as a person writes it in the config."""
    return "checks:\n  %s: %s\n" % (name.split(".")[1], value) if name.startswith("checks.") else "%s: %s\n" % (name, value)


class Values(test_depth.Base):
    def decide(self, command, config, *more):
        self.config(config)
        code, out = self.ask(command, *more)
        self.assertEqual(code, 0, out)
        return out

    def test_auto_gives_the_approved_value_at_each_depth_for_every_setting(self):
        self.assertEqual(set(AT), set(settings.AUTO))
        for i, level in enumerate(settings.LEVELS):
            for name, wanted in AT.items():
                for config in ("depth: %s\n" % level, "depth: %s\n%s" % (level, line(name, "auto" if name not in settings.NO_AUTO else AT[name][1]))):
                    found = self.decide(USED_BY[name], config)["settings"][name]
                    self.assertEqual(found["value"], wanted[i], (name, level))

    def test_every_value_a_person_sets_wins_over_every_depth_also_for_risky_parts_and_the_run_says_so(self):
        for name, (values, _) in settings.AUTO.items():
            for value in values:
                if name in settings.NO_AUTO and value == AT[name][1]:
                    continue  # its default: the config says it, and no one chose it
                for level in settings.LEVELS:
                    with self.subTest(name=name, value=value, level=level):
                        out = self.decide(USED_BY[name], "depth: %s\n%s" % (level, line(name, value)))
                        s = out["settings"][name]
                        self.assertEqual((s["value"], s["from"], set(s["parts"].values()) - {value}), (value, "you set it", set()))
                        self.assertIn("You set %s: %s" % (name, value), out["plain"])
                        self.assertEqual(out["does"][name], depth.in_effect(out, name))
                        self.assertTrue(out["does"][name])
                        if out["risky"]:
                            self.assertIn("applies to what is risky too", out["plain"])

    def test_the_depth_a_person_types_is_a_preset_and_what_they_set_still_wins(self):
        out = self.decide("review-work", "depth: deep\nchecks:\n  code-reviewers: 1\n", "--depth", "standard")
        self.assertEqual((out["depth"], out["settings"]["checks.code-reviewers"]["now"], out["settings"]["evidence"]["now"]),
                         ("standard", "1", "summary"))

    def test_at_light_a_risky_part_gets_the_standard_values_and_the_rest_stays_light(self):
        for command, name, ordinary, risky, light_value, raised in (
                ("build-work", "checks.test-writer", "2", "4", "same", "separate"),
                ("build-work", "checks.quality-bar", "2", "4", "end", "checkpoint"),
                ("review-work", "checks.code-reviewers", "2", "4", "1", "3"),
                ("design-ux", "screen-flows", "fn-days", "fn-number", "wires", "wireframes"),
                ("design-ux", "checks.reviewer-thinking", "fn-days", "fn-number", "low", "medium")):
            out = self.decide(command, "depth: light\n")
            self.assertEqual((depth.value(out, name, ordinary), depth.value(out, name, risky), depth.now(out, name)),
                             (light_value, raised, raised), name)
            self.assertIn("Raised to standard", out["plain"])
        # what is about the whole run is never raised by one part
        self.assertEqual([out["settings"][n]["now"] for n in ("evidence", "checks.quality-guard")], ["off", "on"])

    def test_the_hidden_tests_and_the_doubt_check_are_off_at_light_also_for_what_is_risky(self):
        for command, name, parts in (("shape-work", "checks.hidden-tests", ("fn-days", "fn-number")),
                                     ("validate-work", "checks.hidden-tests", ("fn-days", "fn-number")),
                                     ("build-work", "checks.doubt-check", ("2", "4"))):
            for level, wanted in (("light", "off"), ("standard", AT[name][1]), ("deep", AT[name][2])):
                out = self.decide(command, "depth: %s\n" % level)
                self.assertTrue(out["risky"])
                self.assertEqual([depth.value(out, name, p) for p in parts] + [depth.now(out, name), depth.value(out, name, "new")], [wanted] * 4)
            for value in settings.AUTO[name][0]:  # a person can still turn each one up at light
                self.assertEqual(depth.now(self.decide(command, "depth: light\n" + line(name, value)), name), value)

    def test_fresh_eyes_on_risky_read_only_what_is_risky_at_any_depth_and_nothing_when_nothing_is(self):
        for level in settings.LEVELS:
            out = self.decide("shape-work", "depth: %s\nchecks:\n  fresh-review: risky\n" % level)
            self.assertEqual((depth.reads_only_risky(out), out["does"]["rounds"], list(out["risky"])), (True, 1, ["fn-number"]))
        self.put(".garura/product/product/number.md", test_depth.PAGE % ("Leave a wish", "A person leaves a wish.", "the wish"))
        out = self.decide("shape-work", "depth: light\nchecks:\n  fresh-review: risky\n")
        self.assertEqual((depth.now(out, "checks.fresh-review"), out["does"]["rounds"]), ("off", 0))
        self.assertIn("because nothing here is risky", out["plain"])
        os.remove(".garura/product/product/_index.yaml")  # a new product: nobody knows yet what is risky in it
        self.assertIn("once the features are written", self.decide("specify-product", "depth: light\nchecks:\n  fresh-review: risky\n")["plain"])

    def test_an_agent_reads_the_documents_once_at_standard_twice_at_deep_and_at_light_the_run_says_who_checks_them(self):
        for command in ("specify-product", "design-ux", "design-tech", "shape-work"):
            for level, rounds in (("light", 0), ("standard", 1), ("deep", 2)):
                out = self.decide(command, "depth: %s\n" % level)
                self.assertEqual(out["does"]["rounds"], rounds, (command, level))
                if not rounds:
                    self.assertIn("the person is the only one who checks it", out["does"]["checks.fresh-review"])

    def test_a_config_that_says_on_as_before_the_three_values_reads_as_the_standard_one(self):
        for name, wanted in (("checks.doubt-check", "once"), ("screen-flows", "wireframes")):
            for written in ("on", "true", "On"):
                for level in settings.LEVELS:
                    found = self.decide(USED_BY[name], "depth: %s\n%s" % (level, line(name, written)))["settings"][name]
                    self.assertEqual((found["value"], found["from"]), (wanted, "you set it"), (name, written, level))
            off = self.decide(USED_BY[name], line(name, "off"))["settings"][name]
            self.assertEqual((off["value"], off["from"]), ("off", "you set it"))
            self.config(line(name, "maybe"))
            self.assertNotRegex(self.ask("build-work")[1]["cannot_run"].split("it can be")[1], r"\bon\b")  # an old word is read, and no longer offered

    def test_test_level_is_unit_unit_interface(self):
        """#1167, choice F: tests call the smallest piece of code at light and standard, the interface at deep."""
        for level, wanted in zip(settings.LEVELS, ("unit", "unit", "interface")):
            out = self.decide("build-work", "depth: %s\n" % level)
            self.assertEqual(out["settings"]["checks.test-level"]["value"], wanted, level)
        self.assertIn("tests call the smallest piece of code the design names", self.decide("build-work", "depth: standard\n")["plain"])

    def test_quality_bar_is_end_checkpoint_every_task(self):
        """#1167, choice G: the checks outside the tests once at the end at light, at each checkpoint at standard, after
        every task at deep."""
        for level, wanted in zip(settings.LEVELS, ("end", "checkpoint", "every-task")):
            self.assertEqual(self.decide("build-work", "depth: %s\n" % level)["settings"]["checks.quality-bar"]["value"], wanted)
        self.assertIn("the quality bar's checks once, before the run ends", depth.DO["checks.quality-bar"]["end"])
        self.assertEqual(self.decide("build-work", "depth: deep\nchecks:\n  quality-bar: basic\n")["settings"]["checks.quality-bar"]["value"], "basic")

    def test_an_older_changed_reads_as_auto(self):
        """An older config's checks.test-scope `changed` is nobody's choice, so it follows the depth."""
        for level, wanted in zip(settings.LEVELS, ("checkpoint", "checkpoint", "branch")):
            found = self.decide("fix-work", "depth: %s\nchecks:\n  test-scope: changed\n" % level)["settings"]["checks.test-scope"]
            self.assertEqual((found["value"], found["from"]), (wanted, "the depth"), level)

    def test_a_person_can_have_every_screen_designed_at_light_and_no_agent_is_added(self):
        out = self.decide("design-ux", "depth: light\nscreen-flows: designed\n")
        self.assertEqual((set(out["settings"]["screen-flows"]["parts"].values()), out["does"]["rounds"]), ({"designed"}, 0))

    def test_an_unknown_value_stops_and_names_what_is_allowed(self):
        for name in list(settings.AUTO) + ["depth"]:
            self.config("depth: lite\n" if name == "depth" else line(name, "maybe"))
            code, out = self.ask("build-work")
            self.assertEqual(code, 2, name)
            self.assertIn("it can be %s." % settings.allowed(name), out["cannot_run"])
        self.config("checks:\n  quality-guard: auto\n")
        self.assertIn("on", self.ask("build-work")[1]["cannot_run"])

    def test_an_unknown_setting_stops_and_names_the_ones_there_are(self):
        for config, near in (("checks:\n  fresh-reviews: once\n", "checks.fresh-review?"), ("evidense: off\n", "evidence?"),
                             ("fresh-review: off\n", "checks.fresh-review?"), ("checks: off\n", "")):
            self.config(config)
            code, out = self.ask("build-work")
            self.assertEqual(code, 2, config)
            self.assertIn(near, out["cannot_run"])
        self.config("claude:\n  skills: ./.claude/skills/\nproduct:\n  base-path: product/\nreview-pr:\n  bypass: true\n")
        self.assertEqual(self.ask("build-work")[0], 0)  # the keys of an older config are left alone

    def test_the_evidence_block_of_v3_stops_no_command_and_counts_as_auto(self):
        """v3.0.0 had an `evidence:` block of another shape, and an update keeps a project's own config."""
        for old in ("evidence:\n  record: false\n", "evidence:\n  record: true\n  plays:\n    loop-product-spec: true\n"):
            for command in ("build-work", "learn-work"):
                code, out = (self.config("depth: standard\n" + old), self.ask(command))[1]
                self.assertEqual(code, 0, out)
                self.assertEqual((out["settings"]["evidence"]["value"], out["settings"]["evidence"]["from"]), ("summary", "the depth"), out)
        self.config("evidence:\n  when: later\n")
        self.assertEqual(self.ask("build-work")[0], 2)  # a block that v3 never had is still a mistake

    def test_a_setting_can_be_written_with_its_whole_name_and_on_and_off_in_any_form(self):
        self.config("checks.code-reviewers: 1\nscreen-flows: false\nevidence: \"off\"   # none\n")
        out = self.ask("design-ux")[1]["settings"]
        self.assertEqual([out[n]["value"] for n in ("checks.code-reviewers", "screen-flows", "evidence")], ["1", "off", "off"])


class Thinking(test_depth.Base):
    def brief(self, agent, level, *more, config=""):
        self.config("depth: %s\n%s" % (level, config))
        work = self.issue + "/context/design-tech"
        depth.write("design-tech", self.issue)
        self.put("any.yaml", "command: design-tech\njobs: {any: [%s]}\nsteps: []\n" % agent)
        return call(agent_brief.main, ["--agent", agent, "--job", "any", "--manifest", "any.yaml", "--run", work] + list(more))[1]

    def text(self, path):
        with open(path, encoding="utf-8") as fh:
            return fh.read()

    def test_every_agent_gets_an_effort_the_reviewers_by_the_depth_and_the_rest_by_their_own_file(self):
        for agent in agent_brief.read_limits()["agents"]:
            out = self.brief(agent, "deep")
            own = agent_brief.own_effort(agent)
            self.assertTrue(own, "%s names no effort: in its file" % agent)
            self.assertEqual(out.get("effort"), "high" if agent in depth.REVIEWERS else own, agent)
        self.assertEqual(agent_brief.own_effort("tech-lead"), "medium")
        self.assertEqual(len(depth.REVIEWERS), 6)

    def test_the_effort_follows_the_depth_and_what_a_person_set(self):
        for level, wanted in (("light", "low"), ("standard", "medium"), ("deep", "high")):
            self.assertEqual(self.brief("code-reviewer", level)["effort"], wanted)
            for value in ("low", "medium", "high"):
                self.assertEqual(self.brief("code-reviewer", level, config="checks:\n  reviewer-thinking: %s\n" % value)["effort"], value)
        self.assertEqual(self.brief("fresh-eyes-reviewer", "light", config="checks:\n  fresh-review: risky\n")["effort"], "medium")  # it reads the risky features alone

    def test_the_brief_says_when_the_environment_decides_the_effort_instead(self):
        with unittest.mock.patch.dict(os.environ, {"CLAUDE_CODE_EFFORT_LEVEL": "max"}):
            self.assertIn("uses it instead of medium", self.brief("code-reviewer", "standard")["note"])

    def test_a_review_of_what_is_risky_gets_those_files_and_no_other(self):
        self.put(".garura/product/product/DATA.md", "# Data\n")
        self.put(".garura/product/product/capability.md", "# Capability\n")
        out = self.brief("fresh-eyes-reviewer", "light", "--input", "the contract=.garura/product/product", config="checks:\n  fresh-review: risky\n")
        with open(agent_brief.label_of(out["brief"]), encoding="utf-8") as fh:
            paths = [i["path"] for i in json.load(fh)["inputs"]]
        self.assertEqual(paths, [".garura/product/product/number.md", ".garura/product/product/capability.md", ".garura/product/product/DATA.md"])
        with open(out["brief"], encoding="utf-8") as fh:
            self.assertIn("leave the rest: fn-number", fh.read())
        self.assertIn("`.garura/product/product`", self.text(self.brief("fresh-eyes-reviewer", "standard", "--input", "the contract=.garura/product/product")["brief"]))

    def test_what_an_agent_may_not_see_is_the_same_at_every_value_of_evidence(self):
        self.put(self.issue + "/evidence/eval/fn-days.feature", "x\n")
        for value in ("off", "summary", "full"):
            out = self.brief("code-reviewer", "light", "--input", "it=" + self.issue + "/evidence/eval", config="evidence: %s\n" % value)
            self.assertIn("the hidden eval", out["refused"][0]["why"])
            with open(self.brief("code-reviewer", "light", config="evidence: %s\n" % value)["brief"], encoding="utf-8") as fh:
                self.assertIn("the author's run records", fh.read())


MANIFEST = """command: demo
context: {must: [], may: []}
jobs: {review: fresh-eyes-reviewer}
steps:
  - {id: read, says: the input is read, outputs: ["<W>/input.md"]}
  - {id: review, says: fresh eyes read it, agent: fresh-eyes-reviewer, job: review, when: {setting: checks.fresh-review, is: [risky, once, twice]}, outputs: ["<W>/review.md"]}
  - {id: extra, says: the sign-off, optional: the person gave none, outputs: ["<W>/extra.md"]}
  - {id: stop, says: the person agrees, stop: human.demo, page: "<W>/stop.md"}
  - {id: record, says: the record is written, outputs: ["<I>/evidence/demo-*.md"]}
"""


class Evidence(unittest.TestCase):
    """What a run writes down at off, summary and full, and what stays at each."""

    def project(self, config, setting="on"):
        self.enterContext(unittest.mock.patch.dict(depth.USES, {"demo": ("evidence", "checks.fresh-review")}))
        if "checks:" not in config:
            config += "checks:\n  fresh-review: once\n"  # so that there is a review to leave out
        p = Project("demo", {"demo": setting}, text="run.yaml", config=config)
        self.addCleanup(p.close)
        write("run.yaml", MANIFEST)
        p.run.manifest_file = os.path.abspath("run.yaml")
        self.said = p.start()
        return p

    def work(self, p, stop=True, review=True):
        p.put(p.work + "/input.md")
        if review:
            path, at = p.brief("fresh-eyes-reviewer", "review")
            p.agent("fresh-eyes-reviewer", "Read %s and do what it says." % path, (), at)
            p.put(p.work + "/review.md")
        if stop:
            self.answer(p)

    def answer(self, p, words="yes, approved", page=PAGE):
        """The stop at off and summary: the draft is shown, and one call records the answer."""
        write(p.work + "/stop-draft.md", page)
        p.records.append({"type": "assistant", "timestamp": run_check.stamp(p.now()), "message": {"role": "assistant", "content": [
            {"type": "text", "text": page}]}})
        at = p.now()
        p.say(words, at)
        out = run_check.record_stop(p.run, words)
        if out["ok"]:
            p.run.data["stops"][-1]["at"] = at
            p.run.save()
        return out

    def runs(self, p):
        folder = p.issue + "/evidence"
        return sorted(os.listdir(folder)) if os.path.isdir(folder) else []

    def test_at_off_the_approval_is_kept_and_nothing_else_is_written_or_checked(self):
        p = self.project("evidence: off\n")
        self.assertEqual(self.said["evidence"], "off")
        self.assertEqual(self.said["settings"]["evidence"], "off")
        self.work(p)
        self.assertEqual(self.runs(p), ["approvals.md"])
        code, out = p.check()
        self.assertEqual((code, out["missing"], out["leaks"]["checked"]), (0, [], "not checked"))
        self.assertIn("no run record was written and nothing was checked", out["plain"])
        self.assertEqual(self.runs(p), ["approvals.md"])

    def test_the_approval_holds_who_when_and_their_words_in_one_file_at_every_value(self):
        for value in ("off", "summary", "full"):
            p = self.project("evidence: %s\n" % value)
            if value == "full":
                p.page()
                run_check.record_stop(p.run, "yes, \"as it is\"\nand now")
            else:
                self.answer(p, "yes, \"as it is\"\nand now")
            found = approvals.read(p.issue)
            self.assertEqual([(e["command"], e["by"], e["words"]) for e in found], [("demo", "the product owner", "yes, \"as it is\" and now")])
            self.assertRegex(found[0]["at"], r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$")
            p.close()

    def test_a_page_that_breaks_the_rules_of_a_page_approves_nothing_at_any_value(self):
        for value in ("off", "summary"):
            p = self.project("evidence: %s\n" % value)
            out = self.answer(p, page=PAGE.replace("None.", "None. " + "word " * 800, 1).replace("## Full files", "## Other"))
            self.assertFalse(out["ok"])
            self.assertIn("no part '## Full files'", out["plain"])
            self.assertEqual(self.runs(p), [])
            p.close()

    def test_at_off_only_a_run_that_waits_for_the_person_is_gone_on_with(self):
        p = self.project("evidence: off\n")
        self.assertFalse(run_check.start(p.run, p.projects)["resumed"])
        write(p.work + "/stop-draft.md", PAGE)
        out = run_check.start(p.run, p.projects)
        self.assertTrue(out["resumed"])
        self.assertIn("stop-draft.md, and has no answer yet", out["waiting"])
        run_check.record_stop(p.run, "yes, approved")
        self.assertFalse(run_check.start(p.run, p.projects)["resumed"])

    def test_at_summary_one_call_writes_a_record_and_checks_the_run(self):
        p = self.project("evidence: summary\n")
        self.work(p)
        code, out = p.check("--summary", "word " * 100)
        self.assertEqual((code, out["ok"], out["skipped"]), (0, True, [{"step": "extra", "why": "the person gave none"}]), out)
        self.assertEqual(self.runs(p), ["approvals.md", os.path.basename(out["record"])])
        with open(out["record"], encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn("every step was done, in order", text)
        self.assertEqual(p.closed_as()["step"], "done")

    def test_at_summary_a_missing_step_is_found_and_the_record_stays_one_file(self):
        p = self.project("evidence: summary\n")
        self.work(p, review=False)
        for _ in range(2):
            code, out = p.check("--summary", "word " * 100)
            self.assertEqual((code, [m["step"] for m in out["missing"]]), (1, ["review", "review"]))
        self.assertEqual(len(self.runs(p)), 2)
        self.assertEqual(p.closed_as()["step"], "incomplete")

    def test_at_summary_the_words_are_asked_for_and_full_wants_its_record(self):
        p = self.project("evidence: summary\n")
        code, out = p.check()
        self.assertEqual(code, 1)
        self.assertIn("--summary", out["plain"])
        p.close()
        p = self.project("evidence: full\n")
        self.assertIn("write the whole run record", p.check("--summary", "done")[1]["plain"])

    def test_defect_a_record_of_300_words_is_written_with_all_its_words(self):
        p = self.project("evidence: summary\n")
        self.work(p)
        said = " ".join("did%d" % n for n in range(1, 301))
        code, out = p.check("--summary", said)
        self.assertEqual((code, out["ok"]), (0, True), out)
        with open(out["record"], encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn(said, text)
        self.assertIn("every step was done, in order", text)

    def test_at_full_a_step_with_no_record_is_still_missing(self):
        p = self.project("evidence: full\n")
        p.put(p.work + "/input.md")
        _, out = p.check()
        self.assertEqual({m["step"] for m in out["missing"]}, {"review", "extra", "record"})

    def test_a_stop_that_is_off_needs_no_call_at_off_and_summary_and_one_at_full(self):
        p = self.project("evidence: summary\n", setting="off")
        self.assertEqual(self.said["stop"], "off")
        self.work(p, stop=False)
        self.assertEqual(p.check("--summary", "done")[0], 0)
        p.close()
        p = self.project("evidence: full\n", setting="off")
        self.assertFalse(p.check()[1]["stops"][0]["ok"])

    def test_the_run_check_asks_for_no_step_a_person_turned_off_and_names_it(self):
        p = self.project("evidence: full\nchecks:\n  fresh-review: off\n")
        self.work(p, stop=False, review=False)
        run_check.record_skip(p.run, "extra", "none")
        p.answer()
        p.put(p.issue + "/evidence/demo-1.md")
        code, out = p.check()
        self.assertEqual((code, out["turned_off"]), (0, ["checks.fresh-review"]), out)
        self.assertIn("Turned off by you, so not asked for: checks.fresh-review", out["plain"])

    def test_the_approvals_given_before_the_issue_had_a_number_move_to_it(self):
        p = self.project("evidence: off\n")
        entry = {"at": "2026-12-13T10:00:00Z", "command": "specify-product", "by": "the owner", "words": "yes"}
        approvals.add(".garura/project/issues/_unfiled", entry)
        self.assertEqual((approvals.carry(p.issue), approvals.carry(p.issue)), (1, 0))
        self.assertEqual(approvals.read(p.issue), [entry])


class Start(unittest.TestCase):
    def start(self, command="shape-work", config="depth: light\n", branch=None, *more):
        p = Project(command, config=config)
        self.addCleanup(p.close)
        if branch:
            p.git("switch", "-q", "-c", branch)
        return p, call(run_check.main, ["start", "--command", command, "--projects-dir", p.projects] + list(more))

    def test_one_call_finds_the_issue_decides_the_settings_and_writes_the_brief_of_the_role_that_does_the_work(self):
        p, (code, out) = self.start(branch="feature/9-book")
        self.assertEqual((code, out["issue_dir"], out["evidence"], out["stop"]), (0, p.issue, "off", "on"), out)
        self.assertNotIn("pages", out)  # shape-work's roles collect their own context (ADR 079)
        self.assertRegex(out["prompt"], r"^Read \S+/context/briefs/shape-work/delivery-lead-1\.md and do what it says\.$")
        self.assertEqual(out["settings"], {"evidence": "off", "checks.hidden-tests": "off", "checks.fresh-review": "off", "checks.reviewer-thinking": "low"})
        self.assertEqual(run_check.read_json(p.run.status_file)["step"], "started")

    def test_the_issue_is_the_number_given_else_the_branchs_else_unfiled(self):
        self.assertTrue(self.start("design-tech", "", "feature/9-book", "--issue", "12")[1][1]["issue_dir"].endswith("/12"))
        self.assertTrue(self.start("design-tech", "")[1][1]["issue_dir"].endswith("/_unfiled"))

    def test_no_command_starts_a_gatherer_and_none_waits_for_one(self):
        # every command's roles ask for what they must know (ADR 079): no manifest has a gatherer, and none chooses pages
        import gather
        names = sorted(n for n in os.listdir(os.path.dirname(HERE)) if os.path.isfile(os.path.join(os.path.dirname(HERE), n, "reference", "run.yaml")))
        self.assertEqual(len(names), 10, names)  # view-work only reads, and has no manifest
        for name in names:
            manifest = run_check.Run(name, ".garura/project/issues/9").manifest()
            self.assertEqual([s["id"] for s in run_check.all_steps(manifest) if s.get("agent") == gather.GATHERER], [], name)
            self.assertFalse(gather.needs_gatherer(manifest), name)
        out = self.start("merge-work", "")[1][1]  # the one command that still has a list, an empty one
        self.assertIsNone(out["gather"])
        self.assertNotIn("gather_note", out)

    def test_a_setting_it_does_not_know_stops_the_run_in_plain_words(self):
        code, out = self.start("design-tech", "evidence: sometimes\n")[1]
        self.assertEqual(code, 2)
        self.assertIn("it can be auto, off, summary or full", out["plain"])

    def test_no_command_is_told_its_session_runs_on_another_model_than_one_the_config_names(self):
        # a command holds the workflow on the cheap model its own file names; models.think and an older writer name no command now
        for name in ("specify-product", "design-ux", "shape-work", "build-work"):
            p = Project(name, config="models:\n  writer: opus\n  think: opus\n")
            self.addCleanup(p.close)
            write(p.session, json.dumps({"type": "assistant", "message": {"model": "claude-sonnet-5", "content": []}}) + "\n")
            out = run_check.start(p.run, p.projects, new=True)
            self.assertNotIn("writer", out, name)
            self.assertEqual(out["models"], {"writer": "opus", "think": "opus"}, name)

    def test_every_command_runs_on_sonnet_and_each_role_that_thinks_on_its_own_model_for_each_step(self):
        import handoff
        commands = os.path.dirname(HERE)
        for name in sorted(os.listdir(commands)):
            path = os.path.join(commands, name, "SKILL.md")
            if os.path.isfile(path):
                with open(path, encoding="utf-8") as fh:
                    head = fh.read().split("\n---\n", 1)[0]
                self.assertIn("\nmodel: sonnet\n", head + "\n", name)
        p = Project("shape-work", config="models:\n  delivery-lead-design: fable\n")
        self.addCleanup(p.close)
        for role, step, wanted in (("delivery-lead", "design", "fable"), ("delivery-lead", "fix", "opus"), ("product-manager", "ask", "opus"),
                                   ("defect-analyst", "design", "opus")):
            self.assertEqual(handoff.model_of(p.run, role, step), wanted, (role, step))


if __name__ == "__main__":
    unittest.main()
