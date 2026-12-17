"""Tests for ## My Notes: the parser in build.py and the writer in note.py.

    py -m unittest discover -s tools -p "test_*.py" -v
"""
import contextlib
import io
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

    def test_date_only_bullet_with_continuation_has_no_leading_newline(self):
        self.assertEqual(build.parse_notes(["- 2026-12-16", "  continued"]),
                         [{"date": "2026-12-16", "md": "continued"}])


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


import tempfile  # noqa: E402

import note  # noqa: E402

RECIPE = ("#type/main #cuisine/indian\nSummary line.\n\n**Total time:** 1 hr\n\n"
          "## Shopping List\n- [ ] 1 chicken\n\n## Instructions\n1. Cook it.\n")


class NoteWriterTest(unittest.TestCase):
    def test_creates_section_before_shopping_list(self):
        out = note.add_entry(RECIPE, "- 2026-12-16 — Halve it.")
        self.assertIn("**Total time:** 1 hr\n\n## My Notes\n\n- 2026-12-16 — Halve it.\n\n"
                      "## Shopping List\n", out)
        self.assertEqual(out.replace("## My Notes\n\n- 2026-12-16 — Halve it.\n\n", ""), RECIPE)

    def test_appends_section_when_no_shopping_list(self):
        out = note.add_entry("#type/main\nJust text.\n", "- 2026-12-16 — x")
        self.assertEqual(out, "#type/main\nJust text.\n\n## My Notes\n\n- 2026-12-16 — x\n")

    def test_prepends_to_existing_section(self):
        src = "#type/main\n\n## My Notes\n- 2026-01-01 — old\n\n## Shopping List\n- [ ] a\n"
        out = note.add_entry(src, "- 2026-12-16 — new")
        self.assertIn("## My Notes\n\n- 2026-12-16 — new\n- 2026-01-01 — old\n\n## Shopping", out)

    def test_fills_empty_existing_section(self):
        src = "#type/main\n\n## My Notes\n\n## Shopping List\n- [ ] a\n"
        out = note.add_entry(src, "- 2026-12-16 — new")
        self.assertIn("## My Notes\n\n- 2026-12-16 — new\n\n## Shopping List", out)

    def test_preserves_crlf(self):
        out = note.add_entry(RECIPE.replace("\n", "\r\n"), "- 2026-12-16 — x")
        self.assertNotIn("\n", out.replace("\r\n", ""))
        self.assertIn("\r\n## My Notes\r\n\r\n- 2026-12-16 — x\r\n", out)

    def test_find_recipe(self):
        with tempfile.TemporaryDirectory() as vault:
            os.makedirs(os.path.join(vault, "Keto"))
            for rel, body in [("Grilled Tandoori Chicken.md", RECIPE),
                              ("Keto/Tandoori Chicken Thighs.md", RECIPE),
                              ("Tandoori Ideas.md", "just a scratch note\n")]:
                with open(os.path.join(vault, rel), "w", encoding="utf-8") as fh:
                    fh.write(body)
            notes = note.recipe_notes(vault)
            self.assertEqual(sorted(notes), ["Grilled Tandoori Chicken", "Tandoori Chicken Thighs"])
            self.assertEqual(note.find_recipe("grilled tandoori", notes), "Grilled Tandoori Chicken")
            self.assertEqual(note.find_recipe("TANDOORI CHICKEN THIGHS", notes),
                             "Tandoori Chicken Thighs")
            with self.assertRaises(LookupError) as ctx:
                note.find_recipe("tandoori", notes)
            self.assertEqual(ctx.exception.args[0],
                             ["Grilled Tandoori Chicken", "Tandoori Chicken Thighs"])
            with self.assertRaises(LookupError):
                note.find_recipe("lasagne", notes)

    def test_main_ambiguous_writes_nothing(self):
        with tempfile.TemporaryDirectory() as vault:
            for name in ("A Stew.md", "B Stew.md"):
                with open(os.path.join(vault, name), "w", encoding="utf-8") as fh:
                    fh.write(RECIPE)
            with contextlib.redirect_stdout(io.StringIO()), \
                    contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(note.main(["stew", "text", "--vault", vault]), 1)
            for name in ("A Stew.md", "B Stew.md"):
                with open(os.path.join(vault, name), encoding="utf-8") as fh:
                    self.assertEqual(fh.read(), RECIPE)

    def test_main_rejects_empty_text(self):
        with tempfile.TemporaryDirectory() as vault:
            path = os.path.join(vault, "A Stew.md")
            with open(path, "w", encoding="utf-8", newline="") as fh:
                fh.write(RECIPE)
            with contextlib.redirect_stdout(io.StringIO()), \
                    contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit) as ctx:
                    note.main(["a stew", "   ", "--vault", vault])
            self.assertEqual(ctx.exception.code, 2)
            with open(path, encoding="utf-8", newline="") as fh:
                self.assertEqual(fh.read(), RECIPE)

    def test_main_writes_dated_entry(self):
        with tempfile.TemporaryDirectory() as vault:
            path = os.path.join(vault, "A Stew.md")
            with open(path, "w", encoding="utf-8", newline="") as fh:
                fh.write(RECIPE)
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(note.main(["a stew", "Halve it.", "--date", "2026-12-16",
                                            "--vault", vault]), 0)
            with open(path, encoding="utf-8", newline="") as fh:
                self.assertIn("## My Notes\n\n- 2026-12-16 — Halve it.\n", fh.read())


if __name__ == "__main__":
    unittest.main()
