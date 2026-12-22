# Project continuity

Use one working directory per project. Read existing approved decisions
before drafting. Current explicit instructions take precedence. Keep private
working files out of the installation and the delivery folder.

## Optional project memory

Use [terminology.md](terminology.md) for `terms.tsv`. Reuse an existing
`style-profile.yaml` or create it for recurring preferences when useful.
For example:

```yaml
audience: "software engineers"
genre: "tutorial"
policy: "technical"
digits: "western"
voice: "formal direct address"
```

Read these fields as preferences. Apply the chosen policy to the ledger.
Keep source numbers and identifiers intact. Do not infer permanent preferences
from a single passage.

When approved passages recur, maintain `translation-memory.jsonl` in this
project. Use one JSON object per line, for example:

```json
{"source":"Restart the service.","target":"سرویس را دوباره راه‌اندازی کنید.","context":"general troubleshooting","policy":"balanced","approved":true}
```

Reuse only verified matches with the same sense, policy, domain and register.
Check nearby paragraphs, variables, numbers, negation and tense on every
reuse. Preserve existing entries, avoid duplicates and never mark unreviewed
drafts approved. Record corrections only after approval. Revisit dependent
sections if an approved term changes. Keep memory local to the project.

## Sections and resumption

Divide along logical boundaries. Track source range, section ID, draft
status, fluency, fidelity checks and open questions in `progress.md`.
Resume unfinished sections using the inventory and the last paragraph of the
previous section. Queue small uncertainties for one report. Resolve any
ambiguity that changes a claim before finalizing that passage.

For TeX, assemble chapters with literal `\input{parts/one}` or
`\include{parts/two}` paths relative to the main document directory.
Keep files inside that tree. For HTML concatenate the body fragments in
order. Lint the assembled document as chapters are added. Use a partial
manifest during drafting, and the complete manifest at delivery. The
checker expands nested literal TeX inputs and checks images and spelling
across the assembled source. Inspect macro-generated includes separately.

Translate the source contents and verify the printed entries and target
page numbers. Compare the entire requested range against the inventory,
including captions, notes, tables, links and repeated headers. For a full
book inspect each chapter's contact sheet and zoom complex pages. For a
source page range translate the corresponding content even when the target
pagination differs. Use [pdf-output.md](pdf-output.md) for target PDF slices.

## Whole article and chapter evaluation

Project all prose, headings, table rows, captions, notes and references into
paired text files with stable unique @@ section IDs. Use one paragraph or
claim per ID where feasible. Include enough context to resolve pronouns.
Record any excluded illustration or layout checks. Confirm the full inventory
against the original independently, since omissions on both sides are invisible.

Run check-fidelity.py over the two complete files with --summary and --terms
before and after editing. Review section counts, ordering, missing qualifiers,
swapped measurements and terminology losses. For a regression check make
separate copies, changing a number, dropping a qualifier and substituting
a locked term in different sections. Compare each against the original
warnings by section and reason. Count only new relevant warnings. Keep
clean and changed projections separate from publication files.
