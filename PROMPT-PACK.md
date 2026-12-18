# Prompt pack — building, testing and operating the `ai-pm` skill

Every prompt below is copy-paste ready. Replace anything in `<angle brackets>`.

Sections 1–2 are for refining what's already built. Sections 3–6 are the skill-creator loop. Section 7 is daily usage.

---

## 1. Review and refinement prompts

Run these against the built skill before you test it.

### 1.1 Technical accuracy audit

```
Read every file in \outputs\ai-related\ai-pm-skill\ai-pm\.

Audit it for technical accuracy only. For every factual or technical claim, classify it:
  A — standard and well-established, safe to state declaratively
  B — real but version-sensitive or contested, needs a "verify current" flag
  C — my judgement presented as fact, needs to be reframed as a starting default
  D — likely wrong or unverifiable, needs removal

Do not rewrite anything yet. Produce a table: file, section, claim, class, and what
you'd change. Be adversarial. I would rather find twenty problems now than one in a
design review. Where you are uncertain whether a claim is right, say so explicitly
rather than defaulting to class A.
```

### 1.2 Gap check against the source list

```
Here are the 16 AI PM competencies the skill is meant to cover:
<paste your original 16-bullet list>

Read \outputs\ai-related\ai-pm-skill\ai-pm\ and tell me, per topic:
  - Is it covered at sufficient depth for a Director-level PM to act on?
  - What's the most important thing about this topic that the skill does NOT say?
  - Is anything covered that shouldn't be, or covered in the wrong file?

Also name any competency an AI PM needs that is missing from my original 16.
Justify each addition — I don't want a longer list for its own sake.
```

### 1.3 Sharpening pass

```
Read \outputs\ai-related\ai-pm-skill\ai-pm\SKILL.md and the six reference files.

Cut anything that doesn't change a decision. Specifically:
  - Delete any sentence a competent PM would already know
  - Delete any claim that can't be acted on
  - Replace abstract advice with a concrete rule wherever possible
  - Flag anything that reads as filler

Show me a diff summary before applying. Target: 20% shorter, same decision coverage.
```

### 1.4 Add your real context (answers Q3 in the build plan)

```
Add a file \outputs\ai-related\ai-pm-skill\ai-pm\context\my-environment.md capturing:
  - The products and systems I work on: <...>
  - The regulators and frameworks in scope: <...>
  - The vendors and platforms we use: <...>
  - Our approval path: who signs off on what
  - Terms and acronyms specific to my organisation

Then update SKILL.md to read this file at the start of BUILD mode so artifacts use my
real context instead of generic examples.

Important: this makes the skill non-shareable. Keep everything organisation-specific in
that one file so it can be stripped for a shareable version.
```

---

## 2. Optional module prompts

### 2.1 Add a standalone REVIEW mode (Q2)

```
Add a third mode to \outputs\ai-related\ai-pm-skill\ai-pm\SKILL.md called REVIEW.

REVIEW takes someone else's AI feature spec, PRD, vendor proposal or design document and
audits it against the 16 domains. Output:
  - Requirement quality classification (complete / partial / undefined) per requirement
  - Missing evals, guardrails, cost and safety coverage — organised by domain
  - Unstated assumptions the document depends on
  - Whether the proposed solution addresses the underlying business need or a symptom
  - Readiness % against the four gates in the existing template
  - The five questions I should ask the author

Tone: constructive but not soft. The failure mode of a review is being agreeable.
Keep it under 70 lines in SKILL.md; put any detail in a reference file.
```

### 2.2 Add Jira/CSV export (Q4)

```
Add \outputs\ai-related\ai-pm-skill\ai-pm\scripts\ with a script that converts a
spec-by-example artifact into a Jira-importable CSV, where each behaviour becomes a story
and each golden/edge/failure example becomes an acceptance criterion.

Check whether the existing pm-automation skill already has a script that does this — if so,
reference it rather than duplicating. Tell me which you did and why.
```

---

## 3. Behaviour testing prompts (skill-creator phase 4)

### 3.1 Kick off the test loop

```
Use the skill-creator skill to test \outputs\ai-related\ai-pm-skill\ai-pm\.

Create evals/evals.json with 5 test prompts. Use these, and tell me if you'd change any:
  1. A BUILD-mode eval plan request
  2. A BUILD-mode spec-by-example request from a vague stakeholder brief
  3. A BUILD-mode production incident triage
  4. A LEARN-mode teaching request
  5. A near-miss that should test whether the skill over-applies itself

Run each with and without the skill, then generate the eval viewer with --static so I can
open it in my browser. Show me the viewer before you form your own opinion about the results.
```

### 3.2 Five realistic test prompts to use

Use these verbatim in `evals.json` — they're deliberately messy, the way real requests are.

