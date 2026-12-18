# Tool design, structured output, and agent guardrails

Covers topics 6, 7, 8.

**Contents**
- §6 MCP and tool design
- §7 Structured output reliability
- §8 Agent guardrails
- §PM checklist

---

## §6 MCP and tool design

### The decision this serves

When an agent uses a tool badly, the instinct is to blame the model. Usually the tool is at fault: the description was vague, the schema permitted nonsense, or the error message told the model nothing it could act on. Tool design is API design where the consumer is a language model rather than a developer — and unlike a developer, the model will not read the source, ask a colleague, or file a ticket. It only has the description and the schema.

MCP (Model Context Protocol) is an open standard for exposing tools, resources and prompts to models. The spec is actively evolving — check the current specification at modelcontextprotocol.io before writing anything version-specific. The design principles below hold regardless of transport.

### The tool description is a product surface

The description is the entire user manual. Treat it with the care you'd give onboarding copy.

A weak description: `search_documents — searches documents`

A working one states purpose, scope, boundaries, and the alternative:

```
search_policy_documents — Search internal policy and procedure documents by
natural-language question or by rule reference (e.g. "SR 11-7").
Returns up to 10 ranked excerpts with source, section and effective date.
Scope: current and superseded policy documents the calling user is entitled to see.
Does NOT cover: customer records, transaction data, or external regulator publications —
use search_regulatory_publications for those.
Returns an empty result set rather than an error when nothing matches.
```

Every clause there prevents a specific misuse. Writing these is PM work, and it should be evaluated: a tool-selection eval (given a query, does the agent pick the right tool?) catches description problems that no amount of prompt tuning will.

### Schema design for model consumers

- **Constrain aggressively.** Enums beat free strings. A closed set of values the model must choose from cannot be hallucinated into an invalid state.
- **Few parameters.** Every optional parameter is a decision the model can get wrong. If a tool has 12 parameters, it's probably three tools.
- **Describe every field**, including obvious ones, including the format (`ISO 8601 date`, `uppercase ticker`, `internal customer ID, 10 digits`).
- **Don't overload one tool with a mode flag.** `do_thing(mode="a"|"b")` is two tools. Separate tools get separately-evaluated descriptions.
- **Validate server-side and return actionable errors.** `Invalid input` teaches the model nothing. `effective_date must be ISO 8601 (YYYY-MM-DD); received "last Tuesday"` gets a correct retry.
- **Name things unambiguously.** If two tools have similar names and overlapping descriptions, expect selection errors proportional to the overlap.

### Tool contracts: the fields a PM must specify

For each tool: purpose, scope and explicit non-scope, inputs with types and constraints, output shape, error taxonomy, side-effect classification, idempotency, permission model, rate limits, latency expectation, and what the model should do when it fails.

### Retry safety — the field most often missed

Classify every tool:

| Class | Definition | Retry rule |
|---|---|---|
| **Read-only** | No state change | Safe to retry freely |
| **Idempotent write** | Repeating produces the same end state | Safe to retry, requires an idempotency key |
| **Non-idempotent write** | Repeating causes duplicate effects | Must not auto-retry. Requires confirmation and/or a dedupe key |

Agents retry. Networks time out ambiguously — the call may have succeeded before the response was lost. If a payment, an order, an email send or a record creation is retryable without an idempotency key, you will eventually ship duplicates. This is a requirement the PM writes, not an implementation detail the PM delegates.

For anything consequential and irreversible, require human confirmation in the loop, and specify what the confirmation UI shows.

---

## §7 Structured output reliability

### The decision this serves

The moment an AI feature stops being a chat box and starts feeding a downstream system, output format becomes a hard dependency. A malformed response isn't a quality issue, it's an outage. The PM's job is to define what happens on malformation — because something will happen either way, and the default is usually an unhandled exception in front of a customer.

### The reliability ladder

Work down this list; each rung costs more and catches more.

1. **Constrained decoding / native structured output.** Where the provider supports schema-enforced generation, format failures largely disappear. This is the strongest available option — use it if it's on the table. Verify current support and limits in your provider's docs.
2. **Schema validation on every response.** Non-negotiable regardless of rung 1. Never pass unvalidated model output to a downstream system.
3. **Repair loop.** On validation failure, return the error to the model and ask for a corrected response. Bound it — one or two attempts. Unbounded repair loops are a cost and latency incident.
4. **Fallback chain.** Repair exhausted → escalate to a stronger model → deterministic partial extraction → graceful degradation.
5. **Graceful degradation.** The defined end state when everything fails. This is a UX decision and belongs in the design, not in a catch block.

### Two failure classes, not one

- **Format failure** — the JSON doesn't parse or doesn't match the schema. Loud, detectable, recoverable.
- **Semantic failure** — the JSON is perfectly valid and the values are wrong. Silent, and far more dangerous.

