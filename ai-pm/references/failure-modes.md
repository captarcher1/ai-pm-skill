# Production failure modes

Covers topic 16. Use this as a triage reference when something has gone wrong, and as a pre-mortem checklist before launch.

**Contents**
- §16.1 Triage sequence
- §16.2 The failure catalog
- §16.3 Pre-mortem prompts
- §PM checklist

---

## §16.1 Triage sequence

When an AI system produces a wrong answer, resist the pull toward prompt tuning. Work down the pipeline in order, because each stage caps everything after it:

1. **Was the right information retrieved?** Check the trace. If the supporting document isn't in the retrieved set, nothing downstream could have saved it. → retrieval problem.
2. **Was it in the context, and where?** Retrieved but ranked 18th, or buried mid-window, is nearly the same as not retrieved. → ranking / assembly problem.
3. **Was the source itself correct and current?** The system may have faithfully reported a superseded policy. → data governance problem, not an AI problem.
4. **Did the model use what it was given?** Correct context, wrong answer. → generation problem: prompting, model choice, or context noise.
5. **Did the output survive the pipeline?** Validation, repair, truncation, rendering. → post-processing problem.

Most teams start at step 4 and spend weeks there. Step-level traces make steps 1–3 checkable in minutes, which is the practical argument for building observability before launch rather than after.

---

## §16.2 The failure catalog

Each entry: what it looks like, what usually causes it, and what to do.

### Hallucinated tool calls

**Looks like:** the agent invokes a tool that doesn't exist, or invents parameters, or calls a real tool with plausible-but-fabricated arguments (an account number that fits the format and belongs to nobody).

**Usually caused by:** too many tools with overlapping descriptions; vague descriptions that don't state non-scope; a task with no correct tool available, so the model improvises; free-string parameters where an enum would do.

**Fix:** tighten and differentiate descriptions with explicit non-scope; constrain parameters with enums and formats; validate arguments server-side against real referents before executing; provide an explicit "no suitable tool" path so declining is available; add a tool-selection eval. Reducing the tool count is often the single most effective change.

### Malformed JSON / structured output failures

**Looks like:** parse errors, missing required fields, wrong types, truncated output, prose wrapped around the JSON.

**Usually caused by:** no constrained decoding; over-complex schemas; asking for explanation and structure in one response; hitting the output token limit mid-object.

**Fix:** constrained decoding where available; simplify the schema; bounded repair loop; separate prose from structure; check whether truncation is the actual cause before blaming the model. See `tools-and-agents.md` §7.

**The nastier sibling:** valid JSON with wrong values. Schema validation reports success. Only business-rule validation catches it.

### Stale retrieval

**Looks like:** confidently correct-sounding answers based on superseded documents. Frequently discovered by a customer or an auditor rather than by monitoring.

**Usually caused by:** re-index cadence slower than the source changes; deletions and supersessions not propagating; no effective-date filtering; caches outliving their content.

**Fix:** freshness SLAs per source; hard supersession propagation; effective-date metadata and filtering; surface the document date in the answer so a human can spot it; add freshness cases to the retrieval eval. Where accuracy is regulated, treat re-index lag as a monitored SLA with an alert, not a background job.

### Runaway agents

**Looks like:** an agent loops on the same failing call, or explores endlessly, burning tokens and money without terminating.

**Usually caused by:** missing or unenforced budgets; no loop detection; a goal with no checkable success condition; a tool that fails in a way the model reads as retryable forever.

**Fix:** enforce every budget in `tools-and-agents.md` §8; add same-call-repeated-N-times loop detection; define an explicit success condition; hard cost ceilings per task, per user per day, and per tenant; alert on cost anomalies since they're often the first visible symptom.

### Silent eval regressions

**Looks like:** nothing. Everything is green. Quality has dropped and no one knows.

**Usually caused by:** evals that run manually and stopped being run; golden sets that were edited alongside the system so scores stayed flat; single-run pass/fail hiding a drop from 3/3 to 1/3; a provider-side model update; a prompt change nobody thought was risky; a judge model that was silently updated.

**Fix:** evals in CI, blocking; frozen versioned golden sets with a held-out slice; multi-run pass *rates* with variance tracked; alert on score deltas, not just thresholds; pin model versions where the provider allows it and re-baseline deliberately on upgrade; re-calibrate the judge whenever the judge changes.

