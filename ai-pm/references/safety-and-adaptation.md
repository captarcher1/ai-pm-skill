# Safety engineering and the adaptation decision

Covers topics 14, 15.

**Contents**
- §14 Safety engineering
- §15 Fine-tuning vs in-context learning vs RAG vs distillation
- §PM checklist

---

## §14 Safety engineering

### The decision this serves

In an enterprise, and especially in a regulated one, the question that stops an AI feature is rarely "is it accurate". It's "can it be made to do something it shouldn't, and can we prove it can't". This section is about designing the answer rather than improvising it in a security review two weeks before launch.

OWASP maintains a Top 10 for LLM Applications, and prompt injection has been its top-listed risk. Use it as a checklist framework, and pull the current version from OWASP directly — the list has been revised and I don't want to quote item numbering that may have moved.

### Prompt injection

The core problem: models process instructions and data in the same channel. Anything that enters the context can attempt to act as an instruction.

**Direct injection** — the user tries to override system behaviour.
**Indirect injection** — the payload is in content the system retrieves or is given: a document, an email, a web page, a PDF, a support ticket, a file name. The user may be entirely innocent. This is the one that matters in enterprise deployments, because your corpus is full of text that other people wrote.

Defence in depth — no single layer is sufficient, and it's important to say plainly that **prompt injection has no complete solution today**. The right posture is to reduce blast radius, not to claim prevention.

| Layer | Measure | Honest limitation |
|---|---|---|
| Input | Classify and filter suspicious patterns | Evadable; encoding and translation defeat naive filters |
| Structural | Delimit and label untrusted content as data; instruct the model to ignore instructions inside it | Reduces success rate, doesn't eliminate it |
| Privilege | Give the model the *minimum* tool and data access the task needs | The strongest available layer, because it caps what a successful injection can do |
| Action | Human confirmation on consequential or irreversible actions | Only works if the confirmation shows the concrete action |
| Output | Filter for leaked secrets, unexpected URLs, exfiltration patterns | Catches known shapes only |
| Detection | Log and alert on anomalous tool sequences | Detects after the fact |

**The most important architectural rule: an agent with read access to untrusted content and write access to anything consequential is a data exfiltration path.** If the same agent can read a customer email and send an email, an injected instruction can move data out. Split the privileges or put a human between them.

### Data leakage

Ways data escapes, roughly in order of how often they're overlooked:

- **Retrieval bypassing permissions.** The vector store returns what's semantically similar regardless of who's asking. Permission filtering must happen *at retrieval*, before ranking — post-filtering after retrieval leaks through result counts, latency and citation lists.
- **Cross-tenant cache hits.** Semantic caches keyed only on query text will serve one tenant's answer to another. Cache keys must include tenant and permission scope. See `retrieval-and-context.md` §10.
- **Context bleed across sessions.** Conversation state must be scoped and cleared per session and per user.
- **Logs and traces.** Observability captures prompts and outputs, which means it captures PII, credentials and confidential material. Trace stores need the same classification, retention and access controls as the source data — this is routinely missed and is exactly the kind of thing an audit finds.
- **Training and provider data handling.** Know contractually whether your data can be used for training, where it's processed, and how long it's retained. In a regulated context this is a procurement gate.
- **The model repeating what it was given.** Anything in the context can appear in the output. Least-privilege context is a real control.

### Permission boundaries

State plainly: **the model is not a security boundary.** Instructions telling the model not to reveal something are a usability feature, not a control. Every access decision has to be enforced outside the model.

Design rules:
- The model acts with the *calling user's* permissions, not a service account's. A service account with broad access behind a user-facing assistant is a privilege escalation waiting to be discovered.
- Enforce at the data layer and at the tool layer independently.
- Permission changes must propagate to indexes and caches with a stated SLA. A revoked user retrieving documents from a stale index is a real, common finding.
- Log every access with the identity it was performed under, so the audit trail answers "who saw what, when, and under whose authority".

### Multi-tenant isolation

Isolation has to hold at every layer: vector index or namespace, cache keys, conversation state, logs and traces, fine-tuned or adapted models, and evaluation data.

The subtle ones: a model fine-tuned on one tenant's data must not serve another. Aggregate analytics computed across tenants can leak in both directions. And error messages that differ by tenant can reveal existence of data.

Test isolation adversarially rather than assuming it. Cross-tenant retrieval attempts belong in the adversarial eval suite as permanent test cases.

### What the safety section of a spec must contain

Threat model (who, what, why), the controls per threat with their honest limitations, the residual risk that remains and who accepted it, the adversarial test cases proving the controls work, the incident response path, and the audit evidence produced. That last item is what distinguishes a compliant deployment from a merely careful one: **can you produce, on demand, evidence that the control was operating on a given date?** A control with no evidence trail is not defensible to a regulator even if it worked.

---

## §15 Fine-tuning vs in-context learning vs RAG vs distillation

### The decision this serves

Teams reach for fine-tuning when they have a retrieval problem, and reach for RAG when they have a behaviour problem. Both waste a quarter. The diagnostic question is not "which technique" but **"what kind of gap is this?"**

### Diagnose the gap first

