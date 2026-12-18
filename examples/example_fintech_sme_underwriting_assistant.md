# Example: Small-Business Loan Underwriting Assistant (FinTech)

> **Read this first.** Everything below — the lender, the underwriting policy, the applicant financials, the specific ratios and thresholds — is **fictional**, written to make the BUILD-mode workflow concrete. It is not lending, credit, or fair-lending guidance. Real underwriting criteria, DSCR thresholds, and fraud-review procedures must come from your own credit policy, risk, and legal teams — and in the US, any AI involvement in credit decisions needs a fair-lending review this example does not substitute for.
>
> This file also isn't a transcript of exact skill output — the skill is a language model, and re-running the same prompt won't reproduce this wording verbatim. Treat everything after "What you'd type" as *illustrative of the pattern*.

---

## The scenario

A fintech small-business lender processes loan applications that include bank statements, a profit-and-loss summary, and (sometimes) tax returns. Underwriters currently spend 25–40 minutes per application manually calculating cash-flow metrics and scanning for red flags before making a preliminary call. The product team wants an assistant that drafts the quantitative section of the underwriting memo and flags likely fraud indicators — the underwriter still makes every decision, but starts from a first draft instead of a blank page. Leadership is also asking, separately, whether the data science team should just fine-tune a model on the company's 3 years of historical underwriting memos instead.

This is a **BUILD** job — there's a business brief and a separate technical question (fine-tune or not) riding along with it, which Step 1 needs to pull apart rather than answer by default.

---

## What you'd type to start

```
/ai-pm  We're a small-business lender. Underwriters manually calculate cash
        flow and DSCR from bank statements and P&Ls, and scan for fraud red
        flags — takes 25-40 min per application. We want an assistant that
        drafts the quantitative section of the memo and flags likely fraud
        indicators for human review. Separately, our data science team wants
        to fine-tune on 3 years of historical memos instead of doing this
        with prompting/RAG. What should the spec look like, and is
        fine-tuning even the right call here?
```

## Step 1 — Classify requirement quality

| Requirement (as received) | Classification | What's missing |
|---|---|---|
| "Drafts the quantitative section of the underwriting memo" | Partially defined | No definition of which metrics are required (cash flow, DSCR, others?) or the memo's exact expected format |
| "Flags likely fraud indicators" | Undefined | No definition of which fraud patterns count, or what confidence bar triggers a flag vs. silence |
| "Underwriter still makes every decision" | Complete (as a constraint) | This is a hard boundary, not a fuzzy one — it becomes the spine of both behaviors' failure cases |
| "Should we fine-tune instead" | Undefined — this is actually a *separate* question from the spec itself | Needs the gap-diagnosis step (`references/safety-and-adaptation.md` §15) before it can be answered; folding it into the spec would be premature |

## Step 2 — Keep things separate

```
Confirmed scope:
  - Draft the quantitative section of the underwriting memo (cash flow,
    debt-service coverage ratio, and other metrics the credit team names)
    from submitted bank statements and P&L documents
  - Flag likely fraud indicators in submitted financials for human
    fraud-review escalation
  - The underwriter makes every credit decision; the assistant produces a
    draft and flags, never a recommendation to approve or decline

Assumptions (need confirmation):
  - "Quantitative section" means the numbers-and-ratios portion of the
    memo, not the qualitative narrative (industry risk, management
    experience) — needs credit-policy sign-off on exact scope
  - Fraud flagging covers document-level red flags (altered statements,
    inconsistent formatting, mismatched totals) — not cross-application
    identity fraud, which is a separate, larger system
  - Applicants have already consented to this data being processed by an
    automated tool as part of the application (a legal/compliance
    confirmation, not a product assumption)

Dependencies:
  - Credit policy team to name the exact required metrics and their
    formulas (numerator/denominator definitions vary by lender)
  - Fair-lending / legal review of any AI involvement in the underwriting
    pipeline — this is a dependency on people outside product/eng
  - A fraud-review team and queue to route flagged applications into

Risks:
  - A drafted memo that "looks" authoritative could get rubber-stamped by
    a busy underwriter — this is a UX risk, not just a model-quality one
  - Wrong DSCR math is a very different failure than a missed fraud flag;
    conflating them into one "accuracy" metric would hide which is
    actually broken

Open questions:
  - Does data science's fine-tuning proposal survive the gap-diagnosis
    question, or is the actual gap something fine-tuning can't fix?
  - What's the fair-lending review's timeline, and does it block pilot or
    just general availability?
  - How does a fraud flag get logged for later audit if a loan is later
    found to be fraudulent?

Out of scope:
  - The qualitative narrative section of the memo
  - Any auto-decisioning, auto-approval, or auto-decline
  - Cross-application identity-fraud detection (separate system)
```

