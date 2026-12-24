#!/usr/bin/env python3
"""Tests for jira_text.py: Markdown to Jira's document format and back.

    python3 test_jira_text.py
"""
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jira_text  # noqa: E402

VERDICT = """## QA verdict for PAY-123: PASS

| Lens | Verdict |
|---|---|
| functional | **pass** |

- Who: Dana
- Still owed:
  - the `slow` path
  - [the plan](https://git.example.com/plan)

1. First
2. Second

```
make test
  two spaces
```

> A quote

Done *today*."""


def kinds(doc):
    return [n["type"] for n in doc["content"]]


class Text(unittest.TestCase):
    def test_each_block_becomes_its_own_kind(self):
        doc = jira_text.document(VERDICT)
        self.assertEqual((doc["type"], doc["version"]), ("doc", 1))
        self.assertEqual(kinds(doc), ["heading", "table", "bulletList", "orderedList", "codeBlock", "blockquote", "paragraph"])
        self.assertEqual(doc["content"][0]["attrs"], {"level": 2})

    def test_marks(self):
        found = [(n["text"], n.get("marks", [{}])[0].get("type")) for n in jira_text.document("a **b** *c* `d_*e*` [f](https://x.example/y)")["content"][0]["content"]]
        self.assertEqual(found, [("a ", None), ("b", "strong"), (" ", None), ("c", "em"), (" ", None), ("d_*e*", "code"), (" ", None), ("f", "link")])

    def test_there_and_back_says_the_same(self):
        self.assertEqual(jira_text.markdown(jira_text.document(VERDICT)), VERDICT)

    def test_a_nested_list_stays_nested(self):
        item = jira_text.document(VERDICT)["content"][2]["content"][1]
        self.assertEqual([n["type"] for n in item["content"]], ["paragraph", "bulletList"])

    def test_a_note_for_scripts_is_not_shown_to_people(self):
        self.assertEqual(jira_text.markdown(jira_text.document("<!-- mark -->\nPlan: x")), "Plan: x")

    def test_a_quote_loses_nothing_it_holds(self):
        doc = jira_text.document("> ## Why\n> so\n>\n> | a |\n> |---|\n> | b |\n>\n> ---\n> end")
        self.assertEqual(kinds(doc), ["blockquote", "table", "rule", "blockquote"])
        said = json.dumps(doc)
        for word in ("Why", "so", '"b"', "end"):
            self.assertIn(word, said)

    def test_nothing_gives_a_document_jira_accepts(self):
        self.assertEqual(jira_text.document(""), {"type": "doc", "version": 1, "content": []})

    def test_no_text_node_is_ever_empty(self):
        self.assertNotIn('"text": ""', json.dumps(jira_text.document("****\n\n- \n\n| a | |\n|---|---|\n| | b |\n\n```\n```")))

    def test_snake_case_and_stars_in_a_sum_are_no_marks(self):
        self.assertEqual(jira_text.markdown(jira_text.document("run_check_now is 2 * 3 * 4")), "run_check_now is 2 * 3 * 4")
        self.assertEqual(len(jira_text.document("run_check_now is 2 * 3 * 4")["content"][0]["content"]), 1)

    def test_what_a_person_wrote_in_jira_is_read(self):
        doc = {"type": "doc", "version": 1, "content": [
            {"type": "paragraph", "content": [{"type": "mention", "attrs": {"text": "@Dana"}}, {"type": "text", "text": " see"},
                                              {"type": "hardBreak"}, {"type": "inlineCard", "attrs": {"url": "https://x.example"}}]},
            {"type": "panel", "content": [{"type": "paragraph", "content": [{"type": "text", "text": "inside"}]}]},
            {"type": "somethingNew"}]}
        self.assertEqual(jira_text.markdown(doc), "@Dana see\nhttps://x.example\n\ninside")

    def test_plain_text_stays_as_it_is(self):
        self.assertEqual((jira_text.markdown("as it is"), jira_text.markdown(None)), ("as it is", ""))

    def test_same_words_whatever_the_formatting(self):
        self.assertTrue(jira_text.same("## A **b**\n\n- c", "A b\nc"))
        self.assertFalse(jira_text.same("Landed in abc1", "Landed in abc2"))


if __name__ == "__main__":
    unittest.main()
