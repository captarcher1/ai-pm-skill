# Model routing, latency, observability, and cost attribution

Covers topics 9, 11, 12, 13.

**Contents**
- §9 Model routing and fallback
- §11 Latency engineering
- §12 LLM observability
- §13 Cost attribution
- §PM checklist

---

## §9 Model routing and fallback

### The decision this serves

Sending every request to the largest model is the most expensive possible architecture and often not the best one — big models are slower, and slower is worse for interactive surfaces. Routing lets quality, cost and latency be traded per request class instead of once for the whole product.

### Routing strategies

| Strategy | How it decides | Fits |
|---|---|---|
| **Static by feature** | Each feature is hard-wired to a model | Simple products; easiest to reason about and attribute cost |
| **Classifier** | A small fast model or heuristic labels the request, then routes | Mixed traffic where difficulty varies a lot |
| **Cascade** | Start cheap; escalate on low confidence or failed validation | Where cheap succeeds most of the time and failure is detectable |
| **Capability-based** | Route on required capability (long context, vision, tool use) | Multi-modal or multi-capability products |

Start static. Add routing when you have evidence — a measured distribution showing that a meaningful share of traffic is over-served. Premature routing adds a failure surface and makes every quality investigation harder, because now you must first establish which model answered.

### Cascades: the economics only work if failure is detectable

A cascade is worth it when the cheap model succeeds often enough that the saving exceeds the cost of the escalated retries. Two things kill it:

1. **You can't tell when the cheap model was wrong.** If detection requires the expensive model, you've paid for both. Cascades need a cheap, reliable failure signal — schema validation failure, an explicit low-confidence declaration, a validator, or a rule check.
2. **Latency doubles on escalation.** The tail gets much worse. If the surface is interactive, model the p95 with escalation included, not the average.

Rule of thumb worth stating explicitly in a design review: *a cascade is only economical if the cheap tier's failure is detectable without invoking the expensive tier.*

### Fallback for availability

Different problem from routing for quality. Provider outages, rate limits and regional failures happen. Specify:

- Fallback order, and whether the fallback is a different model, a different provider, or a different region
- Whether prompts are portable across the fallback targets — they often aren't, and a prompt tuned for one model family can degrade sharply on another. Fallback quality must be evaluated, not assumed
- Whether the user is told. Silent quality degradation is a defensible choice for some surfaces and a serious problem in regulated ones, where the record should show which model produced which output

### Degraded-mode UX

This is a PM deliverable and it is almost always missing from AI specs. Define what the user experiences when the system is degraded:

- **Slower** — show progress, stream partial output, set expectations
- **Weaker model** — decide whether to disclose; consider restricting the actions available in degraded mode
- **Retrieval down** — the assistant should say it can't reach source documents rather than answering from parametric memory. In a compliance product, answering from memory without sources is the worst available failure
- **Tools down** — state which capability is unavailable rather than silently omitting it
- **Fully down** — a route to the non-AI path (search, human support, the old workflow)

Principle: **degraded and honest beats broken and silent.** Users forgive slow and limited. They don't forgive confidently wrong.

---

## §11 Latency engineering

### The decision this serves

Perceived speed drives adoption of AI features more than most PMs expect, and LLM latency has a different shape than API latency — it's not one number, it's a sequence. Optimising the wrong part of the sequence wastes a quarter.

### The decomposition

| Component | What it is | Dominated by |
|---|---|---|
| Pre-model | Retrieval, reranking, auth, routing, tool calls before generation | Your infrastructure |
| **Prefill** | Processing the input context, up to the first output token | **Input length** |
| **TTFT** | Time to first token — everything above, end to end | Input length + queueing |
| **Decode** | Generating tokens after the first, roughly linear | **Output length** and per-token speed |
| Post-model | Validation, repair, rendering, downstream calls | Your pipeline |

Two consequences that drive most decisions:

- **Prefill scales with input, decode scales with output.** A long RAG context hurts TTFT; a long generated answer hurts total time. They're fixed by different actions — trim context vs. constrain output length.
- **TTFT is what the user feels.** With streaming, a response that starts in 400ms and takes 8 seconds feels better than one that starts at 3s and finishes at 5s. Optimise TTFT first.

