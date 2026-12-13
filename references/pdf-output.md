# Printable PDF output

Cursor chat is **not** the RTL surface. Do not spend effort right-aligning
the conversation. The deliverable is a printable PDF with maximum bidi
precision.

Read this file whenever the output is a paper, article, book, or the user
asks for PDF / چاپ.

## Destination (locked)

```text
/home/$USER/Documents/books/<slug>.pdf
```

That is `$HOME/Documents/books`; create it if needed. `<slug>` is a
filesystem-safe stem from the source title (`attention-is-all-you-need`).
Re-running the same document overwrites the same slug; a different work gets
a different slug. Never leave the only copy in the workspace or `/tmp`.
Working files live in the tree described in `source-ingest.md`.

## Preflight

Run this **first**, before choosing an approach:

```bash
scripts/preflight.sh
```

It reports which engines and fonts actually exist and prints the install
command for what is missing. Do not plan a XeLaTeX build on a machine
without XeLaTeX and then discover it at compile time — decide up front, and
tell the user which engine will be used and what that costs.

## Engine order

| Priority | Engine | When |
| --- | --- | --- |
| 1 | XeLaTeX + `xepersian` | best Persian print RTL; preferred when TeX exists |
| 2 | Headless Chromium print of the RTL HTML | no TeX; display RTL is correct; `--allow-visual-order` needed if XeLaTeX is also installed |
| 3 | WeasyPrint on the same HTML | no TeX and no Chrome; same `--allow-visual-order` rule |

Do not use pdfLaTeX. Do not use pandoc's default PDF engine without
`xepersian` / `bidi`. Do not ship a Chromium/WeasyPrint PDF when XeLaTeX
is installed — `--verify` will refuse it unless `--allow-visual-order`.
CSS `dir="rtl"`, tagged-PDF flags, and `unicode-bidi` do not change how
Chrome's built-in viewer copies text.

Debian/Ubuntu install for the preferred path:

```bash
sudo apt install texlive-xetex texlive-lang-arabic texlive-fonts-recommended
```

If nothing can produce a PDF, say so, list what to install, and still write
the `.tex` and figures so the user can compile later.

## XeLaTeX + xepersian

Start from `assets/rtl-document.tex`. Load `graphicx`, `hyperref`, and
`geometry` **before** `xepersian`. The template resolves fonts itself with
`\IfFontExistsTF`, so there is nothing to hand-edit — but confirm the chosen
face covers Persian:

```bash
fc-list :lang=fa family | sort -u
```

Prefer Vazirmatn, then Shabnam, Sahel, Amiri, DejaVu Sans. Latin serif for
`\setlatintextfont` (isolates). Digit font is the **Persian** text face:
xepersian 25+ requires U+06F0 in `\setdigitfont`, which TeX Gyre Termes
and other Latin serifs lack. Western digits still come from `\lr{…}` /
`\en{…}` (latin text font). Never `\setdigitfont` to a Latin-only face.

### Bidi mapping

| Role | xepersian |
| --- | --- |
| Persian prose | default (RTL) |
| English term, acronym, citation, URL, number | `\lr{…}` / `\en{…}` |
| Code listing | `\begin{latin}…\end{latin}` around `Verbatim` |
| Inline code | `\lr{\texttt{…}}` |
| Math | math mode (LTR) |
| Bibliography | `latin` environment, source language |
| Figure | `\includegraphics` inside `LTR`, Persian caption with `\en` on terms; flatten PNG alpha first |

Numbers inside Persian sentences get `\lr{3}` / `\lr{3.14}`. The wrap is
what keeps digits Western; `\setdigitfont` only has to satisfy xepersian
(U+06F0). Verify once per document with the digit smoke test below rather
than trusting the font setting.

Two traps the template already handles, worth knowing why:

- `\lr` inside `\section` or `\caption` reaches `hyperref` bookmarks and
  breaks them. The template disables it there with
  `\pdfstringdefDisableCommands`. The checker warns if that guard is
  missing.
- A table that runs past one page needs `longtable`, not a hand-split
  `tabular`. Port lists and requirement matrices always hit this.
