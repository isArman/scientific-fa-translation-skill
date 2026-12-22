# Academic Persian style

Register, orthography, and document mechanics. Terminology is not decided
here — `terminology.md` owns the keep-English split, and bidi is
`rtl-bidi.md`.

## Register

Write formal, idiomatic فارسی معیار. Choose the verb that fits the subject
and the action. A test can «نشان دهد» a result, a method can «امکان … را
فراهم کند», and a process can «آغاز شود». A shorter verb can change the
meaning. Avoid bureaucratic padding and spoken reductions.

### Readability pass

- Reconstruct the claim in Persian from who did what, under which
  conditions, and with what degree of certainty. Put the main subject
  close to its verb. Turn stacked nouns into clauses where this helps.
- Move long asides to a separate sentence when they obscure the main
  action. Keep a condition with its consequence. If several claims share
  a condition or hedge, preserve its scope across the split.
- Read adjacent sentences together. Name the referent when «آن»، «این»
  or an omitted subject could point to two things. Use transitions only
  for relations supported by the source. Keep a short connected sentence
  intact when splitting would make the paragraph choppy.
- Listen for repeated sentence endings across a paragraph. For example,
  after «بررسی کردیم که آیا … یا خیر»، a later uncertainty can often read
  «هنوز روشن نیست که آیا …». Keep the uncertainty explicit. Retain repeated
  terms when synonyms would blur a distinction such as صحت versus دقت.
- Read mixed-language phrases with the real terms visible. Keep names and
  locked terms intact. Build a Persian sentence around them and avoid
  attaching ی or ezafe to Latin text. For plurals follow terminology.md.
- Use [fluency examples](examples.md) when a sentence still sounds
  translated. Check the result against the source after rewriting.

### Genre → tone

| Genre | Tone |
| --- | --- |
| `tutorial` | Short clauses and direct address when the source addresses the reader |
| `reference` | Same plain verbs; fewer soft connectors; tighter, definition-like sentences |
| `paper` | State findings precisely and keep uncertainty attached to the relevant claim |

### Persian syntax and editing

- Put را after the complete definite object and before a following relative
  clause where appropriate. «داده‌هایی را که گردآوری کردیم، بررسی کردیم.»
  Avoid separating the object from را with a long aside.
- Match agreement to meaning. Use plural agreement for multiple people.
  For inanimate groups select natural collective or individual agreement
  and keep the referent clear. Repeat a noun if a pronoun has two readings.
- Use «خانهٔ»، «نتیجهٔ» and «داده‌های» consistently. Write «به‌کارگیری»،
  «بررسی می‌شود»، «دقیق‌تر» with appropriate half-spaces. Keep independent
  words separate. Avoid doubled plurals and needless plural markers after numerals.
- Use Persian punctuation outside Latin runs, no space before a comma or
  full stop and one after it. Preserve punctuation inside code and formulas.
- Choose verbs by meaning. «امکان … را فراهم می‌کند» can express capability,
  «نشان می‌دهد» a finding, and «برمی‌گرداند» a return value. Use «تنظیم کنید»
  for an ordinary instruction and keep literal command names unchanged.

| Heavy wording | Possible edit in context |
| --- | --- |
| مورد استفاده قرار می‌گیرد | استفاده می‌شود |
| این امکان را فراهم می‌آورد که | امکان … را فراهم می‌کند |
| به منظور انجام | برای انجام |
| از طریق استفاده از | با استفاده از |
| اقدام به بررسی می‌کند | بررسی می‌کند |
| دارای قابلیت … است | می‌تواند … |
| در صورت عدم وجود | اگر … وجود نداشته باشد |
| لازم به ذکر است که | Omit only if it adds no emphasis or information. |

### Voice and agency

Preserve first person and impersonal statements. «آموزش دادیم» and
«آموزش داده شد» convey different information about the actor. Recast
passive chains only when the source identifies who acted. Preserve
negation, limitations and exceptions even when they complicate the prose.

## Orthography

- Encoding UTF-8.
- Persian letters: `ک` not `ك`, `ی` not `ي`. Normalise Arabic forms that
  appear in a draft.
- نیم‌فاصله (U+200C) where Persian orthography requires it: `می‌شود`,
  `می‌توان`, `نمی‌کند`, `شده‌اند`, plural `داده‌ها`, and standard
  adjectival compounds.
- Punctuation `،` `؛` `؟` `!` `«»`. Not Latin `,` `;` `?` `"` in Persian
  prose. `…` sparingly.
- Scientific numbers stay Western: `3.14`, `2e-5`, `95%`. Never `۳٫۱۴`.
- Decimal point stays `.`; Persian `٫` is not used.
- SI units stay SI (`km`, `ms`, `°C`). Do not convert unit systems.

`scripts/check-fa.py` fails the build on the letters, ZWNJ verbs and
plurals, Latin comma/semicolon/question mark, Eastern digits, and Arabic
decimal separators in this section. Register fluency is a model
judgement. Use `quality-review.md` for the editorial checks.

## Dates and numerals

- Dates stay in the source calendar and format: `2026-08-09` remains
  `2026-08-09`, isolated as one LTR run. Do not convert to Jalali unless
  the user asks; if they do, add the Gregorian in parentheses inside the
  same isolate on first mention.
- Version strings, RFC numbers, and port numbers are identifiers, not
  quantities. Never reformat them.