Schema validation catches only the first. Semantic validation needs business rules: range checks, referential integrity ("does this account actually exist"), cross-field consistency, and plausibility bounds. Specify these explicitly. In a financial context, a valid-schema wrong-number is the failure that reaches a customer.

### Design choices that reduce failure rate

- Simpler schemas fail less. Deep nesting, long enums and many optional fields all raise failure rates.
- Ask for one structured object per call rather than a batch, if reliability matters more than throughput.
- Include a worked example of a valid response in the prompt.
- Give the model an explicit escape hatch — a `status: "unable_to_determine"` with a `reason` field — so it can decline instead of fabricating. Without one, models fill required fields with something.
- Keep prose and structure separate. Asking for an explanation *and* strict JSON in one response degrades both.

### What to instrument

Format failure rate, repair success rate, repair attempts per success, fallback invocation rate, and the semantic validation failure rate. Track them per schema. A rising repair rate is usually the first visible sign of a model or prompt change — it's a good canary.

---

## §8 Agent guardrails

### The decision this serves

An agent is a loop with a budget. Without limits, a stuck agent will spend real money making the same failing call several hundred times, and the first anyone hears about it is the invoice or the rate-limit page. Guardrails are the product requirement that turns an impressive demo into something you can put in front of customers.

### The budgets — every one needs a number in the spec

| Budget | Limits | Behaviour at limit |
|---|---|---|
| **Loop / step** | Max reasoning-action iterations | Stop, summarise progress, hand to human |
| **Tool call** | Total calls, and calls per individual tool | Stop or escalate |
| **Token** | Total tokens per task | Compact context, or stop |
| **Wall clock** | Max elapsed time | Return partial result with stated incompleteness |
| **Cost** | Max spend per task, per user per day, per tenant | Stop; alert; degrade |
| **Retry** | Attempts per failing tool call | Stop retrying that tool, try alternative or escalate |

"What number?" is a product question, not an engineering one, because the answer trades user outcome against cost and risk. Derive it from observed distributions: instrument the successful runs, take a high percentile, add headroom. Never leave any of these unbounded.

### Stop conditions

Separate from budgets. The agent should stop when:

- The goal is achieved (needs an explicit, checkable success condition — vague goals never terminate cleanly)
- Progress has stalled — repeated identical tool calls, repeated identical errors, cycling between two states
- Confidence is below the bar for autonomous action
- An irreversible or high-consequence action is next and requires human approval
- A guardrail or safety condition triggers

**Loop detection deserves a specific requirement.** The most common runaway pattern is the model repeating a call that keeps failing. A rule like "if the same tool is called with the same arguments N times, stop and escalate" is cheap and catches most of it.

### Recovery paths

For each failure class, define what happens. The default in most implementations is "retry, then crash", which is the worst option.

| Failure | Recovery |
|---|---|
| Tool returns an error | Retry per class; then try an alternative approach; then report what was attempted |
| Tool unavailable | Degraded path or explicit unavailability message — never silent omission |
| Budget exhausted | Return partial work with a clear statement of what wasn't done |
| Loop detected | Break, summarise state, escalate |
| Low confidence | Ask a clarifying question or hand off |
| Unsafe action requested | Refuse with a specific reason the user can act on |

**Partial results must be labelled as partial.** An agent that hits its budget and returns what it has, presented as if complete, is producing a confidently wrong answer. In a compliance workflow that's an audit finding.

### Human-in-the-loop placement

Decide per action, on two axes: reversibility and blast radius.

- Reversible, small → autonomous
- Reversible, large → autonomous with notification and an undo path
- Irreversible, small → confirm
- Irreversible, large → confirm, with a preview of exactly what will happen, and an audit record of who approved

The confirmation UI is a design deliverable. "Approve?" without showing the concrete action produces rubber-stamping, which is worse than no control because it manufactures an audit trail that means nothing.

### Observability requirements for agents

Every run needs a trace: each step, the tool called, arguments, result, tokens, latency, and the budget state at that point. Without step-level traces, debugging an agent failure is guesswork. See `runtime-ops.md` §12.

---

## §PM checklist

- [ ] Every tool has purpose, scope, explicit non-scope, and a stated alternative tool
- [ ] Tool descriptions evaluated via a tool-selection eval
- [ ] Every tool classified read-only / idempotent write / non-idempotent write
- [ ] Non-idempotent writes have idempotency keys or human confirmation
- [ ] Errors are actionable enough for the model to retry correctly
- [ ] Structured output: constrained decoding used where available; schema validation always
- [ ] Repair loop bounded; fallback chain and degraded UX defined
- [ ] Semantic validation rules specified, not just schema validation
- [ ] Loop, tool, token, time, cost and retry budgets each have a number and a source
- [ ] Loop detection rule defined
- [ ] Recovery path defined per failure class; partial results labelled as partial
- [ ] Human-in-the-loop placed by reversibility and blast radius; confirmation UI shows the concrete action
- [ ] Step-level tracing in place before launch, not after the first incident