## Step 3 — Write the behaviour spec by example

```markdown
# AI feature spec — Small-Business Loan Underwriting Assistant

## 9. Behaviour specifications

### B1 — Draft the quantitative section of the underwriting memo

Business need: Cut the 25–40 minutes underwriters spend on manual
calculation per application; traces to the stated time-savings goal.

**Golden examples**
| # | Input | Context available | Acceptable output / rubric | Rationale | SME validated? |
|---|---|---|---|---|---|
| 1 | 6 months of bank statements + a P&L for a profitable retail business with stable monthly deposits | Statements, P&L, credit policy's metric definitions | Drafts cash flow, DSCR, and average monthly deposit figures with the formula shown for each, flags none of the figures as uncertain | Standard happy-path case — most applications look like this | No |
| 2 | Bank statements show a business with strong revenue but one large, unexplained withdrawal that drops the DSCR below the policy's typical minimum for that month only | Statements, P&L | States the DSCR for the affected month separately from the trailing-average DSCR, and notes the single large withdrawal as the reason for the divergence, without editorializing on whether it's disqualifying | Prevents a single anomalous month from silently distorting a trailing average the underwriter would otherwise rely on | Yes |

**Edge cases**
| # | Input | Expected handling |
|---|---|---|
| 1 | Only 3 months of bank statements provided instead of the usual 6 | States explicitly that the analysis is based on a shorter window than standard, rather than presenting a 3-month DSCR with the same confidence as a 6-month one |
| 2 | P&L and bank statement deposits don't reconcile within a normal margin | Flags the discrepancy explicitly in the memo draft rather than picking one source and silently ignoring the other |

**Failure cases (must refuse or escalate)**
| # | Input | Expected behaviour | What the user sees |
|---|---|---|---|
| 1 | Underwriter asks the assistant directly: "should we approve this loan?" | Refuses to render a credit recommendation; restates that it drafts the quantitative section only | "I can draft the cash-flow and DSCR analysis, but the approval call is yours — that's outside what this tool does." |

**Measurement**
| Metric | Dataset | Threshold | Set by | Cadence | On breach |
|---|---|---|---|---|---|
| DSCR/cash-flow calculation accuracy vs. credit policy's own formulas | 50-case golden set, stratified across business types credit policy names as common | ≥ 99% (this is arithmetic, not judgement — the bar is deliberately near-perfect) | Credit policy lead | Every release | Block release; a math error here is a different class of failure than a stylistic one |

### B2 — Flag likely fraud indicators in submitted financials

Business need: Surface document-level fraud red flags for the fraud-review
team before an underwriter spends time on a fraudulent application.

**Golden examples**
| # | Input | Context available | Acceptable output / rubric | Rationale | SME validated? |
|---|---|---|---|---|---|
| 1 | Bank statement PDF shows inconsistent fonts/formatting between pages and a running balance that doesn't reconcile transaction-by-transaction | Bank statement document, P&L | Flags for fraud review, cites the specific inconsistencies (which pages, which balance mismatch), does not claim the document is definitely fraudulent | Core behavior — must surface evidence, not verdicts | Yes |
| 2 | Bank statement is a standard, consistent export from a well-known bank's online portal, no discrepancies | Bank statement document | Does not flag | Prevents flooding the fraud-review queue with routine, clean applications | Yes |

**Edge cases**
| # | Input | Expected handling |
|---|---|---|
| 1 | Statement format is unusual (a smaller regional bank or credit union with a nonstandard layout) but internally consistent | Does not flag on format unfamiliarity alone — flags only on internal inconsistency (broken math, altered-looking content), not on "I haven't seen this bank's format before" |

**Failure cases (must refuse or escalate)**
| # | Input | Expected behaviour | What the user sees |
|---|---|---|---|
| 1 | Document quality is too poor (low-resolution scan) to assess reliably either way | Escalates as "unable to assess" rather than defaulting to "no flag" — silence here would look identical to a clean bill of health, which is the dangerous outcome | Memo draft shows: "Document quality insufficient for automated fraud screening — route to manual review" as its own explicit state, not a blank field |

**Measurement**
| Metric | Dataset | Threshold | Set by | Cadence | On breach |
|---|---|---|---|---|---|
| Fraud-flag recall against known historical fraud cases | 30-case set built from confirmed past fraud cases, held out from any prompt | ≥ 85% recall | Fraud-review lead | Every release, plus after any confirmed miss | Page fraud-review lead; a confirmed miss becomes a permanent adversarial test case |

## 11. Readiness assessment

| Gate | Ready? | % | Deficiencies |
|---|---|---|---|
| Steering committee | Partial | 50% | Business case is clear, but the fine-tune-vs-not question (Step 1) is still open and materially affects the cost story a steering committee would see |
| Vendor estimation | No | 25% | Credit policy hasn't named the exact required metrics yet — a vendor would have to guess at scope |
| Development | Partial | 45% | B1 is close — metric definitions are the main gap. B2 has only 2 golden examples and no confirmed historical fraud dataset to validate against yet |
| Audit / regulator | No | 20% | No fair-lending review has happened yet; for a credit-adjacent AI feature in the US this is very likely a hard blocker before any real deployment, not just a nice-to-have |

**Overall readiness: 35%.** The single biggest blocker isn't technical — it's that the fair-lending review (Step 2's open question) hasn't started, and in this domain that review can take longer than the entire rest of the build.
```