- Ranges keep the source dash and are one isolate: `2017–2024`,
  `300-400`.
- Percentages keep the Latin sign: `55%`.

## Cross-references and labels

| Source | Persian |
| --- | --- |
| Figure 3 | شکل 3 |
| Table 2 | جدول 2 |
| Equation (4) | معادله (4) |
| Section 3.2 | بخش 3.2 |
| Appendix A | پیوست A |
| Contents | فهرست مطالب |
| Theorem / Lemma / Proof | قضیه / لم / اثبات |

Do not localise the numeral, and keep it in an LTR isolate. Prefer real
`\ref` / `\label` over typed numbers when the translation renumbers
anything; a hand-typed number silently rots.

## Headings

Translate descriptive headings and captions. Preserve names and official
labels per `terminology.md`. Use `glossary.md` for recurring structural labels.

## Figures

The translation must *show* the same figures the source shows.

- Copy or crop the original artwork (PNG, JPEG, SVG, a **clip** of the
  PDF page). Point `\includegraphics` or `img src` at those files. Do not
  redraw, screenshot-replace, or generate a substitute.
- A full `pdftoppm` of the source page is not a figure. It contains
  English headers, body, captions, and page numbers. Crop with
  `scripts/crop-source-figures.py` to the diagram, screenshot, or photo.
  Cover: illustration only. Author: headshot only.
- Run `scripts/prepare-figures.py figures/artwork --check` after ingest.
  Flatten PNG alpha onto white. If a file is a near-black dump, compare it
  with a `pdftoppm` of the source page; invert only when that page is
  light (`--invert-dark`).
- HTML: `dir="ltr"` on every `<img>`, and center it (`margin-inline:
  auto` — the HTML template does this). `dir="ltr"` plus `display:block`
  without auto margins hugs the physical left of an RTL page. XeLaTeX:
  `\includegraphics` inside `LTR`. The checker fails without `dir="ltr"` /
  `LTR`, and on `srcpage-N` / `page-N` filenames.
- Keep document order, subfigure layout (`a`/`b`/`c`), and the artwork's
  aspect ratio. Crop away page chrome; do not crop away labels that belong
  to the figure.
- Never mirror or rotate for RTL.
- Text baked into the image stays as in the source. Do not edit pixels to
  Persianise axis labels or legends.
- Translate the caption and the prose that refers to the figure. Do not
  put a Persian period immediately after an English isolate at the end of
  a caption — it jumps to the left. End the caption on a Persian word, or
  omit that period.
- `alt` may be a short Persian description; it must not replace the image.
- If a file is missing or unreadable, leave a visible comment at that spot
  and tell the user. Do not invent a figure. The checker fails on an
  `\includegraphics` target that is not on disk.

## Tables

- Persian prose cells are RTL; numeric cells are LTR and left-aligned.
- Do not reverse column order unless the user asks.
- A table that runs past one page needs `longtable` with a repeated
  header, not a manually split table. Real documents (port lists,
  requirement matrices) hit this constantly.
- Preserve official labels within translated captions.

## Footnotes, quotes, and links

- Footnote markers follow the Persian text direction; the note body
  follows its own content. An English-only note stays in a `latin`
  environment.
- Quote Persian prose with `«»`. An English title inside Persian prose
  keeps its own quoting from the source and sits in one isolate.
- URLs are isolates and must be allowed to break, or they overflow the
  page silently: `\url` plus `xurl` in TeX, `overflow-wrap: break-word` in
  CSS. Note `word-break: break-word` is not a valid CSS value and
  WeasyPrint drops it.
- A long URL broken mid-string inside a Persian paragraph is legible but
  reads badly — the `https://` fragment ends up alone at the far end of
  the previous line. Prefer giving a long URL its own block-level line, a
  footnote, or the bibliography, rather than burying it in running RTL
  prose.

## Citations

Keep citation keys in source form, isolated as LTR: `(Smith et al., 2021)`,
`[12]`, DOI links. Do not translate `et al.`, and do not convert Harvard to
Vancouver or the reverse.

Bibliography entries are not translated: authors, titles, journals, years,
publishers, DOIs, URLs.

## Ambiguity

If a pronoun, the scope of a negation, or a technical reading would change
the science, stop and ask. Do not pick the more fluent reading.

For a document long enough that stopping forty times is impractical, use
the queue in `long-documents.md`: a claim-changing ambiguity blocks, and
everything else is recorded and reported once at the end.

If the source is truncated, OCR-garbled, or a formula is unreadable, leave a
comment at that spot and tell the user. Do not invent the missing science.


## Editing results and comparisons

Read the Persian without the source. Underline the two objects being
compared mentally. Make them parallel (mean with mean, rate with rate).
Prefer «دقت گروه نخست به‌طور معناداری کمتر بود» over
«گروه نخست دقتی به‌طور معنادار کمتر داشت». Retain the statistical
qualifier. Keep the estimate beside its label, especially in RTL lists.

For a long guarded comparison, try «به نظر می‌رسد کاهش مرگ‌ومیر در گروه
نخست بیشتر بوده باشد». If you split it, read each sentence alone and
restore any lost hedge. Replace bureaucratic padding when the actor,
modality and tense survive. For instance «این امکان را به ما می‌دهد که
بتوانیم» often reduces to «می‌توانیم». A style match is an invitation
to read the sentence, never an automatic substitution. Reconcile edited
claims with the source after the fluency pass.
