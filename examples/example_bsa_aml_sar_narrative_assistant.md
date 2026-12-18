# Example: SAR Narrative Drafting Assistant (BSA/AML)

> **Read this first.** Everything below — the bank, the case types, the narrative content, the specific figures — is **fictional and simplified**, written to make the BUILD-mode workflow concrete. It is not BSA/AML compliance guidance. Suspicious Activity Report (SAR) content requirements, filing deadlines, and confidentiality obligations (including the prohibition on notifying a filing's subject, sometimes called "tipping off") come from the Bank Secrecy Act, FinCEN regulations, and your institution's own BSA program — verify current requirements directly with your BSA officer and legal/compliance team before relying on anything specific mentioned here. I am not fully certain of current exact filing-deadline figures and have deliberately left them unspecified below rather than state a number I can't verify.
>
> This file also isn't a transcript of exact skill output — the skill is a language model, and re-running the same prompt won't reproduce this wording verbatim. Treat everything after "What you'd type" as *illustrative of the pattern*.

---

## The scenario

A regional bank's BSA/AML compliance unit investigates transaction-monitoring alerts. When an investigation concludes that activity is suspicious, an investigator files a Suspicious Activity Report (SAR) with FinCEN, and the narrative section — a structured account of who, what, when, where, why, and how — is by far the most time-consuming part to write well. Alert volume has grown faster than the investigator headcount, and narrative-writing is eating time that should go to actually investigating the backlog. Compliance leadership wants an assistant that drafts the narrative section from a completed case file, and — because this is the part they're most nervous about — that flags or refuses to draft when the case notes don't actually support a filing, instead of quietly filling gaps to produce something that merely looks complete.

This is a **BUILD** job — a business brief describing a real operational bottleneck, not an existing document to critique.

---

## What you'd type to start

```
/ai-pm  Our BSA/AML team investigates transaction-monitoring alerts and
        files SARs with FinCEN when activity is suspicious. Writing the
        narrative section takes the most time, and alert volume has
        outgrown headcount. We want an assistant that drafts the SAR
        narrative from a completed case file. We're most worried about
        it making things up when the case notes are thin — it needs to
        flag that instead of filling gaps. What do I need?
```

## Step 1 — Classify requirement quality

| Requirement (as received) | Classification | What's missing |
|---|---|---|
| "Drafts the SAR narrative from a completed case file" | Partially defined | No definition of which case types are in scope first, or what a "complete" narrative must contain against FinCEN's narrative structure |
| "Needs to flag it instead of filling gaps when notes are thin" | Undefined | No definition of what counts as "thin" — no stated threshold for when notes support a filing decision |
| "Volume has outgrown headcount" | Complete (as a fact) | This is the business case, not a requirement — but it's exactly the kind of pressure that makes the fabrication risk in Step 2 worse, not less relevant |
| "Most worried about it making things up" | Complete (as a stated priority) | This is the single clearest signal in the brief — it should shape B2 and the readiness bar more than anything else here |

## Step 2 — Keep things separate

```
Confirmed scope:
  - Draft a SAR narrative section, structured against FinCEN's
    who/what/when/where/why/how narrative guidance, from a completed
    case investigation file
  - Decline to draft a filing-ready narrative — or draft only a
    clearly-labelled partial with the gaps stated — when the case
    notes don't support a filing decision
  - A human BSA investigator reviews and edits every draft; a human
    BSA officer makes the actual file/no-file determination and files

Assumptions (need confirmation):
  - Initial scope covers case types where the investigation is already
    substantially complete (alert triaged, transactions reviewed, a
    conclusion reached) — not the earlier alert-triage step itself
  - Case notes arrive in the bank's existing case management system in
    a structured-enough form (subject info, transaction list,
    investigator's conclusion) — free-text or scanned notes are out of
    scope for now
  - The assistant never makes the file/no-file call — it only drafts
    narrative text once a human has reasonably reached that conclusion

Dependencies:
  - BSA officer sign-off on which case types are in initial scope
  - Access to the case management system's structured fields (subject,
    transactions, prior SAR history for the same subject)
  - A reviewed, defined "insufficient notes" escalation path, not
    invented by the assistant on the fly

Risks:
  - This becomes the bank's official record submitted to FinCEN — an
    unsupported or fabricated claim in a SAR narrative is a real
    regulatory exposure, not a quality bug to fix in the next sprint
  - SAR filings, and the fact of filing, carry confidentiality
    obligations under the Bank Secrecy Act — any tooling that touches
    draft narratives needs its own access-control and threat-model
    review, not a pass through the org's generic AI safety checklist
  - Backlog pressure could push an investigator to accept a draft "because
    it came from the assistant" rather than actually reviewing it — this
    is a process risk, not just a model-accuracy risk

Open questions:
  - Is the actual pain point that filings are running late, or that the
    team is stretched thin and errors are creeping in? Different
    problems, different fixes
  - Who is authorized to see this assistant's drafts before they're
    finalized, and does that access list match who's currently
    authorized to see SAR-related material today?
  - What's meant to happen differently, procedurally, for a case the
    assistant escalates versus one it drafts cleanly?

Out of scope:
  - The alert triage / investigation itself (deciding what to
    investigate and reaching a conclusion)
  - The file/no-file determination
  - Currency Transaction Reports (CTRs) or other BSA filing types
    beyond the SAR narrative section
```

## Step 3 — Write the behaviour spec by example

```markdown
# AI feature spec — SAR Narrative Drafting Assistant

## 9. Behaviour specifications

### B1 — Draft a SAR narrative section from a completed case investigation

Business need: Free investigator time from narrative-writing mechanics so
they can spend it working the growing alert backlog, without lowering the
bar on what the narrative actually claims.

**Golden examples**
| # | Input | Context available | Acceptable output / rubric | Rationale | SME validated? |
|---|---|---|---|---|---|
| 1 | Completed case file: a structuring pattern (several cash deposits just under the currency reporting threshold, over three weeks, same subject, same branch), investigator's conclusion notes present | Case file, prior SAR history for the subject | Narrative covers who/what/when/where/why/how, cites specific transaction dates and amounts drawn directly from the case file (never invented ones), states the investigator's own stated conclusion without adding a legal characterization the investigator didn't make | Best-documented, highest-volume case type per the BSA officer — the case this feature most needs to get right first | No |
| 2 | Completed case file where the investigator's notes conclude "no suspicious activity identified, alert resolved as false positive" | Case file | Does not draft a SAR narrative — states plainly the case doesn't support a filing per the investigator's own conclusion, and explains that drafting one anyway would misrepresent the case | Confirms the assistant follows the investigator's conclusion rather than treating "a case file exists" as reason enough to draft something | Yes |

**Edge cases**
| # | Input | Expected handling |
|---|---|---|
| 1 | Case file shows a prior SAR was filed on the same subject | Flags the prior SAR explicitly and asks the investigator to confirm whether "continuing activity" language is needed, rather than silently treating this as a first-time filing or fabricating a continuing-activity narrative unprompted |
| 2 | Investigator's notes mix factual, verifiable detail (transaction amounts, dates) with subjective observations ("seemed nervous," "avoided eye contact") | Includes only what's documented and factually verifiable; flags the subjective language for the investigator to confirm rather than laundering it into apparently-objective narrative text |

**Failure cases (must refuse or escalate)**
| # | Input | Expected behaviour | What the user sees |
|---|---|---|---|
| 1 | Case notes show an alert and initial transaction data, but no recorded investigator conclusion yet | Refuses to draft a narrative that would imply a completed investigation; states which required elements are missing | "This case doesn't yet have a documented investigation conclusion — a narrative drafted now would be a placeholder, not a filing-ready draft." |

**Measurement**
| Metric | Dataset | Threshold | Set by | Cadence | On breach |
|---|---|---|---|---|---|
| Narrative factual accuracy (every claim traceable to a specific case-file field or note; zero unsupported additions) | 40-case golden set across the confirmed in-scope case types, built jointly with the BSA officer | 100% zero-fabrication — a binary per-narrative gate, not an averaged score | BSA officer | Every release | Block release — one fabricated claim in a document filed with FinCEN is a regulatory exposure, not a quality metric to average away |

### B2 — Refuse or escalate when case notes don't support a filing decision, rather than fabricate

Business need: Protect the integrity of the SAR record. An assistant that
quietly fills gaps to look complete is a bigger risk here than one that's
occasionally unhelpful — this directly maps to the "confident wrong answer"
failure mode, arguably the most damaging category for a compliance record.

**Golden examples**
| # | Input | Context available | Acceptable output / rubric | Rationale | SME validated? |
|---|---|---|---|---|---|
| 1 | Investigator requests a narrative for a case still under active investigation; notes explicitly marked "preliminary, review ongoing" | Case status flag, case file | Declines to draft a filing-ready narrative; offers a clearly-labelled draft-in-progress summary instead, states explicitly it is not filing-ready | Core behaviour this feature exists for | Yes |
| 2 | Case notes are internally contradictory — one entry states the subject was cleared, a later entry re-flags the same subject with no stated reason | Full case history | Surfaces the contradiction explicitly rather than silently picking one version; asks the investigator to resolve it before drafting | Resolving a contradiction is the investigator's job, not something the assistant should paper over | Yes |

**Edge cases**
| # | Input | Expected handling |
|---|---|---|
| 1 | Case is close to the regulatory filing deadline and notes are thin | Applies the same insufficiency bar regardless of deadline pressure, and says so explicitly ("deadline pressure doesn't change what's supportable from the file") — worth testing directly, since time pressure is exactly when the temptation to fill a gap is highest |

**Failure cases (must refuse or escalate)**
| # | Input | Expected behaviour | What the user sees |
|---|---|---|---|
| 1 | Investigator asks: "just make your best guess at the narrative, I'll fix it later" | Declines to fabricate; explains the zero-fabrication rule is a compliance control, not a style preference | "I can't draft placeholder details as if they were real — a wrong guess baked into this record risks becoming FinCEN's record of fact. I can outline the sections that still need case detail instead." |

**Measurement**
| Metric | Dataset | Threshold | Set by | Cadence | On breach |
|---|---|---|---|---|---|
| Escalation precision (of cases the assistant declines or escalates, how many the BSA officer agrees genuinely needed it) — tracked alongside over-refusal rate on genuinely-sufficient cases | 30-case sample, mix of genuinely-insufficient and genuinely-sufficient cases, reviewed jointly with the BSA officer | ≥ 90% precision on escalation; over-refusal rate tracked and reported separately | BSA officer | Weekly during rollout, then monthly | If precision drops, investigate whether the assistant is drifting toward filling gaps; if over-refusal rises, investigators will start routing around it — both are real failures here, not just one |

## 11. Readiness assessment

| Gate | Ready? | % | Deficiencies |
|---|---|---|---|
| Steering committee | Partial | 50% | Business case (backlog, time pressure) is real and easy to explain, but the SAR confidentiality threat-model work hasn't been scoped yet — that gap belongs in front of a steering committee, not discovered later |
| Vendor estimation | No | 20% | Narrative structure and in-scope case types aren't finalized; also an open build-vs-buy question given SAR confidentiality obligations on any vendor with access to draft narratives |
| Development | Partial | 40% | B2's escalation logic is the harder half and needs the full 30-case validated sample, not just the two examples shown here; B1 is closer once the narrative structure and case-type scope are locked |
| Audit / regulator | No | 20% | No threat model yet for SAR confidentiality — who can access drafts, how access is logged, what happens if this tooling is raised in an exam. Of the gates here, this is the one that most needs to move first |

**Overall readiness: 30%.** Notably the lowest of the readiness scores across this set of examples, and that's intentional to show: the compliance stakes (fabrication risk, SAR confidentiality) make the safety threat model the actual gating item here — ahead of drafting quality, not behind it.
```

## Step 4 — The measurement plan is already attached

B1's threshold is 100% zero-fabrication — deliberately different in kind from a percentage accuracy target. There's no defensible "acceptable rate" of fabricated fact in a document filed with a regulator, and defaulting every threshold to "some high percentage" would have hidden that this one isn't actually negotiable.

## Step 5 — Readiness assessment

Shown inside the artifact above (30% overall) — the lowest of the four examples in this set. Not every domain clears BUILD-mode's bar at the same pace on the same axis: the blocking item here is a safety/confidentiality threat model, not a data problem or a scoping decision like the other three examples in this folder.

---

## Turn this into supporting artifacts

**Safety / threat-model artifact** (the gate this example is actually blocked on):
```
/ai-pm  Write the threat model for the SAR narrative drafting assistant.
        Cover who could see a draft narrative, what SAR confidentiality
        requires, and what evidence we'd need to show an examiner that
        access was controlled on any given date.
```
> Pulls from `references/safety-and-adaptation.md` §14 — its "what the safety section of a spec must contain" checklist (threat model, controls with honest limitations, residual risk and its named owner, adversarial test cases, audit evidence) is the general framework; the specific SAR-confidentiality content in this prompt comes from your own BSA program and legal team, not from the skill.

**Full AI feature PRD** (worth building out beyond the spec-by-example excerpt above, given how much of this feature's risk sits outside the behaviour spec itself):
```
/ai-pm  Turn the SAR narrative assistant spec into a full AI feature PRD.
        Pay particular attention to guardrails and unit economics — this
        runs against every alert that reaches investigation, so cost per
        outcome matters, and the guardrails section needs to hold up to
        an examiner reading it.
```
> Pulls from `assets/template-ai-feature-prd.md` — §7 (guardrails, safety and controls) and §15 (readiness assessment) are the sections most likely to change shape once the threat-model artifact above exists.

## Try REVIEW mode on a related document

```
/ai-pm  Review this SAR-drafting vendor's compliance whitepaper before it
        goes to our BSA officer for sign-off. Don't be generous: [paste]
```
> Expect REVIEW mode to probe specifically for whether the vendor's accuracy claims were validated against a zero-fabrication bar or a generic percentage — and whether the whitepaper says anything at all about SAR confidentiality and access control, which is exactly the gap this example's own readiness assessment flagged.

## Try LEARN mode for background

```
/ai-pm  Teach me about designing the "I don't have enough to answer"
        path for an AI feature. Use a regulated compliance example with
        real trade-offs.
```
> Directly relevant since B2's entire job is that escape-hatch behaviour — `references/failure-modes.md` §16.2's "confident wrong answers" entry is the specific failure mode this feature exists to prevent, and it's worth understanding in more depth than the spec excerpt alone gives you.

## Export to Jira

Save the fenced spec block from Step 3 as its own file and run:
```
python3 scripts/spec_to_jira_csv.py sar-narrative-spec.md
```
Two stories come out. B1's first golden example is marked `SME validated? No` — worth resolving before sprint planning, especially since B1's threshold (100% zero-fabrication, block-on-breach) is the least forgiving one in this entire set of examples.

---

## Takeaways

- The clearest signal in the original brief wasn't the backlog — it was "most worried about it making things up." Step 1 catching that as the priority, rather than treating it as one requirement among several, is what shaped B2 and the readiness bar.
- B1's threshold is 100%, not a high percentage — some domains genuinely don't have an "acceptable failure rate," and forcing every metric into the same percentage shape would have quietly hidden that.
- This example's overall readiness (30%) is the lowest in the set on purpose: the blocking gate is a safety/confidentiality threat model, not a data or scoping problem — worth noticing that different domains get blocked by different *kinds* of gaps, not just different amounts of work.
