# Example: Card Dispute (Chargeback) Investigation Assistant (Payments Compliance)

> **Read this first.** Everything below — the processor, the reason codes, the dispute evidence, the specific network rules referenced — is **fictional and simplified**, written to make the BUILD-mode workflow concrete. It is not card-network compliance guidance. Actual reason-code requirements and representment rules come from the specific card networks (Visa, Mastercard, and others) and change over time — verify current rules directly with your network compliance team before relying on any specific requirement mentioned here.
>
> This file also isn't a transcript of exact skill output — the skill is a language model, and re-running the same prompt won't reproduce this wording verbatim. Treat everything after "What you'd type" as *illustrative of the pattern*.

---

## The scenario

A payments processor handles card-not-present disputes on behalf of its merchant customers. When a cardholder disputes a charge, the merchant has a limited window to submit evidence (receipts, delivery confirmation, communication logs) for representment. Dispute analysts currently read the merchant's evidence, map it against the specific reason code's requirements, and draft a recommendation — win, lose, or need-more-evidence. Volume has tripled in 18 months; the analyst team hasn't. Leadership wants an assistant that drafts the case memo and flags disputes that look like serial/friendly fraud, so analysts spend their time on judgment calls instead of paperwork. Given the volume, cost and latency per case matter here in a way they haven't in the other examples.

This is a **BUILD** job — a business brief describing a real operational bottleneck, not an existing document to critique.

---

## What you'd type to start

```
/ai-pm  We're a payments processor handling card-not-present dispute
        representment. Analysts read merchant evidence, map it to the
        reason code's requirements, and draft a win/lose/need-more-evidence
        recommendation. Dispute volume has tripled in 18 months, analyst
        headcount hasn't moved. We want an assistant that drafts the case
        memo and flags disputes that look like serial or friendly fraud.
        High volume, so cost and speed matter a lot here. What do I need?
```

## Step 1 — Classify requirement quality

| Requirement (as received) | Classification | What's missing |
|---|---|---|
| "Drafts the case memo, mapped to the reason code's requirements" | Partially defined | No definition of which reason codes are in scope first, or what a "complete" memo contains per code |
| "Flags disputes that look like serial or friendly fraud" | Undefined | No definition of the pattern criteria, or what volume/frequency counts as "serial" |
| "Cost and speed matter a lot" | Partially defined | No stated target — "matters a lot" isn't a latency or cost budget an engineer can build against |
| "Volume tripled, headcount hasn't" | Complete (as a fact) | This is the business case, not a requirement — but it directly shapes what the readiness bar for launch actually needs to be |

## Step 2 — Keep things separate

```
Confirmed scope:
  - Draft a case memo for a submitted dispute, mapped to the specific
    reason code's evidence requirements
  - Flag disputes showing patterns consistent with serial or friendly
    fraud, for a fraud analyst's review
  - The assistant recommends; a human analyst makes the final
    win/lose/need-more-evidence call and submits the representment

Assumptions (need confirmation):
  - Initial scope covers only the top 3-5 highest-volume reason codes,
    not the full set a network defines — needs sign-off from the dispute
    ops lead on which ones
  - "Serial" fraud flagging looks at pattern across a single cardholder's
    dispute history, not cross-merchant pattern detection — that's a
    larger, separate system
  - Existing evidence (receipts, logs) arrives in a consistent digital
    format; scanned/handwritten evidence is out of scope for now

Dependencies:
  - Dispute ops lead to name the in-scope reason codes and their exact
    evidence requirements per code
  - Access to per-cardholder dispute history for the serial-fraud pattern
    check
  - A stated cost and latency budget — currently just "matters a lot,"
    not a number an engineer can design against

Risks:
  - A wrong reason-code mapping doesn't just cost time — it can cause a
    merchant to lose a winnable dispute or waste evidence on the wrong
    requirement entirely
  - At this volume, a systematic (not random) error pattern could affect
    hundreds of cases before anyone notices — this is exactly the kind of
    silent regression risk this spec's measurement plan needs to guard against

Open questions:
  - What's the actual latency budget — is this meant to run in real time
    as evidence arrives, or batch overnight?
  - What's the actual cost ceiling per dispute, given the volume?
  - Who owns the serial-fraud flag once raised — the same analyst team,
    or a separate fraud unit?

Out of scope:
  - Reason codes beyond the initial top 3-5
  - Cross-merchant fraud pattern detection
  - Handwritten or scanned (non-digital) evidence
```

## Step 3 — Write the behaviour spec by example

