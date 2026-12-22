# Terminology by meaning

Infer domain, audience and genre silently. Follow explicit user choices,
then approved project decisions for this sense, then the policy below.
Choose vocabulary independently of genre. A textbook and an API tutorial
can use the same terminology with different sentence structure.

| Policy | Decision |
| --- | --- |
| `technical` (default) | Keep specialist terms in English. Use natural Persian verbs, descriptions and familiar concepts such as حافظه، دسترسی and پردازش. |
| `balanced` | Prefer established Persian equivalents. Give the English at first use if it clarifies a concept, then use the chosen Persian form. Keep English where there is no reliable equivalent. |
| `source-exact` | For retained terms and names preserve spelling, case, punctuation, number and inflection exactly as used at each location. Translate ordinary prose. |

1. Keep code, commands, literal UI labels, identifiers, version strings,
   named products, API operations, symbols and acronyms intact in every mode.
2. Identify defined concepts using context, source definitions, diagrams and
   the project ledger. Length alone never determines whether a phrase is a term.
   Preserve a named label as a unit. Translate descriptive headings, e.g.
   “Get started with OpenStack” → «شروع کار با OpenStack».
3. Translate ordinary actions such as configure, use and provide idiomatically.
   “Configure the server” → «server را تنظیم کنید». A command named
   `configure` or a menu item `Configure` keeps its original spelling.
4. A Persian classifier can clarify a name, e.g. «الگوریتم Adam» or
   «خوشهٔ Kubernetes». Check whether the expression is an official label.
   See [glossary.md](glossary.md) for common labels and context examples.
5. For retained count nouns default to the stem plus ها outside the isolate
   where natural. After a numeral prefer «سه replica». Preserve named forms
   such as Windows. For an explicit preference for English plurals use
   `# english_forms: preserve-source`. In source-exact mode do not add
   Persian suffixes to retained forms. Rephrase to avoid Latin ezafe.

## Project ledger

Use UTF-8 TSV. Choose one preferred form per concept and sense. Distinguish
multiple meanings with separate concept IDs. Store approved alternatives in
`admitted`. Discuss only ambiguities with a material effect. Keep decisions
local to this project. A minimal ledger can contain just source and output.

```tsv
# policy: technical
source	output	step	count	forbidden_fa	concept	status	admitted	deprecated
deployment	deployment	term	3		k8s-workload	preferred
configure	تنظیم کردن	action	2		set-up	preferred	تنظیم کنید
```

Only source and output are required per row. Optional `forbidden_fa` and
`deprecated` are pipe-separated explicit document-wide bans. Use them only
when every occurrence would be wrong in this document. For ambiguous terms
leave them empty and review in context. The shared `term-pairs.tsv` suggests
candidates for review. Explicit `--pairs` rows are project bans. Concept,
status, admitted and counts guide editorial review. For source-exact checks
record each retained surface variant as it appears in the source.

`check-fa.py` and `build-pdf.sh` accept `--policy` or the ledger header.
Prefer the ledger so lint and build agree. Legacy `# level: journal` implies
balanced and `system-docs` implies technical when policy is omitted.
Legacy `# english_forms: preserve-source` controls English forms independently.
Run paired fidelity checks for exactness. Monolingual lint alone cannot
establish which spelling occurred in the source.

## Protecting approved technical forms during editing

Before editing, set status to `locked` for unambiguous project decisions
that must survive every occurrence. Keep one row per locked source. Use
`admitted` for accepted inflections and synonyms, separated by |. Keep
ambiguous senses under editorial review. Compare each section before
and after editing using check-fidelity.py with the same --terms file.
A missing occurrence prompts review even if the substitution sounds fluent.
Do not globally replace a technical concept to silence a warning.

```tsv
source	output	status	admitted
tree ensembles	روش‌های تجمیعی درختی	locked	مدل‌های تجمیعی درختی
```

Locks are case-sensitive and use whole forms outside protected spans.
Counts cannot disambiguate homonyms or prove that usage is correct.
