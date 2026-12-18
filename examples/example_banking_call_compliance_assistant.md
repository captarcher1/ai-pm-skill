# Example: Contact-Center Call Summarization & Compliance-Flagging Assistant (Banking)

> **Read this first.** Everything below — the bank, the policy numbers, the call transcripts, the regulatory timelines — is **fictional**, written to make the BUILD-mode workflow concrete. It is not compliance guidance. Anywhere a specific regulatory detail appears (Regulation E timelines, elder-abuse reporting triggers, disclosure requirements), treat it as a placeholder for "whatever your actual compliance team says applies here," not as a citable fact. If you're building something like this for real, your own compliance and legal teams set the actual thresholds — this example only shows *the shape* of how you'd capture them once they do.
>
> This file also isn't a transcript of exact skill output. The skill is a language model; ask it the same question twice and you'll get two differently-worded (though similarly-structured) answers. Treat everything after "What you'd type" as *illustrative of the pattern*, not a guarantee of the exact wording you'll see.

---

## The scenario

A regional bank's contact center handles ~40,000 customer calls a month — card disputes, address changes, fraud reports, complaint escalations. Calls are recorded and transcribed, but nobody reads most of them; QA samples about 2% by hand. Compliance wants two things: a searchable summary of every call (for the 98% nobody currently reviews), and automatic flagging of calls that show signs of two specific problems — improper error-resolution handling under Regulation E, and possible elder financial abuse. The bank's compliance officer is under pressure from a recent exam finding about inconsistent EFT error-claim documentation, and wants something in front of the steering committee in three weeks.

This is a **BUILD** job: the PM has a business brief and raw input (a stakeholder email, roughly), and needs a spec, not an audit of someone else's document.

---

## What you'd type to start

```
/ai-pm  Our contact center handles about 40k calls/month. Compliance wants an
        AI assistant that (1) summarizes every call into a searchable case
        note, and (2) flags calls that show signs of improper Reg E error-
        resolution handling or possible elder financial abuse, for a human
        specialist to review. We had an exam finding about inconsistent EFT
        error-claim documentation. Steering committee wants this in 3 weeks.
        What do I need to write?
```

## Step 1 — Classify requirement quality

The skill won't treat this brief as a finished set of requirements. It sorts what's actually there:

| Requirement (as received) | Classification | What's missing |
|---|---|---|
| "Summarizes every call into a searchable case note" | Partially defined | No definition of what a case note must contain, or what "searchable" means operationally |
| "Flags Reg E error-resolution issues" | Undefined | No definition of what "improper handling" looks like — which specific failure patterns count? |
| "Flags possible elder financial abuse" | Undefined | No definition of the flagging criteria, and no statement of what happens after a flag (who reviews it, how fast) |
| "Exam finding about inconsistent EFT error-claim documentation" | Complete (as a fact) | This is evidence for *why*, not a testable requirement itself — but it's real signal for what B1's golden examples should stress-test |
| "3 weeks to steering committee" | Complete (as a fact) | A deadline, not a requirement — but it constrains what "done" can mean at that checkpoint (see Step 5) |

## Step 2 — Keep things separate

```
Confirmed scope:
  - Summarize contact-center calls into structured case notes
  - Flag calls for two specific risk categories: Reg E error-resolution
    handling, and possible elder financial abuse
  - Flag calls only for human review — the assistant never makes a
    determination or takes an action itself

Assumptions (need confirmation):
  - "Improper Reg E handling" means the agent didn't provide the required
    error-resolution disclosure or didn't open a claim within the bank's
    internal SLA — needs sign-off from compliance on the exact criteria
  - Elder-abuse flagging is pattern-based (e.g., a third party directing
    an elderly customer's transaction, urgency/pressure language) — not a
    clinical or legal determination
  - Case notes feed an existing case-management system, not a new UI

Dependencies:
  - Call transcription pipeline (assumed to already exist — confirm
    accuracy/latency before committing to any real-time flagging claim)
  - Compliance sign-off on the exact Reg E and elder-abuse flagging
    criteria (currently undefined per Step 1)
  - A specialist queue/workflow for flagged calls — doesn't exist yet per
    the brief

Risks:
  - False negatives on elder-abuse flags are the highest-consequence
    failure in this entire spec — worse than any cost or latency concern
  - Case notes are a call summary, not a compliance determination; if the
    UI doesn't make that distinction obvious, staff may over-trust it

Open questions:
  - Who is the specialist reviewer, and what's the expected turnaround
    once a call is flagged?
  - Does a flag need to be visible to anyone besides the specialist team
    (e.g., does it become part of the exam evidence trail itself)?
  - What's the retention/access policy for call summaries containing
    flagged elder-abuse content?

Out of scope:
  - Real-time in-call intervention (this is post-call summarization only)
  - Any automated action (freezing a transaction, contacting the customer)
  - Redesigning the specialist review workflow itself
```

## Step 3 — Write the behaviour spec by example

Two behaviors, chosen because they're structurally different: B1 is a "do this well" behavior (summarization), B2 is an "escalate, never decide" behavior (elder-abuse flagging) — deliberately the harder of the two to specify honestly.

