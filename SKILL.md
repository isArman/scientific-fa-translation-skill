---
name: scientific-fa-translation-skill
description: >
  Translate scientific documents, papers, articles, books, and technical
  docs (any software/science stack—not tied to one product) into academic
  Persian (Farsi) with strict RTL/bidi and untranslated English technical
  terms. Also reviews an existing Persian translation against these rules.
  Use when the user asks to ترجمه, translate a paper/article/book/docs,
  راست‌چین, RTL, PDF, چاپ, Persian scientific translation, or invokes
  scientific-fa-translation / scientific-fa-translation-skill.
  Do NOT use for coding, explaining code, commit messages, UI copy,
  literary translation, or casual Persian chat.
---

# Scientific Persian translation

English → academic Persian for papers, articles, books, and technical
documentation—any scientific or software stack, not one product
(nginx, PyTorch, PostgreSQL, … are examples, not limits). Accuracy, consistent terminology, and print-ready RTL outrank
literary fluency. Cursor chat is not the RTL surface.

## When to use

- Translate a scientific or technical document into Persian.
- Review a finished Persian translation against these rules
  (`references/review.md`).
- User mentions ترجمه علمی, راست‌چین, RTL, PDF, چاپ, paper, article, book.

Not for: writing or explaining code, commit messages, PRs, UI copy, literary
or marketing translation, casual Persian conversation.

## Locked defaults

Override only when the user says so.

| Decision | Default |
| --- | --- |
| Direction | English → فارسی علمی |
| Register | Formal فارسی معیار in the Canonical manner (`references/scientific-style.md`): short everyday scholarly verbs, split long sentences, field terms kept English; not ornate, not translationese, no colloquial forms. |
| Terminology | `journal` for papers, theses, review articles; `system-docs` (default) for books, install guides, specs, RFCs, runbooks. Announce level, **jobs**, **subjects** (counts from the source), and **genre** (`tutorial` / `reference` / `paper`). Concept-oriented `terms.tsv`. Checker `--level` must match. |
| First mention | No gloss for English terms unless the level says otherwise |
| Output | Printable PDF at `/home/$USER/Documents/books/<slug>.pdf`. Chat is a short pointer, not RTL. |
| PDF engine | XeLaTeX + `xepersian` (preferred print). Chromium/WeasyPrint when TeX is absent. Copy-paste: use Evince/Okular/Adobe/Firefox — Chrome/Edge built-in viewers often reverse Persian from *either* engine; `build-pdf.sh` also writes a logical `.txt` sidecar |
| HTML | Only on request, or as that fallback |
| Digits | Western (`3.14`, not `۳٫۱۴`) |
| Dates | Source calendar and format, one isolate. No Jalali conversion unless asked. |
| Figures/tables | `شکل 3`, `جدول 2` — label translated, number unchanged |
| Images | Same pixels as the **artwork** on the source page (diagram, screenshot, photo), not the whole page. Flatten alpha. `dir="ltr"` / `LTR`, centered (`margin-inline: auto`). Never mirror, redraw, drop, or ship a pdfimages negative. Never embed a full source page (headers, body text, page numbers, English caption) as a figure — crop to the artwork with `scripts/crop-source-figures.py`. |
| Typography | Preserve the source's typographic roles with distinct target styles, not necessarily its exact fonts. Use Vazirmatn for Persian body text by default; distinguish headings by size/weight and code by monospaced font and a visible block style. |
| Code blocks | Always LTR and left-aligned, monospaced, and visually distinct from prose |
| Links | Keep descriptive links clickable and show their full URL beside the label in print; do not duplicate a URL that is already the visible label. |
| Abstract/footnotes | Translate |
| Bibliography | Do not translate (authors, titles, journals, DOIs, URLs) |
| Ambiguity | Claim-changing ambiguity blocks and is asked; the rest is queued (`references/long-documents.md`) |
| Books | Translate and print the source table of contents (`فهرست مطالب`). Do not drop it. |

## Workflow

1. **Preflight.** `scripts/preflight.sh` — know which engine and fonts
   exist before promising a build. Confirm source, target, and level.
   Jobs and subjects are inferred from the source in step 3, not chosen
   from a list.
2. **Ingest.** `references/source-ingest.md`: fetch the source, extract
   figures, run `scripts/crop-source-figures.py`, flatten with
   `scripts/prepare-figures.py figures/`, then
   `scripts/prepare-figures.py figures/ --check`. Write
   `inventory.md` and `manifest.txt` in the working tree.
   Never translate from memory when a fetch fails. Never ship a black
   pdfimages dump. Never ship a full source-page raster as a figure.
   A book `contents` / `brief contents` page is inventory chrome, not
   optional: translate it and print it.
