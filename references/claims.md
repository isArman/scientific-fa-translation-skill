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

### Persian-only review

For document, publication and paired review work, use a separate process
before alignment. Give it only the Persian projection. Keep the output
outside the deliverable. Use one assertion per section when practical.

```bash
python3 "$skill/scripts/review-persian.py" fa.txt > persian-review.json
```

Check style suggestions against [the editorial pass](persian-style.md).
For translation jobs regenerate the projection and evidence after edits.
For review-only work report issues without changing the text.
The file records the section digest, matching Persian phrases, group
assignments, timed rates and editorial cues. No source records enter this
step. Keep this evidence separate from the model's full claim reconstruction.

For an authorized independent language review, provide a fresh reviewer
only the Persian projection and field definitions. Ask for local IDs,
quotes, subjects, outcomes and qualifiers including uncertainty, without
the source, prior discussion, expected answers or terminology decisions
that reveal the findings. Save that response before alignment. Preserve
the original records and remap IDs on a copy. If only one model context
is available label its pass self-review, even if the script ran separately.
Never infer independent semantic confirmation from a matching digest.

## 4. Reconstruct and reconcile

Extract the target records from Persian without looking at source values.
Then align by the assertion's role in context, even when sentences move.
Assign the original IDs after alignment. Leave omissions absent and give
additions new IDs. When combining chapters, keep IDs unique. In a review
use only the requested sections. Check coverage on both sides manually.

Append `--persian-review persian-review.json --claims source.jsonl fa.jsonl` to the paired fidelity command,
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

## Independent language model

1. Freeze the final projections after editing. Use a short self-contained
   passage per ID. Resolve missing sections before combined review. Keep
   the terminology, claim and Persian-only options on the final check.
2. Follow the [combined commands](../README.md#independent-model-review).
   Use an authorized fresh-context reviewer or a local model adapter.
   Send only the exported task, opaque ID and paired text. Withhold scores,
   script findings, earlier drafts, version names and expected defects.
   For comparison studies keep variants of a passage in separate contexts.
3. Require a grounded verdict for every aligned unit. Do not select only
   units with warnings. Missing or invalid responses mean incomplete review.
   Never generate an empty verdict to stand in for an unavailable reviewer.
4. Open the hybrid report. Inspect both, judge_only and checks_only units
   against the original and inspect document_checks separately. Both means
   both channels flagged the section, possibly for different reasons.
   A clear verdict never cancels a script warning. Use the
   [rubric](quality-review.md) to classify confirmed issues and collapse
   duplicate findings about the same error.
5. For translation jobs correct confirmed errors and repeat the checks on
   the edited projections with fresh verdicts for changed passages. For
   review-only jobs report corrections without editing. Record reviewer
   type, coverage, unresolved findings and any unavailable checks.
