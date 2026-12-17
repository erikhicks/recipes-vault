#!/usr/bin/env python3
"""Add a dated entry to a recipe's ## My Notes section in the vault.

    py tools/note.py "grilled tandoori" "Marinade and raita both halve fine."
    py tools/note.py <recipe> <text> --date 2026-12-01 [--vault <path>]

<recipe> matches a note's file name: exact (case-insensitive) first, then a
substring that picks out exactly one recipe. Writes the vault note only; run
tools/sync.ps1 to publish.
"""

import argparse
import datetime
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import envfile  # noqa: E402
from build import SECTION_RE, TAGLINE_RE  # noqa: E402

HEADING = "## My Notes"


def recipe_notes(vault):
    """{title: path} for every note build.py would publish as a recipe."""
    out = {}
    for dirpath, dirs, files in os.walk(vault):
        dirs[:] = [d for d in dirs if not d.startswith(".") and d != "Cuisines"]
        for fn in files:
            title = fn[:-3]
            if not fn.endswith(".md") or title == os.path.basename(dirpath):
                continue
            path = os.path.join(dirpath, fn)
            with open(path, encoding="utf-8") as fh:
                first = fh.readline().strip()
            if TAGLINE_RE.match(first) and any(t.startswith("#type/") for t in first.split()):
                out[title] = path
    return out


def find_recipe(query, titles):
    """The one title query names, or LookupError(sorted candidates)."""
    q = query.strip().lower()
    exact = [t for t in titles if t.lower() == q]
    if len(exact) == 1:
        return exact[0]
    hits = sorted(t for t in titles if q in t.lower())
    if len(hits) == 1:
        return hits[0]
    raise LookupError(hits)


def add_entry(raw, entry):
    """Return raw with entry as the first bullet of ## My Notes."""
    nl = "\r\n" if "\r\n" in raw else "\n"
    lines = raw.replace("\r\n", "\n").split("\n")
    heads = [(i, SECTION_RE.match(x).group(1).strip().lower())
             for i, x in enumerate(lines) if SECTION_RE.match(x)]
    mine = next((i for i, h in heads if h == "my notes"), None)

    if mine is not None:
        j = mine + 1
        while j < len(lines) and not lines[j].strip():
            j += 1
        tail = [""] if j < len(lines) and SECTION_RE.match(lines[j]) else []
        lines[mine + 1:j] = ["", entry] + tail
    else:
        shop = next((i for i, h in heads if h == "shopping list"), None)
        if shop is not None:
            lines[shop:shop] = [HEADING, "", entry, ""]
        else:
            while lines and not lines[-1].strip():
                lines.pop()
            lines += ["", HEADING, "", entry, ""]
    return nl.join(lines)


def main(argv=None):
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    envfile.load_env(here)
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("recipe")
    ap.add_argument("text")
    ap.add_argument("--date", type=datetime.date.fromisoformat,
                    default=datetime.date.today())
    ap.add_argument("--vault")
    args = ap.parse_args(argv)
    text = " ".join(args.text.split())
    if not text:
        ap.error("text is empty")

    vault = args.vault or envfile.require(
        "RECIPE_VAULT", "it should point at the Recipes folder in your vault",
        r"C:\Path\To\Vault\Recipes")
    notes = recipe_notes(vault)
    try:
        title = find_recipe(args.recipe, notes)
    except LookupError as exc:
        hits = exc.args[0]
        print("%s recipes match %r%s" % (len(hits) or "No", args.recipe,
              ":\n  " + "\n  ".join(hits) if hits else ""), file=sys.stderr)
        return 1

    entry = "- %s \u2014 %s" % (args.date.isoformat(), text)
    path = notes[title]
    with open(path, encoding="utf-8", newline="") as fh:
        raw = fh.read()
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(add_entry(raw, entry))
    print("%s\n  %s" % (os.path.relpath(path, vault), entry))
    return 0


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except AttributeError:
        pass
    sys.exit(main())
