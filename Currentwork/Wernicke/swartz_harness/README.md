# The Swartz Harness

> **In memory of Aaron Swartz (1986–2013).** `html2text`, the program that turns a web page into readable text, is his code, written when he was a teenager, and it is still used everywhere. Cody has promised to keep that code alive and **unaltered in perpetuity**. This directory keeps the promise in two ways: `vendor/html2text/` is a byte-identical copy of the released package (every file's SHA-256 is in `vendor/MANIFEST.sha256`, checked on every load; one changed byte and the harness refuses to run), and every new behaviour lives in the wrapper `harness.py`, never in his code.

**What it does.** `Harness().convert(html)` returns `(plain_text, report)`.
1. **Feed-in** (`harness.feed_in`): decode, drop scripts/styles/comments, pick the main-content region of the page (SEP: `preamble` + `main-text`; also MediaWiki, `<article>`, `<main>`), fall back to the whole page.
2. **html2text**, Aaron Swartz's code, with only its own public options (no links, images, emphasis; no wrapping).
3. **Feed-out** (`harness.feed_out`): Markdown to plain prose lines, then the miss detectors (leftover links, tags, entities, nav words, private-use glyphs ...). Every hit is counted in the report, so a miss is recorded, never silently fixed.

**Use:** `VAPMIP/.venv/bin/python harness.py page.html > page.txt` (report on stderr). Tests: `VAPMIP/.venv/bin/python -m pytest tests -q`.

**Rules.** Never edit anything under `vendor/`. To move to a newer html2text, add the new release as a second vendor directory with its own manifest, run the tests on both, and keep the old one. Licence: GPL-3.0-or-later (`vendor/COPYING`), as html2text.

Where it sits: the Wernicke side (semantic corpus preparation). The sanitizer (`../sanitize/`) works downstream of this on tokens.
