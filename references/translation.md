# Paragraph translation and verification

## Translator

Read a complete paragraph and relevant adjacent text before drafting.
Identify actors, actions, evidence, exceptions, dependencies and the scope
of each qualifier. Decide which words are labels and which describe actions.
Reconstruct the argument in Persian. Combine or divide sentences when the
meaning, emphasis and reference structure survive. Keep examples, warnings,
captions, footnotes, cross-references and negative findings.

## Persian editor

Set aside the English. Read the paragraph with the preceding and following
sentences. Apply [persian-style.md](persian-style.md). Revise awkward spans,
then read the whole passage again. Use [examples.md](examples.md) to
calibrate difficult passages. Preserve intentional repetition of terms.
For tracked sections record fluency as `ok` or `revised`.

## Scientific reviewer

Map the revised claims back to the original, including statements moved
between sentences. Check agency, quantities, units, sample sizes, bounds,
causality, exceptions, polarity, and relative versus absolute change.
Read conditions in both directions. Recheck every edited claim.
Use separate passes when working alone. When authorized and available,
use an independent reviewer for substantial or disputed passages.

| Source | Reading to preserve |
| --- | --- |
| may / might | ممکن است for uncertainty, permission when normative |
| not necessarily / unlikely | لزوماً … نیست / بعید است |
| associated with | با … ارتباط دارد. Preserve the distinction from causation. |
| significant | از نظر آماری معنادار only for statistical significance, otherwise e.g. قابل‌توجه |
| at least / at most | دست‌کم / حداکثر. Distinguish inclusive and exclusive bounds. |
| P only if Q | تنها در صورتی P که Q. Q is necessary for P. |
| P unless Q | اگر Q برقرار نباشد، P. Do not infer the converse. |
| failed to demonstrate | نتوانست نشان دهد. An effect may still exist. |

In a normative specification follow its stated definitions. Retain the
literal markers next to the first explanation or throughout when required
by the source. MUST / REQUIRED → باید / الزامی است, MUST NOT → نباید,
SHOULD → توصیه می‌شود, SHOULD NOT → توصیه می‌شود … نشود,
MAY → مجاز است, OPTIONAL → اختیاری است. Preserve exceptions and distinguish
permissions from capabilities. In ordinary prose use the contextual reading.

## Paired check for documents

Before delivery prepare parallel UTF-8 plain-text or Markdown projections
of the requested source and the actual translation. Use identical stable
`@@ section-id` lines for each paragraph group, table or section based on the
source inventory. Keep markers out of deliverables. Preserve math delimiters,
inline code, fenced blocks, reference numbers, URLs and unit spelling.
Exclude markup, generated folios and duplicated print URLs. Compare the
delivered content with these projections again after rendering.

```bash
python3 "$skill/scripts/check-fidelity.py" source.txt translation.txt --terms terms.tsv
```

Omit `--terms` if unavailable. Add `--source-exact` for exact forms without
ledger metadata. Exit 1 indicates candidates for review, 2 invalid input.
Resolve each difference against the source, then repeat after corrections.
The comparison uses token counts per section, common units, delimiters and
identifier patterns. For missing terms in exact mode it needs the retained
forms in the ledger. Manually check reassigned numbers, unsupported math,
tables, translated references, semantic changes, unmarked omissions and
acceptable repetitions. Use [quality-review.md](quality-review.md) for
assessment. A clean comparison alone cannot establish equivalence.