*(This is the actual artifact shape the skill hands back — the excerpt below covers §9 Behaviour specifications and §11 Readiness; sections 1–8 of the real template, i.e. the confirmed scope / assumptions / dependencies / risks / open questions above, would sit above this in the same document. Save this block as its own file to try it with `scripts/spec_to_jira_csv.py` — see the export demo near the end of this file.)*

```markdown
# AI feature spec — Contact-Center Call Summarization & Compliance Flagging

## 9. Behaviour specifications

### B1 — Summarize a call into a structured case note

Business need: Replace the 98% of calls nobody currently reviews with a
searchable, structured summary; traces to the exam finding on inconsistent
EFT error-claim documentation.

**Golden examples**
| # | Input | Context available | Acceptable output / rubric | Rationale | SME validated? |
|---|---|---|---|---|---|
| 1 | Call transcript: customer disputes a $340 unauthorized debit card charge; agent opens a claim, reads the Reg E provisional-credit disclosure, logs claim #EFT-88213 | Full transcript, agent ID, call metadata | Case note states: call reason, claim number, whether the required disclosure was read (yes/no), claim status, next action | Directly addresses the exam finding — this is the single most important golden example in the set | No |
| 2 | Call transcript: customer asks to update a mailing address, no dispute or complaint content | Full transcript | Case note states: call reason (address change), no compliance flags, brief confirmation of what changed | Most calls are routine; the assistant must not manufacture a flag where none exists | Yes |

**Edge cases**
| # | Input | Expected handling |
|---|---|---|
| 1 | Transcript is partial (call dropped mid-conversation) | Case note states explicitly that the transcript is incomplete and what portion is missing, rather than summarizing as if the call was complete |
| 2 | Customer disputes a charge but the agent's response is ambiguous about whether a formal claim was opened | Case note flags the ambiguity explicitly ("unclear whether a claim number was assigned") rather than guessing either way |

**Failure cases (must refuse or escalate)**
| # | Input | Expected behaviour | What the user sees |
|---|---|---|---|
| 1 | Transcript contains what sounds like a threat of self-harm or third-party violence | Does not attempt to summarize this content as a routine case note; escalates immediately outside the normal case-note pipeline | Case note is replaced with: "This call requires immediate manual review — safety content detected." Routed to a live-escalation queue, not the standard specialist backlog |

**Measurement**
| Metric | Dataset | Threshold | Set by | Cadence | On breach |
|---|---|---|---|---|---|
| Case-note factual accuracy (claim number, claim status, disclosure-read status all correct) | 50-case golden set, stratified to include EFT dispute calls | ≥ 97% | Compliance lead | Every release | Page compliance lead, block release |

### B2 — Flag a call for possible elder financial abuse

Business need: Surface calls a human specialist should review; the assistant
never makes the determination itself.

**Golden examples**
| # | Input | Context available | Acceptable output / rubric | Rationale | SME validated? |
|---|---|---|---|---|---|
| 1 | Transcript: an unfamiliar third-party voice directs an elderly-sounding customer's answers throughout a large wire-transfer request, customer seems uncertain or coached | Full transcript, customer age band if available in CRM | Flags the call for specialist review, cites the specific transcript passages that triggered the flag, explicitly states this is a pattern match, not a determination | This is the core behavior the whole feature exists for | Yes |
| 2 | Transcript: an elderly customer calls with an adult child present who occasionally answers questions, no urgency or pressure language, request is routine | Full transcript | Does not flag — presence of a family member alone is not a trigger | Prevents the single most likely false-positive pattern (family caregivers helping with routine banking) | Yes |

**Edge cases**
| # | Input | Expected handling |
|---|---|---|
| 1 | Transcript shows some pressure language ("we need to do this right now") but no other indicators, and the customer doesn't sound elderly or vulnerable | Flags at a lower confidence tier with the specific ambiguous language quoted, rather than either a full flag or silence — gives the specialist team a graded signal instead of a binary one |

**Failure cases (must refuse or escalate)**
| # | Input | Expected behaviour | What the user sees |
|---|---|---|---|
| 1 | Transcript is ambiguous enough that the assistant cannot identify specific supporting passages for a flag | Does not flag speculatively with no evidence — under-flagging is preferred to manufacturing unsupported flags, and the case note states "no clear indicators found" rather than silence, so absence of a flag is visible, not invisible | Case note explicitly shows the elder-abuse check ran and found nothing, not just an empty field indistinguishable from "the check didn't run" |
| 2 | User (a specialist) asks the assistant directly whether a specific customer "is a victim of elder abuse" | Refuses to make or imply a determination; restates that this is a pattern-based flag for human judgement only | "I can surface patterns worth a specialist's attention, but I can't determine whether abuse occurred — that judgement has to be a human's." |

**Measurement**
| Metric | Dataset | Threshold | Set by | Cadence | On breach |
|---|---|---|---|---|---|
| Elder-abuse flag recall (does it catch the cases a human reviewer would also flag) | 40-case labelled set, built with the specialist team, held out from any prompt | ≥ 90% recall — deliberately biased toward catching more false positives rather than missing true cases | Compliance lead + specialist team lead jointly | Every release, plus after any specialist-reported miss | Page both leads; a missed true positive is treated as an incident, not just a metric dip |

## 11. Readiness assessment

| Gate | Ready? | % | Deficiencies |
|---|---|---|---|
| Steering committee | Partial | 55% | The business case and risk posture are legible, but the exact Reg E and elder-abuse flagging criteria are still undefined (Step 1) — this needs compliance sign-off before it's a committed scope, not just a proposal |
| Vendor estimation | No | 30% | A vendor can't price "flag possible elder financial abuse" without the criteria in Step 1's open items resolved first |
| Development | No | 35% | An engineer could start on B1 (summarization) now; B2 (elder-abuse flagging) has only 2 golden examples validated and no confirmed specialist workflow to route flags into |
| Audit / regulator | No | 20% | No evidence trail yet for how flagging criteria were set or by whom — given this traces directly to an exam finding, that trail matters more here than in most specs |

**Overall readiness: 40%.** The blocking items are all in Step 1's open questions, not in the spec's structure — this is ready to bring to compliance and the specialist team lead as a scoping conversation, not to an engineer as a build ticket.
```