### Streaming changes the product, not just the plumbing

Streaming converts a wait into a read. But it constrains design:

- You cannot fully validate output you've already shown. Streaming and strict validation are in tension — decide per surface which wins
- Structured output streams badly; consider streaming a prose summary while the structured payload completes behind it
- Retraction is bad UX. If you might need to withdraw or correct, don't stream that part
- Show real progress in agentic flows ("searching policy documents…"), not a spinner. Perceived latency drops sharply when the user can see what's happening

### Levers, roughly by cost-effectiveness

1. Cut input tokens — better retrieval, fewer chunks, compacted history. Helps TTFT *and* cost simultaneously
2. Prompt caching on stable prefixes — direct TTFT win (see `retrieval-and-context.md` §10)
3. Stream, and design the waiting state
4. Constrain output length — ask for less, get it faster
5. Parallelise pre-model work — retrieval and auth concurrently, not in sequence
6. Smaller/faster model for the latency-critical path (see §9)
7. Semantic cache for repetitive queries — with the correctness caveats in §10

### Budget it explicitly

Write a latency budget in the spec: target TTFT and total, at p50 and p95, per surface, with an allocation per pipeline stage. Then every proposed addition (a reranker, an extra validation pass, a second model call) has to be paid for out of a named budget rather than added invisibly. Set targets from user research on that surface — I don't have reliable universal thresholds and any specific millisecond figure should be validated for your product.

---

## §12 LLM observability

### The decision this serves

An LLM feature can degrade without throwing a single error. Traditional monitoring — uptime, error rate, latency — shows green while quality collapses. Observability for LLM systems has to capture *what the system did and how good it was*, not just whether it responded.

### The trace model

A **trace** is one user-facing request end to end. **Spans** are the nested operations inside it: retrieval, rerank, each model call, each tool call, validation, repair. Every span should carry inputs, outputs, timing, tokens, cost, model/version, and status.

OpenTelemetry has GenAI semantic conventions for exactly this; they were still evolving as of my knowledge cutoff, so check the current spec before standardising on field names. Adopting a convention early is worth it — renaming telemetry fields after a year of data is painful.

### What to capture per span

- Model and version identifier, prompt/template version, and any routing decision made
- Input and output token counts (separately — they price and behave differently)
- Latency, split at least into TTFT and total
- Retrieval: query, documents returned, scores, which ones made it into the final context
- Tool calls: name, arguments, result status, duration
- Validation: pass/fail, repair attempts
- Cost, computed at the span level
- User, session, tenant, feature, and workflow identifiers — this is what makes §13 possible
- Feedback signal where available (thumbs, acceptance, edit, abandonment)

### The four things to alert on

1. **Error rates** — API errors, timeouts, validation failures, repair exhaustion, guardrail trips. The traditional layer, still necessary.
2. **Quality regression** — continuous or sampled eval scores on production traffic. This is the layer most teams don't build and then wish they had.
3. **Drift** — three distinct kinds, and they need separating because the response differs:
   - *Input drift*: users are asking different things than they were. Often a product signal, not a defect.
   - *Output drift*: response characteristics shift (length, refusal rate, tone, tool usage) with no deliberate change. Usually a provider-side model update.
   - *Retrieval drift*: score distributions or the mix of sources retrieved shifts. Usually corpus change.
4. **Cost and token anomalies** — a spike in tokens per request usually means a prompt change, a context leak, or an agent looping. This is often the earliest detectable symptom of several different problems.

### Silent failures worth explicit detection

- Rising refusal rate (the model became more conservative after a provider update)
- Rising "I don't have enough information" responses (retrieval broke, not the model)
- Falling citation rate with steady answer volume (grounding degraded)
- Rising repair-loop invocation (format reliability degrading)
- Rising average tool calls per task (agent efficiency degrading)

Each of these can move a long way before a single error is logged.

### Human feedback and the evaluation flywheel

Instrument the implicit signals — did the user accept, edit, retry, rephrase, or abandon? Then close the loop: production failures become golden-set cases, low-scoring traces get human review, and the eval set grows from real traffic rather than PM imagination. Building that pipeline is a PM deliverable, and it's what separates a product that improves from one that plateaus.

