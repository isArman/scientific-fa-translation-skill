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
  Apply the language checks below in memory. Skip terminology reports, files,
  preflight and builds unless the user requests a file.
- **document** — Translate into the requested editable or non-PDF format.
  Preserve structure and use native formatting. For Markdown with inline
  HTML support use `<div lang="fa" dir="rtl">` and isolate LTR spans.
  For HTML use `assets/rtl-document.html`. Deliver only the requested format.
- **publication** — Use for PDF or print requests and complete documents
  with no format specified. Follow the document preparation and PDF steps below.
- **review** — For an existing translation use [quality review](references/quality-review.md).
  Report concrete issues and suggested corrections. Apply edits when requested.
  With only Persian text, limit conclusions to what can be assessed.

## Language and accuracy

Choose vocabulary independently of document genre. Apply the
[terminology policy](references/terminology.md). Default to `technical`
with English specialist terms and natural Persian verbs. Use `balanced`
for established Persian equivalents or `source-exact` for exact English
forms. Keep identifiers intact. Use [Persian style](references/persian-style.md).
Preserve the original precision, calendar, dates, units and symbols.

Use four stages for [translation and verification](references/translation.md).
First [extract claims](references/claims.md) from the source before drafting.
Translate by paragraph, then edit the Persian alone for fluency and coherence.
Use the [Persian-only review](references/claims.md#persian-only-review) before
alignment. Record the review method and address style suggestions in context.
Check [locked terminology](references/terminology.md#protecting-approved-technical-forms-during-editing)
before and after editing.
Finally extract claims from the edited text independently and reconcile them
with the originals. Repeat the last two stages for corrections. Keep quick
checks in memory. For documents and publication use paired claim files for
scientific claims alongside the existing fidelity checks. For bilingual review
compare the supplied texts directly, within the requested scope.
For documents, publication and paired reviews, run the
[combined review](references/claims.md#independent-language-model) after
editing when independent review is authorized and available. Send every
aligned unit to a fresh reviewer, including units with no script findings.
Keep both sources of evidence. Resolve or report every flagged unit before
delivery. If independent review is unavailable, state that coverage gap.
Resolve ambiguities that affect the science. Use the paired fidelity check
for documents and [quality review](references/quality-review.md) for
severity and scoring. Unresolved critical errors block approval.

## Document preparation

- For files and URLs use [source ingestion](references/source-ingest.md).
  Inventory the requested range, including contents, abstract, notes,
  figures and tables. Preserve bibliography entries in their source language.
  For multi-section or recurring projects use [long documents](references/long-documents.md)
  for section tracking and resumption. Apply print steps only to PDF requests.
- Use project-local `terms.tsv` for recurring decisions. For print sources
  include a `# policy: technical`, `balanced` or `source-exact` setting and
  create `manifest.txt` even for zero images. Keep decisions internal unless
  the user asks for them or a material choice requires clarification.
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

Set `skill` to the skill directory, `slug` to
a filename stem and `out` to the requested or workspace delivery directory.
Run from the job directory, substituting doc.html for HTML. Lint the assembled
source during drafting and before delivery.

```bash
python3 "$skill/scripts/check-fa.py" doc.tex --terms terms.tsv --manifest manifest.txt --strict
bash "$skill/scripts/build-pdf.sh" doc.tex "$slug" --terms terms.tsv --manifest manifest.txt --output-dir "$out" --verify
```

Inspect rendered pages for RTL punctuation, glyphs, code, figures and links.
For chapters and page ranges review a contact sheet of every page and zoom
dense layouts. Confirm complete requested coverage in the PDF and extracted
TXT, including visible links. Report both paths, page count and engine.