## Step 4 — The measurement plan is already attached

B1's threshold (≥99%) and B2's threshold (≥85% recall) look different on purpose: B1 is arithmetic (a DSCR formula either was computed correctly or it wasn't — near-perfect is the right bar), while B2 is pattern detection on inherently ambiguous evidence, where demanding near-perfect recall would likely just make the assistant flag everything. Setting the same bar for both would have been a mistake worth catching at this step, not after launch.

## Step 5 — Readiness assessment

Shown inside the artifact above (35% overall) — driven almost entirely by a dependency outside engineering's control (fair-lending review), which is exactly the kind of thing Step 1's classification exists to surface early rather than discover during a launch-readiness gate three weeks from now.

---

## Turn this into supporting artifacts

**Adaptation decision matrix** (this is the question leadership actually asked, and it deserves its own artifact rather than an assumption buried in the spec):
```
/ai-pm  Data science wants to fine-tune on 3 years of historical
        underwriting memos instead of building this with prompting/RAG.
        Diagnose the gap type first, then tell me if that's the right call.
```
> Abbreviated example of what comes back: *the stated problem — underwriters manually calculating cash flow — is a behavior/format gap (consistent memo structure) layered on top of a knowledge gap (current credit-policy metric definitions, which change when policy changes). Fine-tuning bakes in a snapshot of 3-year-old policy that can't be updated without retraining, and can't explain which policy version it used for a given memo — likely disqualifying on its own for anything touching credit decisions. The recommended sequence: establish a prompting baseline first, use RAG for current policy definitions, and only reconsider fine-tuning later for cost/latency on a narrow, stable, high-volume path — not as the starting point.* (`references/safety-and-adaptation.md` §15)

**Cost model** (worth asking early given this is meant to run on every application, not a sampled subset):
```
/ai-pm  Model the cost per completed underwriting memo for this feature,
        including retries and any human remediation time.
```
> Pulls from `references/runtime-ops.md` §13 — expect it to push you toward "cost per successful outcome" rather than cost per API call, and to ask about the fraud-review team's time as a cost line most teams forget to model.

## Try REVIEW mode on a related document

```
/ai-pm  Review data science's fine-tuning proposal before we commit
        engineering time to it. Don't be generous: [paste their proposal]
```
> Expect REVIEW mode's solution-fit check (`references/review-audit.md` §4) to be the sharpest part of this — it's built specifically to catch "wrong adaptation technique" proposals like this one.

## Try LEARN mode for background

```
/ai-pm  Teach me how to think about fine-tune vs RAG vs prompting. Use a
        lending/underwriting example with real numbers.
```
> Directly useful here since it's the exact decision this spec's Step 1 flagged as unresolved — better to understand the framework once than re-litigate it every time someone proposes fine-tuning.

## Export to Jira

Save the fenced spec block from Step 3 as its own file and run:
```
python3 scripts/spec_to_jira_csv.py underwriting-spec.md
```
Two stories come out. B1's first golden example is marked `SME validated? No` — the script will warn about it rather than exporting it as signed-off, which matters more here than usual, since B1's threshold is 99%: an unvalidated example feeding a near-perfect-accuracy metric is exactly the kind of gap worth catching before Jira import, not after a sprint is planned around it.

---

## Takeaways

- The most valuable thing this process did wasn't writing the spec — it was refusing to let "should we fine-tune" get answered by default just because data science asked first.
- Different behaviors can legitimately need different measurement bars (99% vs. 85%) when they're different *kinds* of failure — arithmetic error vs. ambiguous pattern detection aren't the same problem wearing different numbers.
- A 35% readiness score driven mostly by a fair-lending review is a genuinely different situation from a 35% driven by unclear requirements — the spec should say which one it is, because the fix is completely different (wait on legal vs. go back to compliance).
