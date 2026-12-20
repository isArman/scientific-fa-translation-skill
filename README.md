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

## License

MIT. See [LICENSE](LICENSE). Vazirmatn, fetched by
`scripts/fetch-vazirmatn.sh`, is under the SIL Open Font License 1.1; keep
its licence beside the font files when shipping HTML.
