# Paragraph translation and verification

## Source analysis

Follow [the claim protocol](claims.md) before drafting. Keep the original
records fixed while translating and editing.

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

Extract the Persian records from the final prose before consulting the source
records. Align and compare them using [the claim protocol](claims.md).
Map the revised claims back to the original, including statements moved
between sentences. Check agency, quantities, units, sample sizes, bounds,
causality, exceptions, polarity, and relative versus absolute change.
For each claim, pair the population or group with the outcome, value,
unit, baseline and time point. Compare direction, negation, strength of
evidence and necessary versus sufficient conditions separately. In dense
results, align one claim per matching `@@` section in the working copies.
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
forms in the ledger. The checker also flags possible swaps across
control, treatment, intervention, placebo and lettered groups (A–Z).
It compares clauses with one recognized group and one quantity, in either
order, when group counts and the pool of values match across texts.
Repeated measures, implicit labels and “respectively” need manual review.
Manually check reassigned numbers, unsupported math,
tables, translated references, semantic changes, unmarked omissions and
acceptable repetitions. Use [quality-review.md](quality-review.md) for
assessment. A clean comparison alone cannot establish equivalence.

## Claim calibration

Use [the paired examples](../tests/fixtures/claims.tsv) to evaluate review
decisions. Present each source with each candidate separately, hiding the
risk and verdict. Record whether the reviewer accepts the valid paraphrase
and identifies the changed claim in the rejected candidate. Report false
alarms and missed errors separately by risk. The regression suite checks
all accepted examples for false alarms and requires detection of the group swaps.
Selected opposing cues are also tested. Review every contrast for meaning,
including cues omitted by one side and changes of subject or scope.
