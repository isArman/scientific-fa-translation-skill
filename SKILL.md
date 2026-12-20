---
name: scientific-fa-translation-skill
description: >
  Translate English scientific and technical material into formal, natural
  academic Persian (Farsi), or review existing Persian translations for
  accuracy, terminology, fluency, and RTL typography. Supports research
  papers, textbooks, technical documentation, and print-ready Persian PDFs.
  Use for scientific Persian translation, ترجمه علمی، ترجمه تخصصی، and
  بازبینی ترجمه علمی.
---

# Scientific Persian translation

Infer the task from the request. Honor explicit choices of format, terminology,
audience, and scope. Resolve scripts, templates and references relative to
the installed skill, and keep working files in the job workspace.

## Choose a mode

- **quick** — Return a translated sentence, paragraph or excerpt inline.
  Apply the language checks below in memory. Skip announcements, files,
  preflight and builds unless the user requests a file.
- **document** — Translate into the requested editable or non-PDF format.
  Preserve structure and use native formatting. For Markdown with inline
  HTML support use `<div lang="fa" dir="rtl">` and isolate LTR spans.
  For HTML use `assets/rtl-document.html`. Deliver only the requested format.
- **publication** — Use for PDF or print requests and complete documents
  with no format specified. Follow the document preparation and PDF steps below.
- **review** — For an existing translation use [review.md](references/review.md).
  Report concrete issues and suggested corrections. Apply edits when requested.
  With only Persian text, limit conclusions to what can be assessed.

For explicitly requested Persian-to-English translation, retain English
technical names and use English layout.

## Language and accuracy

Infer the audience, practices (jobs), subjects and genre from the source.
Use `journal` for papers, theses and scientific reviews, `system-docs` for
technical books, guides, specifications and runbooks. Follow the
[terminology policy](references/terminology.md) for field terms, first
mentions, inflection and source-exact forms. Keep identifiers intact.
Write ordinary prose in natural formal فارسی معیار using the
[scientific style guide](references/scientific-style.md). Use Western
digits and preserve the original calendar, precision, units and dates.

Translate from the supplied source. Compare the draft with the original for
omissions, additions, negation, numerical details, causal claims and hedges
such as “may” or “suggest”. Ask about unresolved ambiguity that changes a
claim. Flag lesser uncertainties together when relevant. Even for short excerpts,
read the Persian alone before delivery. If the reader must backtrack to
identify the action, referent or condition, rewrite the sentence in context.
Check the revised paragraph against the source for meaning and scope.
For substantial work or difficult passages use [review passes](references/ensemble.md).

## Document preparation

- For files and URLs use [source ingestion](references/source-ingest.md).
  Inventory the requested range, including contents, abstract, notes,
  figures and tables. Preserve bibliography entries in their source language.
  For jobs over roughly 15 pages use [long documents](references/long-documents.md)
  for section tracking and resumption. Apply print steps only to PDF requests.
- For substantial documents, announce level, jobs, subjects and genre and
  record concept decisions before drafting. For print sources create
  `terms.tsv` with a `# level: journal` or `# level: system-docs` line and
  `manifest.txt` even when there are no figures. For exact English forms add
  `# english_forms: preserve-source` when requested.
- Follow [RTL isolation](references/rtl-bidi.md) where supported. Isolate
  whole joined LTR runs, including dates, formulas, URLs and inline code.
  Keep listings monospaced, LTR and left-aligned. Translate captions and
  labels, retain numbering, and preserve artwork, order and subfigure layout.
  Verify coverage and readability in the requested format.

## Publication

Read [PDF output](references/pdf-output.md) and run `scripts/preflight.sh`.
Prefer `assets/rtl-document.tex` with XeLaTeX and xepersian. Use HTML with
Chromium or WeasyPrint when TeX is unavailable. Use Vazirmatn for body text,
preserve heading hierarchy and show clickable URLs alongside descriptive
links in print. Include the translated table of contents for books.

Set `skill` to the skill directory, `level` to the selected policy, `slug` to
a filename stem and `out` to the requested or workspace delivery directory.
Run from the job directory, substituting doc.html for HTML. Lint each part
during drafting and the assembled source before delivery.

```bash
python3 "$skill/scripts/check-fa.py" doc.tex --level "$level" --terms terms.tsv --manifest manifest.txt --strict
bash "$skill/scripts/build-pdf.sh" doc.tex "$slug" --level "$level" --terms terms.tsv --manifest manifest.txt --output-dir "$out" --verify
```

Inspect rendered pages for RTL punctuation, glyphs, code, figures and links.
For chapters and page ranges review a contact sheet of every page and zoom
dense layouts. Confirm complete requested coverage in the PDF and extracted
TXT, including visible links. Report both paths, page count and engine.
For reversed copy order in Chrome or Edge, recommend the TXT or Firefox.