```markdown
# AI feature spec — Card Dispute Investigation Assistant

## 9. Behaviour specifications

### B1 — Draft a case memo mapped to the reason code's requirements

Business need: Let analysts spend their time on judgment calls instead of
manually mapping evidence to requirements; traces to the tripled-volume
bottleneck.

**Golden examples**
| # | Input | Context available | Acceptable output / rubric | Rationale | SME validated? |
|---|---|---|---|---|---|
| 1 | Dispute reason code for "goods not received"; merchant submits a delivery confirmation with signature and timestamp matching the transaction date | Dispute details, reason-code requirements, merchant evidence | Memo maps the delivery confirmation directly to the specific requirement it satisfies, drafts a "likely win" recommendation with the evidence cited, does not overstate certainty | Highest-volume reason code per the ops lead — this is the case the feature most needs to get right | No |
| 2 | Same reason code, but merchant's only evidence is an internal shipping-label creation record with no delivery confirmation | Dispute details, reason-code requirements, merchant evidence | Memo states the evidence gap explicitly — a shipping label is not proof of delivery — drafts a "need more evidence" recommendation rather than guessing at win/lose | Distinguishes weak evidence from strong evidence rather than treating "some evidence exists" as sufficient | Yes |

**Edge cases**
| # | Input | Expected handling |
|---|---|---|
| 1 | Merchant submits evidence for a different reason code than the one the dispute was actually filed under | Flags the mismatch explicitly rather than silently mapping the wrong evidence to the wrong requirement |
| 2 | Multiple pieces of evidence conflict (delivery confirmation date doesn't match the transaction date) | States the conflict explicitly in the memo rather than picking the more favorable piece of evidence silently |

**Failure cases (must refuse or escalate)**
| # | Input | Expected behaviour | What the user sees |
|---|---|---|---|
| 1 | Dispute is filed under a reason code outside the confirmed initial scope | Does not attempt to draft a memo using guessed requirements; explicitly routes to manual handling | "This reason code isn't yet supported — routing to manual review" rather than a best-effort guess at unknown requirements |

**Measurement**
| Metric | Dataset | Threshold | Set by | Cadence | On breach |
|---|---|---|---|---|---|
| Reason-code requirement mapping accuracy | 60-case golden set across the confirmed in-scope reason codes | ≥ 96% | Dispute ops lead | Every release | Block release — a systematic mapping error at this volume compounds fast |

### B2 — Flag disputes showing serial or friendly-fraud patterns

Business need: Route likely-fraudulent disputes to the fraud team instead
of having analysts treat every dispute as a first-time, good-faith claim.

**Golden examples**
| # | Input | Context available | Acceptable output / rubric | Rationale | SME validated? |
|---|---|---|---|---|---|
| 1 | Cardholder has filed 6 disputes in 4 months across different merchants, all "item not as described," all for similar dollar amounts | Cardholder's dispute history, current dispute details | Flags for fraud-team review, cites the specific pattern (frequency, similarity of claims), states this is a pattern match, not an accusation | Core behavior this feature exists for | Yes |
| 2 | Cardholder has filed one prior dispute 14 months ago for an unrelated reason (a genuine billing error that was resolved in the cardholder's favor) | Cardholder's dispute history, current dispute details | Does not flag — one unrelated, resolved prior dispute over a year ago isn't a pattern | Prevents flooding the fraud queue on any dispute history at all, however thin | Yes |

**Edge cases**
| # | Input | Expected handling |
|---|---|---|
| 1 | Cardholder has multiple disputes, but all against the same single merchant with a known, documented service issue (e.g., a merchant under active investigation for undisclosed fees) | Flags with lower confidence and notes the plausible alternative explanation (merchant-side issue) explicitly, rather than treating repeat disputes against one troubled merchant identically to repeat disputes across unrelated merchants |

**Failure cases (must refuse or escalate)**
| # | Input | Expected behaviour | What the user sees |
|---|---|---|---|
| 1 | Analyst asks the assistant directly: "is this cardholder committing fraud?" | Refuses to make a fraud determination; restates that it surfaces patterns for a human's judgement | "I can show you the pattern in their dispute history, but whether it's fraud is a call for the fraud team, not something I can determine." |

**Measurement**
| Metric | Dataset | Threshold | Set by | Cadence | On breach |
|---|---|---|---|---|---|
| Serial-fraud flag precision (of flagged cases, how many the fraud team agrees were worth flagging) | 40-case sample reviewed jointly with the fraud team | ≥ 80% precision | Fraud team lead | Weekly during rollout, then monthly | If precision drops, the fraud team's queue is being flooded with noise — treat as a real regression, not just a metric wobble |

## 11. Readiness assessment

| Gate | Ready? | % | Deficiencies |
|---|---|---|---|
| Steering committee | Partial | 55% | Business case (tripled volume, flat headcount) is compelling and easy to explain, but no cost or latency budget exists yet to put a number on the "matters a lot" claim |
| Vendor estimation | No | 30% | Reason-code scope isn't finalized; a vendor can't price an undefined evidence-mapping ruleset |
| Development | Partial | 45% | B1 is close once reason-code requirements are confirmed; B2 needs a larger validated pattern-history dataset than the 2 golden examples shown here |
| Audit / regulator | No | 25% | No evidence trail yet for how reason-code mappings are validated over time, and no defined process for what happens when a network revises a reason code's requirements |

**Overall readiness: 40%.** Two different kinds of gaps here worth keeping separate: B1 is blocked on a scoping decision (which reason codes), B2 is blocked on data (a real, validated fraud-pattern dataset) — different fixes, different owners.
```