- `\includegraphics` in an RTL context is painted black or mirrored by
  `xepersian` unless it sits in `LTR` (or `latin`). The template's figure
  example wraps it. Flatten PNG alpha with `scripts/prepare-figures.py`
  before compiling — leftover transparency composites onto black.

## HTML engines: measured behaviour

The HTML path is not a poor relation — on a machine without TeX it is the
path — but it has one hard limit worth knowing before writing a 174-page
document. WeasyPrint 69 does not implement `unicode-bidi: isolate` and says
so on every run:

```text
WARNING: Ignored `unicode-bidi: isolate`, property not supported yet.
```

What that means in practice, measured on rendered output rather than assumed:

- A `dir="ltr"` **attribute** still creates a bidi embedding, and that is
  what actually places English runs correctly. Keep the attribute on every
  isolate; keep the CSS property too, for Chromium and browsers.
- Ordinary cases — `Adam (Kingma & Ba, 2015)`, a trailing `RMSE` before the
  sentence period, `STARTED -> LOCKED_IN` inside one span — render
  correctly even without the property, because the base direction plus the
  Unicode algorithm resolve them.
- The case that genuinely breaks is a cluster split across two spans:
  `<span dir="ltr">OP_IF</span>/<span dir="ltr">OP_NOTIF</span>` renders as
  `OP_NOTIF/OP_IF`. One span around `OP_IF/OP_NOTIF` renders correctly.

So on the HTML path the whole-cluster rule in `rtl-bidi.md` is not a style
preference, it is the difference between right and wrong output. The
checker's `split-isolate` rule exists for this, and Chromium is preferred
over WeasyPrint when both are present.

**Copy-paste is a viewer property, not only an engine property.** Chromium
`--print-to-pdf`, WeasyPrint, and XeLaTeX + xepersian all draw Persian
glyphs in visual order on the page. Poppler-based tools (Evince,
`pdftotext` without `-raw`) and Adobe Reader usually reconstruct
logical reading order on copy. Chrome and Edge built-in PDF viewers
often paste visual/reversed Persian — including mixed lines with English
isolates — from **both** HTML and XeLaTeX PDFs. Selecting a line in those
viewers can also advance left-to-right.

`scripts/check-pdf-text-order.py` compares Persian phrases from the print
source with `pdftotext -raw` (content-stream order). `--verify` fails a
visual-order HTML PDF when XeLaTeX is installed — rebuild from the
`.tex` (or pass `--allow-visual-order` for a draft). Every successful
`build-pdf.sh` also writes
`/home/$USER/Documents/books/<slug>.txt` via `pdftotext` + NFKC so the
user has a logical-order copy without fighting the viewer. Tell the user
which viewer to use when they report reversed paste.

Surface WeasyPrint's warnings instead of discarding them; `build-pdf.sh`
keeps them.

## HTML font

The template names Vazirmatn. A family name is not enough — without the font
the PDF shows missing-glyph boxes.

1. `fc-list :lang=fa family | head`
2. If no `fa` face is installed: `scripts/fetch-vazirmatn.sh path/to/fonts`
   next to the HTML. Regular and Bold only. Never the `UI-FD` /
   Farsi-digits cut, which draws `۳٫۱۴` and violates the Western-digit
   lock.
3. Keep the template's `@font-face` `url("fonts/Vazirmatn-Regular.ttf")` so
   both engines embed the files. Relative URLs resolve from the HTML
   directory; `build-pdf.sh` `cd`s there.
4. Latin fallback for `pre`/`code`: DejaVu Sans Mono or Liberation Mono.

## Typography roles and visible links

Match the source's hierarchy of roles, not its proprietary font files.
Use Vazirmatn for Persian body copy; set headings apart by size and weight,
captions or callouts by a modest size/style change, and code in a visibly
boxed LTR monospaced block. The HTML and TeX starter templates demonstrate
these roles. Do not render every element as undifferentiated body text.