```
1. "our compliance team wants an assistant that answers policy questions from our internal
   policy library. exec sponsor asked me for the requirements doc by friday. we have about
   4000 policy docs in sharepoint, various vintages, some superseded. i don't know what
   'good' looks like yet. what do i need to write?"

2. "we shipped the alert-triage assistant 6 weeks ago. quality has quietly gotten worse —
   analysts say it's 'missing things' but our dashboards are all green and error rate is
   flat. nobody changed anything on our side. where do i start?"

3. "vendor is quoting us for a RAG build on our KYC procedure documents. their proposal
   says '95% accuracy'. what do i push back on before this goes to the steering committee?"

4. "explain to me how i should think about whether to fine-tune. our data science team
   wants to fine-tune on 800 historical case summaries and i can't tell if that's the right
   call or just the thing they know how to do."

5. "write me user stories for the login screen redesign"     ← should NOT trigger ai-pm
```

### 3.3 Assertions to check

```
For the eval runs, write assertions checking whether the with-skill output:
  - Separates confirmed scope from assumptions from open questions (never merges them)
  - Produces at least one golden, edge and failure example per behaviour
  - Attaches a metric, dataset, threshold and cadence to each behaviour
  - Ends with a readiness assessment giving a percentage and named deficiencies
  - Flags at least one uncertain claim rather than stating everything confidently
  - Challenges the request where the stated solution doesn't match the underlying need
  - For test 5, does NOT invoke ai-pm

Explain what each assertion catches, and say which ones you think won't discriminate
between with-skill and baseline.
```

---

## 4. Trigger optimisation (phase 5)

```
Use skill-creator's description optimisation on \outputs\ai-related\ai-pm-skill\ai-pm\.

Generate 20 trigger eval queries — 10 should-trigger, 10 should-not.

For should-trigger, include cases where I describe a symptom without naming any technique:
"the assistant keeps making things up", "our AI feature costs too much", "how do i prove
this is safe enough to launch", "can we go live". These are how I'd actually phrase it.

For should-not, the important near-misses are:
  - General PM work with no AI component (pm-automation should win)
  - Pure engineering questions about implementing a vector DB
  - Generic prompt-writing requests (prompt-master should win)
  - Business analysis with no AI system involved

Show me the eval set before running the optimiser. I want to check the negatives are
genuinely tricky, not obviously irrelevant.
```

---

## 5. Package and install (phase 6)

```
Package \outputs\ai-related\ai-pm-skill\ai-pm\ as a .skill file using skill-creator's
package_skill script, then present it to me so I can install it.

Before packaging, confirm:
  - SKILL.md is under 500 lines
  - Every reference file is referenced from SKILL.md with guidance on when to read it
  - No organisation-specific content is in the shareable version
  - Frontmatter name and description are final
```

---

## 6. Maintenance (phase 7 — schedule this quarterly)

```
Review \outputs\ai-related\ai-pm-skill\ai-pm\ for staleness.

Search the web for material changes since this was written in August 2026 in:
  - The MCP specification
  - Provider structured-output and prompt-caching capabilities
  - OWASP Top 10 for LLM Applications
  - OpenTelemetry GenAI semantic conventions
  - Long-context behaviour and whether lost-in-the-middle still holds as described
  - Evaluation tooling and any new consensus on LLM-as-judge calibration

For each: what changed, which file and section is affected, and the specific edit.
Do not update anything you can't source. Flag it as "needs verification" instead.
```

---

## 7. Daily usage prompts

These are what you actually type once the skill is installed.

### BUILD mode

```
/ai-pm  Draft the eval plan for <feature>. Here's the brief: <paste>.
        Flag anything you had to assume.
```

```
/ai-pm  Turn this stakeholder brief into a spec-by-example. Classify every requirement
        as complete, partially defined or undefined before you write anything.
        <paste brief>
```

```
/ai-pm  Run the launch readiness gate on <feature>. Here's what we have:
        <paste eval results, guardrail config, cost model, whatever exists>
        Give me the percentage and the blocking deficiencies. Don't be generous.
```

```
/ai-pm  Triage this: <describe the production failure>. Work the pipeline in order.
        Tell me what evidence I need to pull to distinguish the candidate causes.
```

```
/ai-pm  <Team> wants to fine-tune on <data>. Diagnose the gap type first, then tell me
        whether fine-tuning is right, and what you'd need to know to be sure.
```

```
/ai-pm  Rewrite this for a steering committee. It's currently full of model metrics and
        they need cost, risk and coverage. <paste>
```

### LEARN mode

```
/ai-pm  Teach me <topic>. Deep dive. Use a banking compliance example with real numbers.
        End with the self-test.
```

```
/ai-pm  I've read the module on retrieval evals. Give me the self-test only — don't
        re-teach it. Then tell me what my wrong answers reveal.
```

```
/ai-pm  Run the M1–M6 block as a sequence. One module per response, wait for me between
        each. After the block, give me the applied exercise on <my real feature>.
```

### Challenge mode (use this one more than feels comfortable)

```
/ai-pm  Here's my <spec / plan / decision>: <paste>.
        Assume it's wrong. Find the three assumptions that would sink it, the thing I've
        specified that nobody asked for, and the thing everyone assumed that nobody wrote down.
```