This is the most dangerous failure in the catalog because it has no symptom until a user or a regulator supplies one.

### Prompt injection succeeding

**Looks like:** the assistant follows instructions from a document, leaks context, calls tools it shouldn't, or exfiltrates data via a URL or an outbound message.

**Fix:** see `safety-and-adaptation.md` §14. The realistic goal is blast-radius reduction through least privilege, not prevention.

### Cross-tenant leakage

**Looks like:** a user sees another organisation's data. Usually via retrieval that bypassed permissions, or a semantic cache keyed only on query text.

**Fix:** permission filtering at retrieval before ranking; tenant and permission scope in every cache key; adversarial cross-tenant tests as permanent CI cases. Treat any occurrence as a reportable incident, because in most regulated contexts it is one.

### Confident wrong answers

**Looks like:** fluent, well-structured, plausible, wrong. The most damaging failure in a compliance product because it's the hardest for a user to catch.

**Usually caused by:** no grounding requirement; no path to express uncertainty; retrieval returning topically-similar-but-irrelevant material; the model filling gaps because the output schema requires a value.

**Fix:** require citations and validate that they support the specific claim; provide an explicit "insufficient information" output path and make using it the correct behaviour in evals; measure groundedness continuously; design the UI so sources are visible at the point of the claim rather than in a footnote.

### Citation fabrication

**Looks like:** references to documents, sections or regulations that don't exist, or that exist but don't say what's claimed.

**Fix:** validate every citation against the corpus programmatically before display — drop or flag any that don't resolve; grade citations on existence, reachability, support and completeness (see `evals.md` §2); link to the exact passage so a reader can check in one click.

### Degradation after a provider model update

**Looks like:** behaviour changes with no deployment on your side. Refusal rate moves, output length shifts, tool-use patterns change, a prompt that worked stops working.

**Fix:** pin versions where possible; run the eval suite on a schedule, not only on your own changes; alert on output-characteristic drift; keep a fallback model configured and evaluated; maintain a change log that includes provider-side changes so incident timelines make sense.

### Permission drift

**Looks like:** a user who left the team last month can still retrieve documents through the assistant.

**Fix:** propagate revocations to indexes and caches within a stated SLA; enforce at query time rather than relying on index state; periodically reconcile index permissions against the source of truth and log the reconciliation as audit evidence.

### Cost blowout

**Looks like:** a month-end invoice several times the forecast.

**Usually caused by:** a prompt-cache prefix broken by a variable token; context growth from an unbounded history; agent loops; a cascade escalating far more often than modelled; a re-index triggered by an embedding-model change.

**Fix:** per-tenant and per-feature cost alerts with thresholds, not just dashboards; token-per-request anomaly detection; hard ceilings; cache hit-rate monitoring. See `runtime-ops.md` §13.

---

## §16.3 Pre-mortem prompts

Run these before launch. Assume it's six months later and the feature has failed publicly.

- What did it get confidently wrong, and how would we have found out?
- Which document was stale, and who was supposed to notice?
- What could a hostile document in the corpus make this system do?
- Which single tool call, retried, caused a duplicate we had to unwind?
- Where did the cost come from that nobody forecast?
- Which tenant saw another tenant's data, and through which layer?
- Which eval was green while the thing it measured was broken?
- When the provider changed the model, what broke first and how long until we noticed?
- What did the user see when it failed, and did that make it better or worse?
- If a regulator asked us to prove the control was working last March, what would we hand them?

Every answer that isn't confident is a gap. Convert it into a test case, a monitor, or an accepted risk with a named owner — not into a note.

---

## §PM checklist

- [ ] Triage runs pipeline-order, not prompt-first; traces make steps 1–3 checkable
- [ ] Every past production failure exists as a permanent eval case
- [ ] Evals run in CI and block release
- [ ] Golden set frozen and versioned independently of the system
- [ ] Multi-run pass rates with variance, not single-run pass/fail
- [ ] Model versions pinned where possible; scheduled eval runs catch provider-side change
- [ ] Cost ceilings and anomaly alerts per feature and per tenant
- [ ] Citations validated against the corpus before display
- [ ] Explicit "insufficient information" path exists and is rewarded in evals
- [ ] Cross-tenant adversarial tests in CI
- [ ] Pre-mortem run, with every weak answer converted to a test, monitor or accepted risk