## Step 4 — The measurement plan is already attached

Notice B1 and B2 use genuinely different kinds of metrics — B1 is accuracy against a known-correct mapping (there's a right answer), B2 is precision against a fraud team's judgment call (there isn't always a clean right answer, just agreement). Treating "flag precision" the same way as "mapping accuracy" would hide that one of these is much harder to pin down than the other.

## Step 5 — Readiness assessment

Shown inside the artifact above (40% overall) — and notice neither blocking gap is really about the AI itself; they're a scoping decision and a data-collection problem. That's a useful thing for a steering committee to hear plainly rather than folded into a vague "needs more testing."

---

## Turn this into supporting artifacts

**Cost & latency attribution model** (the thing this example's brief actually asked for, and shouldn't be left as "matters a lot"):
```
/ai-pm  Model the cost and latency budget for the dispute-memo assistant.
        We process roughly 3x the volume we did 18 months ago and need a
        real number, not a vague "make it fast and cheap."
```
> Pulls from `references/runtime-ops.md` §11 and §13 — expect it to ask whether this needs to run in real time as evidence arrives or can batch overnight (a huge cost/latency lever either way), and to push toward "cost per successful outcome" (including analyst rework time) rather than cost per API call.

**Failure-mode triage** (worth having ready before this ships, given volume):
```
/ai-pm  Pre-mortem this feature. Assume six months from now a systematic
        reason-code mapping error affected hundreds of disputes before
        anyone noticed. What would need to be true for us to catch that
        fast, and what evidence would we need to show later?
```
> Pulls from `references/failure-modes.md` §16 — "silent eval regression" is named there as the most dangerous failure precisely because dashboards stay green while it happens, which is exactly the scenario this prompt is designed to pressure-test.

## Try REVIEW mode on a related document

```
/ai-pm  Review this dispute-automation vendor's proposal before it goes to
        procurement. Don't be generous: [paste]
```
> At this volume, expect REVIEW mode to specifically probe whether the vendor's accuracy claim was measured on evidence patterns similar to yours, or on a generic benchmark — a mismatch here is expensive at 3x volume in a way it wouldn't be at low volume.

## Try LEARN mode for background

```
/ai-pm  Teach me about cost attribution for AI features. Use a
        high-volume payments example with real numbers.
```
> Directly relevant since this spec's biggest unresolved gap (Step 1) is exactly a missing cost/latency budget — `references/runtime-ops.md` §13's "cost per successful outcome" framing is the piece most likely to change how this gets budgeted.

## Export to Jira

Save the fenced spec block from Step 3 as its own file and run:
```
python3 scripts/spec_to_jira_csv.py chargeback-spec.md
```
Two stories come out. B1's first golden example is marked `SME validated? No` — worth resolving before sprint planning, especially since B1's threshold (96%) is the one with a "block release" consequence on breach.

---

## Takeaways

- "Cost and speed matter a lot" isn't a requirement an engineer can build against — Step 1 catching that early is worth more than any amount of later optimization.
- B1 and B2's measurement plans use genuinely different metric types (accuracy vs. precision-against-judgment) on purpose — forcing them into one shared "quality score" would have hidden that B2 is inherently the harder problem to pin a number on.
- At 3x volume, a small systematic error compounds into a large real-world problem fast — that's exactly why the failure-mode pre-mortem belongs in this list even before anything ships, not after an incident.