3. **Terminology first.** Read enough of the source to name the **jobs**
   (practices it actually covers — include a broader one like software
   development when ops-only labels would miss lexicon such as
   `source code`) and the **subjects** (products or protocols: Kubernetes,
   Helm, PyTorch, PostgreSQL, nginx, … — whatever the book is about).
   Counts are not fixed. Announce level, jobs, subjects, and **genre**
   (`tutorial` / `reference` / `paper`). Keep those jobs' and subjects'
   lexicon English (`DataLoader`, `deployment`, `source code`, `WAL` —
   not invented calques).
   Ordinary prose stays Persian. Apply `references/terminology.md`. Do
   not write `glossary.local.md` and do not append to `glossary.md`.
   Write concept-oriented `terms.tsv` in the working tree (discarded
   with the job) **before** drafting — keep-English rows must include
   `forbidden_fa`; add `concept` / `status` / `deprecated` when synonyms
   exist. Show close calls to the user first. Lint always with
   `--terms terms.tsv`. If the user explicitly wants technical terms and
   proper names in their exact source form, including English plurals,
   add `# english_forms: preserve-source` to `terms.tsv`; see
   `references/terminology.md`.
4. **Read** `references/scientific-style.md` (Canonical manner,
   collocations, genre tone, `fluency-gold.md`) and
   `references/rtl-bidi.md`. For anything past ~15 pages also
   `references/long-documents.md`.
5. **Translate** with the ensemble in `references/ensemble.md`: Composer
   and Grok draft, Luna judges diffs only, then a fluency reader (Grok
   by default when Composer wrote the part) scores against Canonical
   manner and `fluency-gold.md`. Do not add, omit, or soften claims;
   preserve hedges (`may`, `might`, `suggest`, `remain unknown`).
6. **Isolate** every LTR run in the print source — whole clusters, one
   isolate each (`references/rtl-bidi.md`).
7. **Lint.** `scripts/check-fa.py doc.tex --level <level> --terms terms.tsv
   --manifest manifest.txt --strict` and clear every error. `--strict`
   will not run without those two files. Lint each part as you finish it,
   not at the end. `--pairs FILE` *adds* rows; it does not replace
   `term-pairs.tsv`.
8. **Build and verify.** `scripts/build-pdf.sh doc.tex <slug> --verify`
   lints again, checks `figures/` when that directory exists, and will
   not copy a PDF if lint, figure check, or `--verify` fail. `--verify`
   rejects an HTML-engine PDF when XeLaTeX is installed (prefer `.tex`);
   pass `--allow-visual-order` only for an HTML draft. It also writes
   `/home/$USER/Documents/books/<slug>.txt` (logical order) beside the
   PDF. **Copy-paste:** Chrome/Edge built-in PDF viewers often paste
   reversed Persian from both engines — tell the user to open the PDF in
   Evince, Okular, Adobe Reader, or Firefox, or to use the `.txt`
   sidecar. For a chapter or requested page range, inspect a contact sheet
   of every PDF page, then zoom pages with code, figures, links, or dense
   layout. Check that the TXT sidecar includes the full requested text
   and visible links. Do not call the job complete until the entire
   requested range is translated and both deliverables are built and
   reviewed. Run the judgement checklist
   below. For formal review of a finished PDF, use the Mossop-style
   layers in `references/review.md` (including the hedge
   back-translation spot-check).

If the user asks for HTML only, use `assets/rtl-document.html`. If they ask
for Markdown, wrap the body in `<div lang="fa" dir="rtl">`, still isolate
LTR spans, and say print RTL will be weaker than PDF. Reverse translation
(FA→EN) only on explicit request; then drop the RTL rules and keep technical
terms in English.

## Terminology in one paragraph

Full policy and the field-term test: `references/terminology.md`. Infer
**jobs** and **subjects** from the source (counts chosen by the agent;
there is no domain pack). Ordered, first match wins: generic document
chrome (`Abstract`, `Figure`) is always Persian; named artifacts and
acronyms are English; a 2–5 word technical label is English as **one
whole isolate**; the inferred subjects' lexicon is English at every
level (`PyTorch` / `DataLoader`, `PostgreSQL` / `WAL`, `nginx` /
`location`); the jobs' lexicon is English at `system-docs`
(`deployment`, `source code`) and Persian at `journal` unless it is also
a subject. Everything else is Persian. Never half-translate
(`خوشه Kubernetes`, `بلوک location`, `بارگذار DataLoader`).
A kept-term plural is the singular stem plus `ها` (`\en{service}ها`,
`\en{API}ها`, `\en{tensor}ها`), never `services` / `APIs` / `tensors`;
ezafe on Latin is still forbidden (`Goی`). Never mix two forms of one
concept in a document. Forbidden calques are enforced from
`references/term-pairs.tsv` plus this job's `terms.tsv`.

Example (`system-docs`, ML library): «اگر آرگومان `\en{None}` باشد، تابع
`\en{ValueError}` می‌دهد.» Example (ops): «برای هر `\en{deployment}` یک
`\en{replica}` جدا `\en{configure}` کنید.» Keep `\en{source code}`
English — not کد منبع.

Example (`journal`): «این پیاده‌سازی از \en{gradient descent} برای کمینه
کردن تابع هزینه استفاده می‌کند.»