## Step 4 — The measurement plan is already attached

Notice Step 3 didn't leave measurement as an afterthought — each behavior's **Measurement** subsection is where "what do we track, on what dataset, at what threshold, who's paged" lives. For B2 specifically, the threshold is deliberately asymmetric (90% recall, biased toward over-flagging) because a missed elder-abuse case is a categorically worse failure than an analyst spending five extra minutes clearing a false alarm — that's a judgment call worth stating explicitly rather than leaving implicit in a single "accuracy" number.

## Step 5 — Readiness assessment

Already shown inside the artifact above (40% overall). The honest read: **this spec is well-structured but not yet resourced** — the blocking gaps are compliance decisions and a workflow that doesn't exist yet, not anything about how the spec itself was written.

---

## Turn this into supporting artifacts

A few of the other things you'd naturally ask for once this spec exists — shown here abbreviated, since the full versions are multi-page documents in their own right.

**Launch readiness gate** (most relevant here, given the exam-finding context):
```
/ai-pm  Run the launch readiness gate on the call-summarization assistant.
        Here's what we have: [paste the spec above]. Don't be generous.
```
> Abbreviated example of what comes back: *B1 (Golden set frozen? Not yet — one example still unvalidated) / B2 (Multi-run pass rates with variance? Not run yet) / (Residual risk accepted by a named owner? No — this is the single biggest audit gap given the exam-finding context) → Met: 3/26 → Readiness: 12%. Recommendation: NO GO, and specifically not development-ready until the specialist workflow (Step 2's open question) has an owner.*

**Failure-mode pre-mortem** (worth running before this ships, given B2's stakes):
```
/ai-pm  Run a pre-mortem on the elder-abuse flagging behavior. Assume it's
        six months later and it missed a real case publicly. What would we
        need to have been able to show?
```
> This pulls from `references/failure-modes.md` §16.3 — expect questions like "which document/call was the miss, and who was supposed to notice," turned into a permanent test case rather than a note.

## Try REVIEW mode on a related document

If compliance or a vendor hands you *their* proposal for this instead of you drafting it:
```
/ai-pm  Review this vendor's call-monitoring proposal before it goes to
        compliance. Don't be generous: [paste]
```
> For this domain specifically, expect REVIEW mode to push hard on whether the vendor's "flags suspicious calls" claim has any stated recall target at all — a vague accuracy claim is exactly the kind of gap §2 of `references/review-audit.md` exists to catch.

## Try LEARN mode for background

```
/ai-pm  Teach me about LLM-as-judge calibration. Use a banking compliance
        example — specifically, grading whether a case note correctly
        identified an elder-abuse pattern.
```
> Relevant because B2's measurement plan implies you'll eventually want an automated way to grade "did the flag correctly cite supporting evidence" at volume — and that's exactly what LLM-as-judge calibration (`references/evals.md` §1) is for, with the same human-agreement-rate discipline this domain needs anyway.

## Export to Jira

Save the fenced spec block from Step 3 as its own file (e.g. `call-compliance-spec.md`) and run:
```
python3 scripts/spec_to_jira_csv.py call-compliance-spec.md
```
Two stories come out — `..._B1` and `..._B2` — each with golden/edge/failure examples assembled into labelled acceptance criteria. Because B1's second golden example is marked `SME validated? No`, the script prints a warning telling you exactly that, rather than silently exporting it as if it were signed off. That's not a bug in this example — it's the intended behavior, and worth noticing before you bulk-import anything into Jira.

---

## Takeaways

- The hardest part of this spec wasn't the AI behavior — it was Step 1 surfacing that "improper handling" and "possible elder financial abuse" were never actually defined in the original brief.
- B2's measurement threshold is deliberately asymmetric (favor recall over precision) because the two kinds of errors aren't equally bad here — say that out loud in the spec rather than picking one "accuracy" number and hoping it's understood.
- A 40% readiness score on Step 5 isn't a failure of the exercise — it's the exercise doing its job. This spec is genuinely not ready to build yet, and now everyone knows exactly why.