---

## §13 Cost attribution

### The decision this serves

"We spent $180k on inference last month" is unactionable. It doesn't say what to cut, what to price, which customer is unprofitable, or which feature to kill. Per-model spend is an accounting artifact; per-feature, per-workflow, per-tenant and per-journey spend is a management tool.

### The attribution dimensions

| Dimension | Question it answers | Decision it enables |
|---|---|---|
| **Feature** | Which capability consumes the budget? | Kill, optimise, or invest |
| **Workflow** | Which end-to-end process costs what? | Process redesign; automation ROI |
| **Tenant / customer** | Which customers are profitable? | Pricing, packaging, tiering, account action |
| **User journey** | What does one completed outcome cost? | Unit economics, business case |
| **Model / call type** | Where does the spend physically go? | Routing and caching decisions |

The first four are the ones executives act on. The last is the one dashboards default to.

### The unit that matters: cost per successful outcome

Cost per API call is the wrong denominator. What matters is **cost per completed, useful outcome** — cost per resolved query, per reviewed alert, per drafted document that was actually used.

This is why failures are expensive twice: you pay for the failed attempt *and* for the retry *and* the human clean-up. A change that cuts cost per call by 20% while raising failure rate by 20% is a loss, and per-call dashboards will report it as a win.

Formula worth putting in the business case:

```
cost per successful outcome
  = (total inference cost + retry cost + human-remediation cost) / successful outcomes
```

Human remediation is usually the largest term and almost never appears in the AI cost model.

### What has to be tagged to make this work

Every model call must carry: tenant, user, feature, workflow, journey/session, model, call type, and prompt version. Retrofitting these tags is expensive and lossy, so this is a launch requirement, not a follow-up. It's also the one thing a PM can insist on early that pays back for years.

### The hidden cost lines

Teams model the generation call and miss:

- Embedding cost at ingestion, and again on every re-index (an embedding-model change re-prices the whole corpus)
- Reranking calls — often one per query, sometimes over many candidates
- LLM-as-judge running in production for quality monitoring
- Failed and repaired calls
- Agent runs that hit a budget and returned nothing usable
- Vector store hosting and query costs
- Human review and escalation time — frequently the dominant line in a compliance workflow

### Levers, in the order to try them

1. Reduce input tokens (better retrieval beats bigger context)
2. Prompt caching on stable prefixes
3. Route simpler traffic to smaller models
4. Reduce failure and retry rate — this compounds, because it removes cost from three lines at once
5. Semantic caching where it's safe
6. Constrain output length
7. Batch or move offline anything not interactive

### Multi-tenant economics

Per-tenant cost varies far more than per-tenant revenue in most AI products, which breaks flat pricing. Watch for: heavy users of expensive features, tenants with large corpora (ingestion and retrieval cost), tenants with low traffic (poor cache hit rates), and tenants whose usage triggers escalation cascades disproportionately. Per-tenant margin analysis is a PM deliverable, and it usually surprises the commercial team.

---

## §PM checklist

- [ ] Routing strategy chosen with evidence; static until data justifies otherwise
- [ ] Cascade, if used, has a cheap detectable failure signal and a p95 modelled with escalation
- [ ] Fallback targets evaluated for quality, not assumed portable
- [ ] Degraded-mode UX defined for slow / weak model / retrieval down / tools down / fully down
- [ ] Latency budget: TTFT and total, p50 and p95, per surface, allocated by stage
- [ ] Streaming decision made per surface, with validation tension resolved
- [ ] Tracing at span level with model version, tokens, cost, and tenant/feature/workflow tags
- [ ] Alerts on error rate, quality regression, the three drift types, and token anomalies
- [ ] Silent-failure detectors in place (refusal rate, citation rate, repair rate)
- [ ] Feedback signals instrumented and feeding back into the eval set
- [ ] Cost attributable by feature, workflow, tenant and journey — tags added before launch
- [ ] Cost per successful outcome modelled, including retries and human remediation
- [ ] Per-tenant margin analysis done before committing to a pricing model
