# scientific-fa-translation-skill

Translate scientific English into Persian or review an existing translation.
See [SKILL.md](SKILL.md) for inline, editable document, publication and
review workflows. Publication delivers a PDF and copy-friendly TXT.
Use `--output-dir DIR` to select the destination. The standalone builder
defaults to `$HOME/Documents/books`.

## Translation and checks

Select a [terminology policy](references/terminology.md) independently
of genre. Use the [translation workflow](references/translation.md)
for paired source checks and the [review rubric](references/quality-review.md)
for editorial assessment. [Long documents](references/long-documents.md)
covers project-local preferences and approved translation memory.

Run `bash tests/run.sh` to exercise the lint, fidelity, extraction and
available rendering paths. Use `bash scripts/preflight.sh` to inspect
the local PDF toolchain.

## Try the claim comparison

Follow the [claim protocol](references/claims.md) for extraction and review.
From the repository root, the first example should exit 0. The second should
report a change from possible to certain and exit 1.

```bash
d=examples/claims
python3 scripts/check-fidelity.py "$d/source.txt" "$d/fa.txt" --claims "$d/source.jsonl" "$d/fa.jsonl"
python3 scripts/check-fidelity.py "$d/source.txt" "$d/changed.txt" --claims "$d/source.jsonl" "$d/changed.jsonl"
```

The [100 contrast pairs](tests/fixtures/claims.tsv) include 88 controlled
template variations. Use them for regression and reviewer calibration.
They are not an independent estimate of translation accuracy.

## License

MIT. See [LICENSE](LICENSE). Vazirmatn, fetched by
`scripts/fetch-vazirmatn.sh`, is under the SIL Open Font License 1.1; keep
its licence beside the font files when shipping HTML.

## Source-free Persian review

Run these commands from the repository root. The first command accepts
one Persian projection only. Save it before opening source annotations.

```bash
python3 scripts/review-persian.py examples/claims/fa.txt > /tmp/persian-review.json
python3 scripts/check-fidelity.py examples/claims/source.txt examples/claims/fa.txt --persian-review /tmp/persian-review.json
```

The optional file checks freshness. Text comparison also runs without
JSON. It flags opposing explicit cues for significance, detection,
certainty, direction, comparisons and causality, plus selected group or
hour-to-percentage swaps. It skips mixed or absent cues. Align short
sections to reduce confusion between subjects. These are review prompts,
not proof of semantic equivalence. Style suggestions never change text.

## Independent model review

For complete article and chapter checks use [aligned projections](references/long-documents.md).
Use [term locks](references/terminology.md) to check approved technical forms.
The checker flags selected missing qualifiers at section level. Shared Latin
labels or locked equivalents with one quantity per clause can identify swaps.
Matching counts alone cannot resolve scope or detect all omissions.

```bash
python3 scripts/check-fidelity.py en.txt fa.txt --terms terms.tsv --summary --export-review requests.jsonl
# After a fresh reviewer returns answers.jsonl for every request
python3 scripts/check-fidelity.py en.txt fa.txt --terms terms.tsv --verdicts answers.jsonl --hybrid-report review.json

# Alternatively, run both checks in one pass with a local adapter
python3 scripts/check-fidelity.py en.txt fa.txt --hybrid-report local.json --judge-adapter /path/to/local-model-adapter
```

Export is optional. Give requests.jsonl to a separate language model for
offline review, or run the final command directly using a trusted local
adapter. Put --judge-adapter last. The default timeout is 120 seconds per
section, adjustable with --judge-timeout. For reusable raw verdicts use
`python3 scripts/judge-review.py en.txt fa.txt answers.jsonl --adapter /path/to/local-model-adapter`.
 Each invocation receives one JSON line on stdin (task, id, english,
persian) and must write one JSON line on stdout. Use a fresh context and
no file or tool access. No model is bundled. The adapter runs as your user.
Only use a service authorized to receive the document.

Return `{"id":"<input id>","issues":[]}` for faithful passages, or include
objects such as `{"quote":"may","reason":"Possibility became certainty"}`.
Each quote must occur literally in one of the two texts. Reuse verdicts
only for the identical projections. Choose new output paths. Exit 1 indicates
findings and 2 an input or execution error. Exporting requests alone does
not constitute a model review.


A hybrid report requires matching sections and validated independent
verdicts. It records each section once as checks_only, judge_only, both
or clear and preserves separate evidence. Inspect document_checks for
cross-section problems. The exit status reflects the union of findings.
Without a reviewer the original standalone checker remains available.