Keep descriptive links clickable and print the destination beside them.
HTML:
`<a class="print-url" href="https://example.org">Example site</a>`.
XeLaTeX: `\href{https://example.org}{Example site}
(\url{https://example.org})`. Omit the repeated destination when the link
label itself is already the full URL. Long URLs must wrap cleanly without
breaking bidi isolation. In HTML, add `class="print-url"` to descriptive
external links so the template prints their target; in TeX, add the `\url`
beside the linked label.

## Chromium

```bash
scripts/build-pdf.sh path/to/translation.html <slug>
```

Manual equivalent, with the flag that matters — without a virtual-time
budget Chromium can print before webfonts finish loading:

```bash
mkdir -p /home/$USER/Documents/books
chromium --headless=new --no-pdf-header-footer \
  --virtual-time-budget=10000 \
  --run-all-compositor-stages-before-draw \
  --print-to-pdf="/home/$USER/Documents/books/<slug>.pdf" \
  "file://$(realpath translation.html)"
```

Try `chromium`, `chromium-browser`, `google-chrome`, `google-chrome-stable`.
A4 comes from the template's `@page`. Do **not** pass `--disable-gpu`:
headless Chrome then paints raster images as black rectangles.

## WeasyPrint

Needs Pango/Cairo (Debian: `libpango-1.0-0`, `libcairo2`, `python3-venv`).
Install the module in a venv, not with `--break-system-packages` and not
with sudo. Then put that venv on `PATH` so `build-pdf.sh` can see
`weasyprint`:

```bash
python3 -m venv /home/$USER/.venvs/weasyprint
/home/$USER/.venvs/weasyprint/bin/pip install weasyprint
export PATH="/home/$USER/.venvs/weasyprint/bin:$PATH"
```

It reads `@font-face` from disk, so it must run with the HTML file's
directory as cwd — the build script does this.

## Verify the artifact

A PDF that exists is not a PDF that is correct. `build-pdf.sh --verify`
runs all of this and **exits non-zero** if poppler tools are missing, the
page count cannot be read, no font is embedded, a raster file was not
written, or (when XeLaTeX is installed) an HTML-engine PDF is
visual-order without `--allow-visual-order`. First, last, and (when there
are more than two pages) a middle page are sampled. Do it every time. The
script will not copy the PDF to `$HOME/Documents/books` until lint, figure
check, compile, and this verification have succeeded. On success it also
writes `<slug>.txt` next to the PDF.

```bash
pdfinfo out.pdf | grep -E 'Pages|Page size'
pdffonts out.pdf | head                    # a real fa face, no fallback
pdftoppm -png -r 110 -f 1 -l 2 out.pdf /tmp/check-p
```

Then **look at the PNG**. Do not treat default `pdftotext` as visual
truth on an RTL PDF; it reorders. Use `pdftotext -raw` only to check
*extraction* order (`scripts/check-pdf-text-order.py`). What to look for
on the raster is in `review.md`. Figures must match
the **artwork** on the source page — a black rectangle is a failed extract
or unflattened alpha; a whole English book page (header, body, folio) is
a failed crop, not “the figure”.

Digit smoke test, once per document: put `3.14` in a Persian sentence, build,
rasterise, and confirm the glyphs are `3.14` and not `۳٫۱۴`.

## Page ranges and file size

The full build is the source of truth. A “pages 1–20” or “this chapter”
PDF is an extract of that file, not a second translation.

```bash
scripts/extract-pdf-pages.py doc.pdf /home/$USER/Documents/books/<slug>-1-20.pdf 1-20
```

Extract a **contiguous range in one call**. Looping `insert_pdf` (or
`pdfseparate` then a naive merge) one page at a time copies every shared
image and font onto every page. A WeasyPrint book that is 2 MB for 44
pages becomes 40 MB for 20 pages that way. The extract script uses one
range and then `garbage=4` / deflate. Ghostscript
`-dFirstPage` / `-dLastPage` is the same idea if PyMuPDF is missing.

Do not overwrite the full-book slug when the user asked for a slice;
use `<slug>-1-20.pdf` or `<slug>-chapter-01.pdf`.

## Chat after success

One short message: what was translated, the absolute PDF path, the page
count, the engine used, and any queued ambiguities. No chat RTL. Do not
paste the article body into chat.
