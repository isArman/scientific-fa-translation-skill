# scientific-fa-translation-skill

Translate scientific English into Persian or review an existing translation.
See [SKILL.md](SKILL.md) for inline, editable document, publication and
review workflows. Publication delivers a PDF and copy-friendly TXT.
Use `--output-dir DIR` to select the destination. The standalone builder
defaults to `$HOME/Documents/books`.

**Terminology.** Named artifacts, acronyms, formulas, the subjects'
lexicon at every level, and — at `system-docs` — those jobs' field terms
and their operation verbs stay English in an LTR isolate. Generic
document chrome, narrative verbs, and conceptual explanation are Persian.
The ordered decision procedure is
[`references/terminology.md`](references/terminology.md); house lists
are in `glossary.md`. Nothing restates the policy, so there is one place
to change it.

**Enforcement.** `scripts/check-fa.py --level <level> --terms terms.tsv
--manifest manifest.txt --strict` fails the build on the mechanical
rules (orthography, calques, half-translations, English `-s` plurals by
default,
split isolates, un-isolated Latin and number clusters, listing
direction, missing images, figure direction, full-page rasters,
terminology drift). `--strict` requires the terms ledger and the figure
manifest. For user-requested source-exact forms, add
`# english_forms: preserve-source` to `terms.tsv`; only plural and
singular/plural drift checks are relaxed, and capitalization-only variants
are accepted. The checklist in `SKILL.md` is for human-judged quality.
`tests/run.sh` keeps the checker honest.

```bash
scripts/preflight.sh
scripts/check-fa.py doc.tex --terms terms.tsv --manifest manifest.txt --strict
scripts/build-pdf.sh doc.tex my-slug --output-dir ./outputs --verify
bash tests/run.sh
```

## Layout

```text
SKILL.md
assets/rtl-document.tex        assets/rtl-document.html
references/terminology.md      policy: keep English vs write Persian
references/glossary.md         house lists
references/term-pairs.tsv      forbidden calques, machine-readable
references/scientific-style.md register, orthography, mechanics
references/rtl-bidi.md         isolation rules
references/pdf-output.md       engines, fonts, verification
references/source-ingest.md    fetching and extracting the source
references/long-documents.md   sectioning, resume, ambiguity queue
references/ensemble.md         accuracy and fluency passes
references/fluency-gold.md     gold paragraphs for Canonical manner
references/review.md           reviewing a finished translation
scripts/preflight.sh           what this machine can build
scripts/check-fa.py            mechanical checker
scripts/check-pdf-text-order.py  content-stream order (pdftotext -raw)
scripts/write-copy-txt.py        logical .txt sidecar (pdftotext + NFKC)
scripts/prepare-figures.py     flatten alpha; catch pdfimages negatives
scripts/crop-source-figures.py crop artwork; never embed a full source page
scripts/extract-pdf-pages.py   page-range PDF without duplicating XObjects
scripts/build-pdf.sh           lint, compile, verify, .txt sidecar
scripts/fetch-vazirmatn.sh     font for the HTML path
tests/                         checker regression tests
```

## License

MIT. See [LICENSE](LICENSE). Vazirmatn, fetched by
`scripts/fetch-vazirmatn.sh`, is under the SIL Open Font License 1.1; keep
its licence beside the font files when shipping HTML.
