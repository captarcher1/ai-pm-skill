# scripts/

One script today: `spec_to_jira_csv.py`, which converts a BUILD-mode spec-by-example artifact into a Jira-bulk-import CSV.

## Why this exists, and why it isn't just `pm-automation`'s CSV export

The `pm-automation` skill already exports a Jira CSV — but it exports generic `As a / I want / so that` stories decomposed from a PRD's epics (columns: Story Key, Epic Link, Type, Title, Description, Acceptance Criteria, Dependencies, Assumptions, Risks, Behavioral Insight, Story Points).

That format has no place to put what an AI behaviour spec actually produces: golden examples, edge cases, failure cases, an SME-validation flag, and a measurement plan (metric/dataset/threshold/cadence). Forcing a spec-by-example artifact into the generic format would either drop that information or bury it in a free-text field. So this script is a separate, narrower tool — it only handles the one input shape ai-pm's BUILD mode produces (`assets/template-spec-by-example.md` §9), and it isn't a replacement for `pm-automation`'s export, which is still the right tool for an ordinary feature backlog.

## Usage

```
python3 spec_to_jira_csv.py path/to/spec.md                     # writes path/to/spec.csv
python3 spec_to_jira_csv.py path/to/spec.md -o out.csv           # custom output path
python3 spec_to_jira_csv.py path/to/spec.md --strict             # exit 1 if any warning fires (for CI)
```

No third-party dependencies — Python 3 standard library only (`re`, `csv`, `argparse`).

Try it against the included example:

```
python3 spec_to_jira_csv.py example-input.md
cat example-input.csv
```

## What it expects as input

A markdown file with one or more behaviour blocks shaped exactly like `assets/template-spec-by-example.md` §9:

```
### B1 — <behaviour, one line>
Business need: <text>

**Golden examples**
| # | Input | Context available | Acceptable output / rubric | Rationale | SME validated? |
|---|---|---|---|---|---|
...

**Edge cases**
| # | Input | Expected handling |
|---|---|---|
...

**Failure cases (must refuse or escalate)**
| # | Input | Expected behaviour | What the user sees |
|---|---|---|---|
...

**Measurement**
| Metric | Dataset | Threshold | Set by | Cadence | On breach |
|---|---|---|---|---|---|
...
```

If a section is missing entirely (no edge cases, no measurement table, etc.) the script doesn't fail — it exports what's there and prints a warning to stderr so you know what to fix before the CSV goes anywhere near Jira. `example-input.md`'s second behaviour (`B2`) is deliberately incomplete — no failure cases, one unvalidated golden example — so you can see what those warnings look like.

## What comes out

One CSV row per behaviour (= one Jira story):

| Column | Content |
|---|---|
| Story Key | `<FEATURE-PREFIX>-B1`, derived from the document's title line |
| Epic Link | Blank — fill in after import, or pre-fill before bulk import if you know it |
| Type | Fixed to `Story` |
| Title | The behaviour's one-line title |
| Business Need | The `Business need:` line under the behaviour header |
| Acceptance Criteria | Every golden, edge and failure example, labelled `[GOLDEN]` / `[EDGE]` / `[FAILURE]`, joined with ` // ` (same separator convention as `pm-automation`'s export, for consistency) |
| Golden / Edge / Failure Count | e.g. `3 / 2 / 2` — a quick completeness glance without opening the criteria cell |
| Measurement | Metric, dataset, threshold, cadence and on-breach owner, summarized |
| SME Validation Status | Whether every golden example has been signed off, or which haven't |

## What it deliberately does not do

- It does not invent missing examples or fill blank cells — an empty cell in the source spec exports as `(unspecified)`, on purpose, so the gap stays visible instead of silently disappearing into the CSV.
- It does not decide story points, priority, or sprint assignment — those are calls for the team, not this script.
- It does not talk to Jira's API. Output is a CSV for Jira's own bulk-import feature; verify your Jira project's expected column mapping before importing, since custom fields vary by instance.