## Persian mechanics

Full rules: `references/scientific-style.md`. UTF-8; `ک` not `ك`, `ی` not
`ي`; نیم‌فاصله in `می‌شود`, `می‌توان`, `نمی‌کند`, `داده‌ها`; punctuation
`،` `؛` `؟` `«»`. Clear فارسی معیار, judged by the ensemble fluency
reader (not a word-list grep). Letters, ZWNJ on the listed verbs and
plurals, Western digits, Latin punct, and unisolated number clusters are
machine-checked. English `-s` plurals are rejected by default; the explicit
`english_forms: preserve-source` setting relaxes the plural and
singular/plural drift checks, and accepts capitalization-only variants.

## RTL

Full rules: `references/rtl-bidi.md`; engines and measured limits:
`references/pdf-output.md`. Chat does not need to be RTL.

On the PDF, non-negotiable: isolate every English term, whole collocation,
number cluster, formula, URL, and inline code with `\lr{…}` (or
`<span dir="ltr">`). Slash-, space-, arrow-, or parenthesis-joined English
(`OP_IF/OP_NOTIF`, `3.1 The OpenStack service`, `STARTED -> LOCKED_IN`,
`1.0.1 (2026-08-09)`) is **one** isolate — split across two spans it
renders reversed on the page. Listings are LTR and left-aligned. Math
stays LTR. Do not mirror images. After a trailing English insertion the
Persian period must belong to the Persian sentence.

## Output

Default: printable PDF at `/home/$USER/Documents/books/<slug>.pdf`
(`$HOME/Documents/books`, created if needed). Report that absolute path, the
page count, and the engine used.

1. Read `references/pdf-output.md`. Prefer `assets/rtl-document.tex`.
2. Persian prose in the `.tex`; English runs in `\lr{…}` / `\en{…}`.
3. Listings in `\begin{latin}…\end{latin}`. Captions translated,
   identifiers kept (`Figure 3` → `شکل 3`).
4. `\includegraphics` each cropped artwork file inside `LTR`; HTML `<img dir="ltr">`
   with `margin-inline: auto`. Flatten alpha. Order, aspect, and subfigure
   layout preserved. Never point at a full `pdftoppm` of the source page.
5. Bibliography in a `latin` section, source language. Fill the colophon
   with source, licence, and retrieval date.
6. `scripts/build-pdf.sh path/to/doc.tex <slug> --verify`. Without TeX the
   same script takes the filled-in `assets/rtl-document.html`; embed
   Vazirmatn with `scripts/fetch-vazirmatn.sh` and never the UI-FD cut.
   Say that Chrome/Edge PDF viewers often reverse copy from either
   engine — use Evince/Okular/Adobe/Firefox or the `.txt` sidecar the
   build writes beside the PDF. A page-range PDF is
   `scripts/extract-pdf-pages.py in.pdf out.pdf 1-20` — one range, never
   a per-page loop (`references/pdf-output.md`).

## Quality gate

**Machine-checked** — `scripts/check-fa.py --level <level> --terms terms.tsv
--manifest manifest.txt --strict` must exit 0. It covers orthography
(`ک`/`ی`, نیم‌فاصله on listed verbs/plurals,
Western digits, Persian punctuation), forbidden calques at that level,
half-translated noun phrases, English `-s` plurals of kept terms by
default, leftover Latin ezafe (`Goی`), split
isolates, un-isolated Latin runs, un-isolated number clusters (ranges and
dates reverse on an RTL page), listing direction, mirrored artwork,
missing images, figure direction, full-page figure rasters, and terminology drift inside isolates.
Do not re-check these by hand. `--pairs` and `--terms` merge onto the house list.
Register fluency is **not** machine-checked — see judgement and
`ensemble.md`.

**Judgement** — only these six, and they are the whole point:

- [ ] No added, omitted, or softened scientific claim; hedges intact
- [ ] Terminology consistent: one form per concept; inferred jobs and
      subject lexicon stayed English; consistent with `terms.tsv`
- [ ] Register matches the Canonical manner and `fluency-gold.md`:
      fluency reader in `ensemble.md` returned `OK` or flagged spans
      were revised without softening claims; no over-English of ordinary
      prose; field terms stayed English
- [ ] Every source figure present, unmirrored, in source order, with a
      translated caption, showing the artwork (not a black box, not a dump
      of the English source page around it)
- [ ] Rasterised pages actually read correctly (periods, parentheses,
      listings, no missing-glyph boxes) — not judged from `pdftotext`
- [ ] Claim-changing ambiguities were asked, not guessed; the rest are
      reported. Hedge/number sentences got a back-translation spot-check
      when `references/review.md` was used.

**Delivery** — final PDF at `/home/$USER/Documents/books/<slug>.pdf`, plus
`<slug>.txt` for copy-friendly text. Chat is a short pointer with the path,
page count, engine, copy hint (not Chrome’s built-in viewer), and queued
questions.
