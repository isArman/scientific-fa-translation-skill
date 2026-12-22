# Scientific claim protocol

## 1. Extract before translating

Work on the aligned text projections described in [translation.md](translation.md).
Read the full context, including headings, table headers, captions and notes.
Record each testable assertion, reported result, restriction and exception.
Separate outcomes, groups and time points. Reuse an excerpt for multiple
assertions if necessary. Track coverage paragraph by paragraph, including
qualitative or negative findings. Skip purely structural matter.

For files use two UTF-8 JSONL working files, one object per claim. Keep
them in the job workspace and deliver them only on request. For quick
translation use the same reasoning in memory. For Persian-only review
assess internal consistency and mark source fidelity as unassessed.

All fields are trimmed nonempty strings. Use the same canonical concepts
in both languages, preserving precision. See [a source record](../examples/claims/source.jsonl).

| Required field | Meaning |
| --- | --- |
| id | Unique stable claim ID across the document |
| section | Exact section name following @@ or (body) for unmarked text |
| quote | Verbatim excerpt from that section supporting the claim |
| subject | Entity, population or group |
| metric | Outcome or predicate being asserted |
| polarity | positive, negative or unclear. Negation is separate from direction |

Include every applicable qualifier. Use value and unit for the exact
quantity and scale, direction for increase or decrease, comparator for
bounds or reference groups, baseline for change by versus change to,
time for measurement window, scope for quantifiers, condition for
necessary or sufficient conditions, certainty for modality, causality
for association versus cause and evidence for observation versus prediction.
Use unclear for unresolved meaning. Omit inapplicable fields. Avoid inferring
missing values or converting units. Agree on labels for equivalent concepts
without forcing different claims into the same category.

## 2. Translate

Use the source records as a coverage checklist. Preserve each relation and
the scope of qualifiers while writing natural Persian. Keep record IDs and
editorial notes out of the translated prose.

## 3. Edit

Read the Persian alone. Improve flow, terminology and references across
sentences. Update the target projection from the edited version.

## 4. Reconstruct and reconcile

Extract the target records from Persian without looking at source values.
Then align by the assertion's role in context, even when sentences move.
Assign the original IDs after alignment. Leave omissions absent and give
additions new IDs. When combining chapters, keep IDs unique. In a review
use only the requested sections. Check coverage on both sides manually.

Append `--claims source.jsonl fa.jsonl` to the paired fidelity command,
retaining terminology flags. See the [worked example](../README.md).
For a claim-free side use the ordinary text check and explicitly report
unmatched claims on the other side. Never invent placeholder assertions.

The agent extracts meaning. The script validates quote presence and compares
records literally by ID. It cannot verify that an excerpt entails a record
or find claims omitted from both files. Inspect every difference against
both passages. Correct translation errors, regenerate affected target records
and rerun. Correct annotation mistakes only with textual evidence. For
review-only jobs report findings without editing the translation.
Exit 0 means no detected difference, 1 needs review, 2 means invalid input.
Resolve unclear readings or report uncertainty using the
[review rubric](quality-review.md). Withhold approval for critical errors.
