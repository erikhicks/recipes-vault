"""Tests for ## My Notes: the parser in build.py and the writer in note.py.

    py -m unittest discover -s tools -p "test_*.py" -v
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build  # noqa: E402


class ParseNotesTest(unittest.TestCase):
    def test_separators_continuations_and_order(self):
        body = [
            "- 2026-11-02: Needs 10 more min in the oven.",
            "- 2026-12-16 — Halved the chili; still hot.",
            "  Kids ate it.",
            "- 2026-12-01 - Hyphen separator.",
            "- 2026-12-05 – En dash separator.",
            "- 2026-12-03 No separator at all.",
        ]
        self.assertEqual(build.parse_notes(body), [
            {"date": "2026-12-16", "md": "Halved the chili; still hot.\nKids ate it."},
            {"date": "2026-12-05", "md": "En dash separator."},
            {"date": "2026-12-03", "md": "No separator at all."},
            {"date": "2026-12-01", "md": "Hyphen separator."},
            {"date": "2026-11-02", "md": "Needs 10 more min in the oven."},
        ])

    def test_undated_entries_go_last_in_source_order(self):
        body = ["- First undated", "", "- 2026-01-01 — dated", "---",
                "Stray line under the heading", "* Second undated"]
        self.assertEqual(build.parse_notes(body), [
            {"date": "2026-01-01", "md": "dated"},
            {"date": None, "md": "First undated"},
            {"date": None, "md": "Stray line under the heading"},
            {"date": None, "md": "Second undated"},
        ])

    def test_invalid_date_is_kept_as_text(self):
        self.assertEqual(build.parse_notes(["- 2026-13-45 — odd"]),
                         [{"date": None, "md": "2026-13-45 — odd"}])

    def test_empty_section(self):
        self.assertEqual(build.parse_notes(["", "---", ""]), [])


class ParseRecipeNotesTest(unittest.TestCase):
    def test_my_notes_is_not_an_extra(self):
        import tempfile
        with tempfile.TemporaryDirectory() as vault:
            path = os.path.join(vault, "Toast.md")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write("#type/side\nCrisp bread.\n\n## My Notes\n- 2026-12-16 — Butter first.\n\n"
                         "## Notes\nClipped note.\n\n## Shopping List\n- [ ] 2 slices bread\n")
            r = build.parse_recipe(path, vault)
        self.assertEqual(r["notes"], [{"date": "2026-12-16", "md": "Butter first."}])
        self.assertEqual([x["heading"] for x in r["extras"]], ["Notes"])


if __name__ == "__main__":
    unittest.main()
