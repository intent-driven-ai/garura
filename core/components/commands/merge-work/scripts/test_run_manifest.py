#!/usr/bin/env python3
"""S12: a run of /merge-work that skipped a step, or leaked an input, never closes as done. The tests
are the shared ones of _shared/test_manifest_support.py, run on this command's reference/run.yaml.

    python3 test_run_manifest.py
"""
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import run_check  # noqa: E402
from test_manifest_support import COMPONENTS, ManifestCase  # noqa: E402


class MergeWorkRun(ManifestCase, unittest.TestCase):
    command = "merge-work"
    pages_scenario = "S15"  # S15: it reads no page and starts no agent of its own, so no gatherer starts
    page_scenario = "S13"
    files = {"need.json": {"review": True}, "review-work.json": {"posted": {"abc": {}}}}
    not_here = ("accept", "files-yes")  # only a run with such findings, or such files, has them; checked below

    def test_S14_a_merge_over_findings_needs_their_acceptance_on_record(self):
        for answer, record in (("accept F1 because the tests come next week", True), ("approved", False)):
            p = self.project()
            self.files = dict(MergeWorkRun.files, **{"ready.json": {"needs_acceptance": True}})
            p.files = self.files
            for step in run_check.all_steps(p.run.manifest()):
                if step["id"] == "stop":
                    p.answer(answer)
                elif step["id"] == "accept":
                    if record:
                        p.put(p.work + "/accept.json", {"ok": True, "words": answer})
                        p.put(p.work + "/ready-after.json", {"ready": True})
                else:
                    p.do_step(step)
            code, out = p.check()
            self.assertEqual(code, 0 if record else 1, out)
            self.assertEqual({m["step"] for m in out["missing"]}, set() if record else {"accept"})

    def test_S17_files_nobody_can_place_need_the_persons_answer_unless_the_stop_is_off(self):
        for setting, left_out, missing in (("on", None, []), ("on", "files-yes", ["files-yes"]), ("off", None, [])):
            self.settings = {"merge-work": setting}
            self.files = dict(MergeWorkRun.files, **{"left.json": {"ask": True, "unsure": [{"file": "stranger.txt"}]}})
            p = self.project()
            p.do_all(leave_out=left_out)
            _, out = p.check()
            self.assertEqual([m["step"] for m in out["missing"]], missing, out)
            p.close()

    def test_S18_a_head_that_needs_a_review_needs_its_result_and_an_approved_one_needs_none(self):
        for review, left_out, missing in ((True, "review", ["review"]), (False, "review", [])):
            self.files = dict(MergeWorkRun.files, **{"need.json": {"review": review}})
            p = self.project()
            p.do_all(leave_out=left_out)
            _, out = p.check()
            self.assertEqual([m["step"] for m in out["missing"]][:1], missing, out)
            p.close()


    def test_S15_the_command_holds_the_workflow_and_its_scripts_commit_ask_and_write_the_page(self):
        skill = self.skill() + " " + " ".join(open(os.path.join(os.path.dirname(HERE), "reference", "left-behind.md"), encoding="utf-8").read().split())
        for name in os.listdir(os.path.join(COMPONENTS, "skills")):
            if not name.startswith("_"):
                self.assertNotRegex(skill, r"(?<![\w/-])%s(?![\w-])" % re.escape(name))
        self.assertNotRegex(skill, r"(knowledge|standards)/[\w/-]+\.(md|yaml)|<W>/pages")
        for part in ("left_behind.py commit", "left_behind.py ask", "merge_run.py page", "ready_check.py push"):
            self.assertIn(part, skill)


if __name__ == "__main__":
    unittest.main()
