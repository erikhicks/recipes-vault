# My Notes: personal, dated comments on recipes

## Goal

Erik's own comments on a recipe are written in the Obsidian note and published
to the site by the existing `sync.ps1` flow. One-way only: the vault stays the
single source of truth and the site never writes.

## Vault format

```markdown
## My Notes
- 2026-12-16 — Halved the chili; still plenty hot. Kids ate it.
  Next time try smoked paprika instead.
- 2026-11-02: Needs 10 more min in the oven than it says.
```

- The heading is exactly `## My Notes`, matched case-insensitively. `## Notes` is
  left alone: clippings already use it, and it keeps publishing as a generic extra.
- An entry is a `-` or `*` bullet. If it starts with an ISO date (`YYYY-MM-DD`),
  that date is the entry's date. The separator after the date can be `—`, `–`,
  `-` or `:`, with optional spaces around it, and is stripped.
- An indented, non-bullet line continues the previous entry and is joined with
  a newline.
- A bullet without a date becomes an entry with `date: null`, and `build.py`
  prints a warning for it.
- Blank lines and `---` are ignored. Any other text in the section that isn't
  under a bullet becomes an undated entry and gets the same warning.

## Bundle

Each recipe gets `notes: [{ "date": "2026-12-16" | null, "md": "..." }]`,
sorted with the newest date first and undated entries last, each group keeping
its source order. Recipes with no notes get `[]`. The `My Notes` section is
never added to `extras`.

Changing only notes counts as an update in the commit message. Recipe ids
aren't affected: rename detection compares ingredients and steps only.

## Site

- **Placement:** directly after the summary on the recipe ticket, before the
  shopping list. Not rendered at all when `notes` is empty.
- **Style:**
  - a thin left rule in the thermal-print red
  - dates in DM Mono
  - text in body Barlow
  - an entry's `md` goes through the existing inline renderer used for extras
  - works in both the `ink` and `paper` themes
  - in cook mode it scales up like the rest of the ticket
- **Search:** each note's `md` is added to the recipe's search haystack.
- **List cards:** recipes with notes show a small marker with the note count,
  e.g. a pen glyph and `2`, beside the existing card metadata.

## Testing

- Parser: a fixture note covering mixed separators, a continuation line, an
  undated bullet and out-of-order dates. Assert the parsed `notes` and that a
  warning is printed. This runs under `py tools/build.py` with no new
  dependencies, as a small stdlib self-test script.
- `tools/smoke.html` runs against the real bundle. It picks the first recipe
  whose `notes` is non-empty, opens it, and asserts two things: the notes block
  appears after the summary in date order, and searching a word from a note
  finds the recipe. If no recipe has notes yet, it reports a visible `SKIP`
  rather than passing silently.

## Docs

A short "My Notes" section in the README's parsing notes.

## Out of scope

Writing notes from the site, any device-local notes, and editing the
Obsidian template.
