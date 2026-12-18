# Review mode — audit rubric

Detail behind `SKILL.md`'s REVIEW mode. Read this when actually running a review; SKILL.md's REVIEW section is the router, this is the worked rubric.

**Contents**
- §1 Requirement quality classification
- §2 Domain coverage gaps
- §3 Unstated assumptions
- §4 Solution-fit check
- §5 Readiness scoring
- §6 Five questions for the author
- §Tone calibration
- §PM checklist

---

## §1 Requirement quality classification

Go through the document requirement by requirement — not section by section, since one section often bundles a complete requirement with two undefined ones. For each, classify:

- **Complete** — testable as written, with a defined success condition
- **Partially defined** — the intent is clear, the acceptance threshold is not
- **Undefined / ambiguous** — cannot be evaluated or estimated without a decision from someone

Produce a table: requirement (as written, verbatim or close to it), classification, what's missing if not complete. Do this before forming any opinion about the rest of the document — a document can be well-written prose and still be full of undefined requirements, and the prose quality is what makes that easy to miss.

---

## §2 Domain coverage gaps

This is the mechanical core of a review, and the reason REVIEW mode shares a reference library with BUILD and LEARN: each of the six reference files ends with a `§PM checklist` built for exactly this purpose.

Run the document against each:

| Reference file | Checklist covers |
|---|---|
| `evals.md` | Golden set, retrieval evals, spec-by-example discipline |
| `retrieval-and-context.md` | Context budget, RAG architecture, caching |
| `tools-and-agents.md` | Tool contracts, structured output, agent guardrails |
| `runtime-ops.md` | Routing/fallback, latency, observability, cost attribution |
| `safety-and-adaptation.md` | Threat model, permissions, the fine-tune/RAG/prompt decision |
| `failure-modes.md` | Triage discipline, permanent regression cases, pre-mortem |

For every checklist item the document doesn't address, that's a named gap. Cite it as: *file § item — what's missing — why it matters for this specific document* (not a generic restatement of the checklist item). "No adversarial suite mentioned" is weak. "No adversarial suite mentioned, and this system retrieves from an internally-authored SharePoint library where any employee can upload a document — that's exactly the indirect-injection surface `safety-and-adaptation.md` §14 describes" is a review.

Skip checklist items that are genuinely out of scope for the document under review (e.g. a pure-LEARN teaching request has no cost-attribution obligation) — but say explicitly that you skipped it and why, so the absence reads as a judgment call, not an oversight.

---

## §3 Unstated assumptions

Every document has a version of the requirement-quality problem one level up: things it depends on being true that it never says out loud. These are different from the document's own "Assumptions" section (if it has one) — those are the assumptions the author *knew* they were making. This step looks for the ones they didn't notice.

Common shapes:
- A cost or latency claim that only holds under a traffic pattern nobody stated
- A "the system will refuse X" behaviour with no failure-case example showing what that refusal looks like
- A retrieval design that assumes the corpus is clean, current or non-contradictory
- A safety claim ("the model won't do Y") that treats the model as a security boundary rather than something enforced outside it

State each as: *the document depends on [X] — if that's false, [consequence].*

---

## §4 Solution-fit check

The single highest-leverage question in a review, and the one most reviews skip because it requires disagreeing with the premise rather than just critiquing the execution.

Ask: does the proposed solution address the underlying business need, or a symptom of it? Two shapes this takes often enough to name:

- **Wrong adaptation technique.** A fine-tuning proposal where the actual gap is knowledge (should be RAG), or a RAG proposal where the actual gap is behaviour/format (should be prompting). See `safety-and-adaptation.md` §15.
- **AI where the non-AI alternative was never considered.** If a rules engine, a search box, or a simple workflow change would solve the stated problem, and the document doesn't say why AI was chosen over that, say so. This is the question `assets/template-ai-feature-prd.md` §2 exists to force, and its absence in a document under review is itself a finding.

If the solution does fit the need, say that plainly too — a review that only ever finds problems trains people to stop sending you documents.

---

## §5 Readiness scoring

Score the document against the same four gates used everywhere else in this skill, so scores are comparable across BUILD and REVIEW output:

| Gate | Question |
|---|---|
| Steering committee | Is the business case, cost envelope and risk posture legible to a non-technical exec? |
| Vendor estimation | Could a third party price this without asking clarifying questions? |
| Development | Could an engineer start without inventing acceptance criteria? |
| Audit / regulator | Does the evidence trail survive someone asking "prove it" 18 months later? |

Score against the document's actual evidence, not its stated intentions. A document that says "we will implement robust monitoring" without specifying what's monitored, at what threshold, alerting whom, scores as if monitoring doesn't exist — because from an engineer's or auditor's perspective, it doesn't yet.

State the percentage per gate and name the specific deficiencies, same as BUILD mode. Do not average the four gates into one number — a document can be steering-committee-ready and nowhere near audit-ready at the same time, and collapsing that into one score hides it.

---

## §6 Five questions for the author

Each question must be specific, falsifiable, and traceable to a gap found in §1–§4. Test: could the author answer it with "yes" or "no" or a concrete fact, or does it invite another paragraph of hand-waving?

Weak: "Have you thought about edge cases?"
Strong: "What happens when the retrieved policy document is superseded — is that scenario in your golden set, and what does the user see?"

Weak: "Is this secure?"
Strong: "This agent has both read access to the document corpus and the ability to send email — what stops an indirect prompt injection in a retrieved document from triggering an unwanted send?"

Order the five questions by consequence, most expensive-if-wrong first.

---

## §Tone calibration

Constructive but not soft. The instinct to soften a review because the document is polished, because the author is senior, or because the meeting is in an hour, is exactly the failure mode this mode exists to resist. Concretely:

- Lead with what's genuinely solid before the gaps, but don't pad the gaps to make the balance feel nicer
- Never say "this is a good start" as a substitute for a specific finding
- If the readiness score is low, say the number and let it be low — a 35% dressed up in encouraging language is a disservice to whoever has to defend this document next
- Distinguish "not addressed" from "addressed badly" — they call for different fixes and conflating them wastes the author's next revision cycle

---

## §PM checklist

- [ ] Every requirement classified complete / partially defined / undefined, not just summarized
- [ ] Domain gaps cited by specific reference-file checklist item, not restated generically
- [ ] Skipped checklist items are explicitly marked skipped, with why
- [ ] At least one unstated assumption identified, or explicitly none found (not silently omitted)
- [ ] Solution-fit check performed even when the document doesn't ask for it
- [ ] Four gates scored separately, not averaged into one number
- [ ] Five questions are falsifiable and traced to a specific gap, ordered by consequence
- [ ] Tone check: would this survive the author reading it out loud to their own boss?