| Gap | Symptom | Right tool |
|---|---|---|
| **Knowledge** | Doesn't know your facts, documents, policies, current state | **RAG** |
| **Behaviour / format** | Knows the facts, formats or reasons wrongly for your context | **Prompting**, then fine-tuning if prompting plateaus |
| **Capability** | Can't do the task at all, at any prompt | Bigger model, task decomposition, or tools |
| **Cost / latency** | Does it correctly but too slowly or expensively | **Distillation** or routing |

Most enterprise "the AI is wrong" complaints are knowledge gaps. Some are behaviour gaps. Very few are capability gaps, and capability gaps rarely yield to fine-tuning.

### The four options

**In-context learning (prompting, few-shot)**
Fastest to iterate, no training infrastructure, changes take minutes. Costs tokens on every call and consumes context budget. Ceiling: complex behaviour eventually exceeds what instructions can reliably convey, and very long prompts become brittle.
*Always start here.* It's also the cheapest way to discover what you actually want, which you'll need before you can fine-tune anyway.

**RAG**
Injects current, permissioned, attributable knowledge. Updates instantly when the corpus updates. Provides citations, which is often a hard requirement in regulated work. Costs latency and context budget, and adds a whole retrieval quality problem to own.
*The default for anything involving proprietary or changing knowledge.*

**Fine-tuning**
Teaches consistent behaviour, format, tone, or domain-specific patterns. Can shorten prompts substantially, which recovers cost and latency. Requires a curated dataset (hundreds to thousands of high-quality examples is a common working range — verify against current provider guidance for the specific method), training infrastructure, and a versioning and evaluation discipline.
Costs: data curation is the real expense, not compute. Every base-model upgrade potentially invalidates the tuned model. Knowledge baked in cannot be updated without retraining, and it cannot be cited.

**Distillation**
Train a small model on the outputs of a large one to approximate its behaviour on a narrow task, at lower cost and latency. Works when the task is well-defined and stable, and when you have — or can generate — enough teacher outputs.
Costs: narrow by construction, degrades outside the distilled distribution, and needs re-doing when requirements change. Check licence terms on using a provider's outputs to train another model; this varies and it's a legal question, not a technical one.

### When each is the *wrong* tool — the part that saves money

**RAG is wrong when:** the knowledge is small and static (put it in the prompt); the problem is behaviour, not knowledge; the answer needs aggregation across the whole corpus rather than retrieval of passages; latency budget can't absorb retrieval; or the corpus is contradictory and ungoverned, in which case RAG will faithfully surface the contradiction and you'll have shipped a data-quality problem with an AI face on it.

**Fine-tuning is wrong when:** the knowledge changes (you'll retrain forever); you need citations and provenance (a tuned model can't cite); you have fewer than a few hundred genuinely good examples; you haven't yet exhausted prompting, so you'd be baking in behaviour you haven't validated; or you need to explain to an auditor *why* the model produced an output — tuned behaviour is far less inspectable than a prompt plus retrieved sources. **In regulated financial services, that last point alone disqualifies fine-tuning for many use cases.**

**Prompting alone is wrong when:** the instruction set has grown so long it's unreliable; you're paying for the same 4,000 tokens of instruction on every call at scale; or you need behaviour consistency that instructions demonstrably don't deliver.

**Distillation is wrong when:** the task is still changing; you need broad capability; you don't have a reliable teacher; or the licence doesn't permit it.

### They compose

The common mature architecture is RAG for knowledge plus prompting for behaviour, with fine-tuning or distillation added later for cost and consistency on a narrow, stable, high-volume path. Choosing "RAG *or* fine-tuning" is usually a false binary.

### The decision sequence

1. Establish the baseline with prompting. Measure it. You cannot judge any other option without this number.
2. Diagnose the gap type using the table above.
3. Knowledge gap → RAG. Evaluate retrieval separately (see `evals.md` §2).
4. Behaviour gap → invest in prompting and examples until it plateaus. Record where it plateaued.
5. Still short and volume justifies it → fine-tune, on data curated from real cases, with the eval set fixed *before* training.
6. Correct but too slow or expensive → distil or route.
7. Re-evaluate at every base-model upgrade. Options that were wrong 12 months ago may be right now, and vice versa — this field's cost/capability frontier moves fast enough that any decision here has a shelf life.

---

## §PM checklist

- [ ] Threat model written: direct and indirect injection, leakage, privilege, tenancy
- [ ] Least privilege applied to tools and data; read-untrusted + write-consequential split
- [ ] Permission filtering happens at retrieval, before ranking
- [ ] Cache keys include tenant and permission scope
- [ ] Trace and log stores have the same classification and access controls as source data
- [ ] Model acts with the calling user's permissions, not a service account's
- [ ] Permission revocation propagates to index and cache within a stated SLA
- [ ] Cross-tenant isolation tested adversarially, as permanent test cases
- [ ] Residual risk stated and formally accepted by a named owner
- [ ] Audit evidence defined: what proves the control was operating, and where it's retained
- [ ] Gap diagnosed (knowledge / behaviour / capability / cost) before choosing a technique
- [ ] Prompting baseline measured before any fine-tuning business case
- [ ] Citation and explainability requirements checked against fine-tuning's limits
- [ ] Base-model upgrade path considered for any tuned or distilled model
