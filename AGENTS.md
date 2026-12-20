# Scientific Persian translation

Use SKILL.md for scientific Persian translation and review requests.

## Working on the skill itself

- The terminology policy has one owner: `references/terminology.md`.
  Lists live in `glossary.md`; forbidden Persian calques live in
  `references/term-pairs.tsv`. Infer a document's **jobs** and
  **subjects** from the source (counts are not fixed); announce
  **genre**; lock concept-oriented `terms.tsv`. Do not add a domain
  pack. Do not restate the policy in a second file.
- A new rule that a machine could check belongs in `scripts/check-fa.py`
  with a fixture in `tests/fixtures/`, not only in prose. Run
  `bash tests/run.sh` after touching the checker or a fixture. Pass
  `--level journal` when the fixture is a paper, not a sysadmin guide.
- Keep `SKILL.md` short. It is loaded in full whenever the skill
  triggers; detail belongs in `references/`. Review passes live in
  `references/ensemble.md`.
- Run `bash tests/run.sh` for regression checks and `bash scripts/preflight.sh`
  for local rendering capabilities. See SKILL.md for build arguments.
