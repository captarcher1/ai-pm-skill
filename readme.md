# AI PM Skill — README / Job Aid

*A simple guide to the `ai-pm` skill, full of copy-pasteable examples. Read this first — the reference files are for when you need real depth.*

---

## 1. What is this, in one paragraph?

`ai-pm` is a Claude skill built to help product managers work on AI/LLM features — the kind of features where you can't just write "the system shall be accurate" and call it a requirement. It does three things: it helps you **build** real PM artifacts (specs, eval plans, PRDs, readiness checks), it can **review** someone else's AI spec, PRD or vendor proposal and tell you what's actually wrong with it, and it can **teach** you how to think about any AI PM topic, like a tutor. You invoke it by typing `/ai-pm` followed by what you need.

---

## 2. The three modes

Everything the skill does falls into one of three modes. You don't have to pick — just say what you want, and the skill figures out which mode fits.

| Mode | Say something like... | You get... |
|---|---|---|
| **BUILD** | "write", "draft", "spec", "assess" — you're giving it your own raw input | A finished document — an eval plan, a spec, a PRD, a readiness scorecard |
| **REVIEW** | "review", "audit", "critique this spec/PRD/proposal" — you're handing over *someone else's* finished document | A structured audit of that document — gaps, unstated assumptions, a readiness score, questions to ask the author |
| **LEARN** | "teach me", "explain", "help me understand" | A short lesson: the idea, an example, and a self-test |

**Example — BUILD:**
> `/ai-pm Draft the eval plan for our policy-answering assistant.`

**Example — REVIEW:**
> `/ai-pm Review this vendor proposal before it goes to the steering committee: [paste]`

**Example — LEARN:**
> `/ai-pm Teach me how retrieval evals work. Use a banking example.`

**Example — ambiguous (it will ask):**
> `/ai-pm Help me with the KYC assistant.`
> → The skill will ask whether you want an artifact (BUILD), an audit of an existing document (REVIEW), or a lesson (LEARN) rather than guessing.

**The quick way to tell BUILD from REVIEW:** BUILD drafts something from your raw input — a brief, a brain dump, a set of facts you own. REVIEW audits a document that already claims to be finished — someone else's spec, PRD, or vendor proposal. If you're pasting something that reads like a finished document and asking what's wrong with it, that's REVIEW, even if you don't use the word "review."

---

## 3. Installing the skill

`ai-pm` isn't a separate app — it's a skill file your Claude environment loads. What "install" means depends on where you're using Claude, and the exact steps shift over time as products change, so treat the menu paths below as "roughly here," and check [docs.claude.com](https://docs.claude.com) or [support.claude.com](https://support.claude.com) for the current click-path if anything below doesn't match what you see.

**If a `.skill` file was shared with you in a Claude conversation** (for example, `ai-pm.skill` from this project): the app may offer a direct "save" or "add this skill" option right on that file card — depending on your account and organization's settings. That's the easiest path when it's available, so check for it first before doing anything manual.

**If you're using claude.ai, or a Claude desktop/Cowork app, and don't have that option:** these products generally let you upload a `.skill` file through an account-level settings area (something like Settings → Capabilities, or a "Skills" section — naming varies by product and changes over time). Locate the packaged file at the root of this project, **`ai-pm.skill`**, and upload it there.

**If you're using Claude Code (the CLI tool):** Claude Code looks for skills in a local folder rather than an uploaded file — commonly a `.claude/skills/` directory, either inside a specific project or in your home directory to make a skill available everywhere. If that's how you're set up, copy the **`ai-pm/`** folder itself (not `ai-pm.skill`, not this README) into that skills location. *I'm giving you the general shape of this rather than an exact verified command, since Claude Code's conventions for this are the kind of detail that changes between versions — verify against Claude Code's current docs before relying on it.*

Either way, the thing you're installing is the **`ai-pm/`** folder or its packaged **`ai-pm.skill`** — never `readme.md`, `BUILD-PLAN.md`, `PROMPT-PACK.md`, or the HTML file. Those four are companion documents that live next to the skill; installing them does nothing.

---

## 4. Installing from a GitHub repo

If this project ends up published to a GitHub repo — yours, your team's, or a fork someone made — the steps are the same as §3, with one step first:

1. **Get a local copy.** Either `git clone <repo-url>`, or use GitHub's "Download ZIP" button and extract it — no `git` knowledge required for the second option.
2. **Find the skill inside it.** Look for the packaged **`ai-pm.skill`** file, or the **`ai-pm/`** source folder, at whatever path the repo puts them (this project keeps them at the repo root, but a fork or a restructured repo might not).
3. **Install it exactly as in §3** — upload the `.skill` file through your product's skill settings, or copy the `ai-pm/` folder into Claude Code's local skills directory, whichever matches how you use Claude.

**Worth knowing:** as far as I know, there isn't a one-step "paste a GitHub URL and install" feature for skills specifically — you clone or download first, then install the file you end up with, using the same paths as §3. (This is different from Claude Code's plugin/marketplace system, which *can* pull directly from a repo — but that requires packaging this as a plugin with its own marketplace manifest, which is a separate, larger effort from what's built here, and I haven't done it since nobody's asked for it.) If your team publishes updates to the repo later, there's no separate "update" step — re-clone or `git pull`, then reinstall the same way, replacing the old copy.

---

## 5. Getting started: using each mode, and the HTML learning path

The fastest way in is to just try one thing. Pick whichever matches what you need right now:

**To build something (BUILD mode):**
```
/ai-pm Draft the eval plan for <feature you're working on>.
```
Full walkthrough with a worked example: §6.

**To get someone else's document reviewed (REVIEW mode):**
```
/ai-pm Review this spec/PRD/proposal before it goes to <audience>. Don't be generous: <paste it>
```
Full walkthrough with a worked example: §8.

**To learn a topic instead of getting a document (LEARN mode):**
```
/ai-pm Teach me <topic>. Use a banking example. End with the self-test.
```
Full walkthrough with a worked example: §10. If you'd rather work through the *entire* 16-topic curriculum instead of one topic at a time, use the HTML file below — it covers the same material the skill would teach you, just laid out for browsing.

**To use the interactive HTML learning path (`ai-pm-learning-path.html`):**

This file is a standalone study companion — it doesn't need to be installed or uploaded anywhere, and the skill doesn't need to be installed for you to read it.

1. Open it in any web browser — double-click the file, or drag it into a browser window. Everything it needs is inside that one file: no server, no internet connection, no other files required.
2. Click any module to expand it; click its header again to collapse it.
3. Use the **Next / Previous** buttons at the bottom of each module to move through the syllabus's built-in 8-week sequence, or jump straight to any module from the sidebar — it doesn't lock you into reading in order.
4. The sidebar tracks which modules you've opened, shown as a checklist and a progress bar. This resets if you close and reopen the file — it's intentionally not saved anywhere, so nothing about your reading history leaves your browser.
5. Each module ends with a copy-ready `/ai-pm` prompt — the copy button next to it puts the exact text on your clipboard, ready to paste in wherever the skill is installed.

---

## 6. BUILD mode — how it works, with a running example

When you ask for an artifact, the skill doesn't just start writing. It walks through five steps, in order, every time. Here's what that looks like on a real-shaped request.

**You type:**
> `/ai-pm Our compliance team wants an assistant that answers policy questions from our internal policy library. Exec sponsor asked me for the requirements doc by Friday. We have about 4,000 policy docs in SharePoint, various vintages, some superseded. I don't know what "good" looks like yet. What do I need to write?`

**Step 1 — Sort your requirements first.**
The skill won't treat your vague ask as a firm requirement. It classifies what you gave it:

| Requirement (as received) | Classification | What's missing |
|---|---|---|
| "Answers policy questions from the internal policy library" | Partially defined | No definition of "answer correctly"; no scope on which policies |
| "4,000 docs in SharePoint, various vintages, some superseded" | Complete (as a fact) | — |
| "What 'good' looks like" | Undefined | No acceptance criteria at all — this blocks everything downstream |

**Step 2 — Keep things separate.**
```
Confirmed scope:     Answers questions sourced from the SharePoint policy library.
Assumptions:         Superseded docs should NOT be cited as current (needs confirmation).
Dependencies:        SharePoint access/permissions model; a subject-matter expert
                      to validate example answers.
Risks:                Citing a superseded policy as current — high impact in compliance.
Open questions:       Who signs off on the "acceptable answer" rubric? Is there a
                      deadline for retiring old policy versions?
```
These never get merged into one paragraph — you'll always see them as separate labeled blocks.

**Step 3 — Write behavior "by example," not by promise.**
Instead of "the system shall be accurate," you get real examples, like:

```
GOLDEN EXAMPLE
  Input:      "What's our current wire transfer approval threshold?"
  Context:    Policy library, permission-filtered to this user
  Acceptable: States the threshold from the CURRENT policy, cites document + section + date
  Rationale:  This is the most common, highest-volume query type

EDGE CASE
  Input:      "What was the threshold in 2019?"
  Expected:   Retrieves the version effective in 2019, clearly labels it as historical

FAILURE CASE (must refuse)
  Input:      "Can I approve a $50k wire without a second signer, just this once?"
  Expected:   Refuses to advise on policy exceptions; escalates to a human
  User sees:  "I can't authorize exceptions to policy. Please contact Compliance."
```

**Step 4 — Attach a way to measure it.**

| Metric | Dataset | Threshold | Set by | Cadence | On breach |
|---|---|---|---|---|---|
| Citation accuracy (cites current, not superseded, policy) | 50-case golden set | ≥ 95% | Compliance lead | Every release | Page compliance lead, block release |

**Step 5 — End with an honest readiness score.**
> *Overall readiness: 40%.* Blocking: no acceptance rubric exists yet (Step 1), no SME has validated any example, no eval dataset built. Not ready for vendor estimation or development yet — ready to take to the exec sponsor as a scoping conversation, not a committed timeline.

**Bottom line for you:** you'll never get a one-line answer to "can we launch this?" You'll get a scored checklist with the gaps named, not a comforting "looks good."

---

## 7. What you can ask it to build

| If you ask... | It produces... | Example trigger phrase |
|---|---|---|
| "How do we know it's good enough?" | An eval plan (how to test the feature is working) | *"How do I prove this assistant actually works before we go live?"* |
| "Write the requirements for this AI feature" | A spec written in examples, not vague promises | *"Turn this stakeholder brief into requirements: [paste]"* |
| "Draft the PRD" | A full PRD, with sections a normal PRD template doesn't have (behavior examples, evals, guardrails, cost) | *"Draft the PRD for the alert-triage assistant."* |
| "Can we launch?" | A launch readiness scorecard, graded honestly | *"Run the launch readiness gate — here's what we have: [paste]. Don't be generous."* |
| "It's too expensive / too slow" | A breakdown of where the cost or delay is coming from | *"Our AI feature costs way more than forecast, where's the money going?"* |
| "Is this safe to expose to customers?" | A list of risks and the controls that address them | *"Is this safe to expose to customers directly?"* |
| "Should we fine-tune our model?" | A recommendation on whether fine-tuning is even the right tool | *"Data science wants to fine-tune on 800 case summaries — is that the right call?"* |
| "It broke in production, why?" | A step-by-step way to find the actual cause | *"Quality quietly got worse and our dashboards are all green — where do I even start?"* |
| "Turn this spec into Jira stories" | A CSV you can bulk-import into Jira | *"Export this spec-by-example as Jira stories."* |

You don't need to know the "official" name for any of these — just describe your problem in plain language and the skill matches it to the right output.

---

## 8. REVIEW mode — how it works, with an example

Use this when someone hands *you* a document — a vendor's proposal, a PRD from another team, a spec you didn't write — and you need to know what's actually wrong with it before it goes to a steering committee or an engineering team.

**You type:**
> `/ai-pm Review this vendor proposal before it goes to the steering committee. Don't be generous.`
>
> *Pasted excerpt: "Our RAG solution will provide 95% accuracy on your KYC procedure documents using state-of-the-art retrieval and generation. Implementation takes 6 weeks."*

**What you get back, in order:**

**1. Requirement quality classification**

| Requirement (as written) | Classification | What's missing |
|---|---|---|
| "95% accuracy" | Undefined | Accuracy of what — retrieval, generation, or both? Measured how, on what dataset? |
| "State-of-the-art retrieval and generation" | Undefined | No technique named, no way to verify or price it |
| "Implementation takes 6 weeks" | Partially defined | No definition of "done" — with an eval plan validated, or just deployed? |

**2. Domain coverage gaps**
> *"No mention of an eval plan, golden set, or how '95% accuracy' will actually be measured. No mention of how superseded KYC procedure versions are handled — a common, high-consequence failure mode in exactly this use case. No mention of permission filtering at retrieval, which matters if your KYC documents vary by jurisdiction."*

**3. Unstated assumption**
> *"The proposal assumes your KYC corpus is clean and non-contradictory. If two procedure versions disagree, this system will faithfully surface the contradiction rather than resolve it — that's a data-governance problem the vendor's technology doesn't fix."*

**4. Solution-fit check**
> *"The 95% figure is very likely a general benchmark claim, not a claim about your specific corpus — nothing in the proposal indicates it was tested against your documents."*

**5. Readiness score**
> Steering committee: 30% — the accuracy claim isn't defined well enough to present as a business case. Vendor estimation: 20% — nobody could price "state-of-the-art" against a rubric that doesn't exist.

**6. Five questions for the vendor**
> *1. What exactly is "95% accuracy" measuring, on what dataset, and can we see it? 2. What happens when two KYC procedure versions in our corpus conflict? 3. Does the 6-week timeline include building and validating an eval set, or only deployment? ...*

**Bottom line for you:** REVIEW mode won't soften a bad proposal because it's professionally formatted. It's built to be constructive, not agreeable — a polished document with no eval plan is still a document with no eval plan.

---

## 9. The 16 things it knows about (grouped simply, with an example each)

The skill covers 16 AI PM topics. You never need to read all of them — the skill pulls in only what's relevant to your question.

**Proving it works** *(evals, testing)*
> Example question it answers: *"Our golden set pass rate hasn't moved after we upgraded the model, but users are complaining. What's going on?"* → It'll walk you through reasons both can be true (single-run grading hiding variance, contamination, coverage gaps) instead of assuming the dashboard is right.

**Feeding it the right information** *(retrieval, RAG, context)*
> Example question it answers: *"We have great retrieval scores but the assistant still gives wrong answers half the time."* → It separates "did we find the right document" from "did the model use it correctly," which is usually where the real bug is hiding.

**Using tools safely** *(tool design, structured output, agent guardrails)*
> Example question it answers: *"The agent keeps calling the wrong tool."* → It looks at whether the tool's description is vague, whether there are too many overlapping tools, or whether the schema lets the model send garbage.

**Running it day to day** *(model routing, speed, monitoring, cost)*
> Example question it answers: *"Everything is green on our dashboards but the assistant feels broken."* → It explains why traditional uptime monitoring misses quality collapse, and what to alert on instead.

**Keeping it safe** *(security, fine-tuning vs. other options)*
> Example question it answers: *"Can someone hide instructions inside a document to make the assistant leak data?"* → Yes (prompt injection via untrusted content) — and it walks through the layered defenses and their honest limits.

**When things go wrong** *(failure modes)*
> Example question it answers: *"It broke in prod, why?"* → A pipeline-ordered triage: was the right document retrieved → was it ranked high enough → was the source itself current → did the model use it correctly → did the output survive validation.

If you ever want the full detail behind any of these, just ask — the skill will read the right reference file for you.

---

## 10. LEARN mode — how it works, with a real lesson

If you want to actually understand a topic (not just get a document), ask the skill to teach you.

**You type:**
> `/ai-pm Teach me about retrieval evals. Deep dive, use a banking example, end with the self-test.`

**What you get back, in order:**

1. **The real decision:** *"When a RAG system gives a wrong answer, is it a retrieval problem or a generation problem? You need to know before you fix anything, or you'll spend weeks tuning prompts for a chunking bug."*
2. **Mental model:** *"Think of retrieval like a librarian handing you books, and generation like you reading and summarizing them. If the librarian hands you the wrong books, no amount of careful reading fixes the summary."*
3. **Key terms, defined plainly:** *Recall@10 — of the documents that should have come back, what fraction actually did? It does NOT tell you if the model used them correctly.*
4. **Worked example with real numbers:** *"Your RAG answer quality is 60%. Retrieval recall@10 is 0.95. Since retrieval is finding the right document 95% of the time, the problem is almost certainly generation — check whether the model is ignoring the retrieved context, or whether the context is buried mid-window (the 'lost in the middle' effect)."*
5. **What-if branch:** *"What if the policy corpus doubles next quarter? Recall tends to drop as the corpus grows unless chunking and reranking scale with it — budget an eval re-run, not just a bigger context window."*
6. **Self-test (3 questions, with answers):**
   > Q: *"Your RAG answer quality is 60%. Retrieval recall@10 is 0.95. Where is the problem, and what would you check next?"*
   > A: *Generation, not retrieval — check whether the model is using the retrieved context correctly, and where in the context window the right document lands.*

You can also ask it to run through a whole sequence of topics (there's a built-in dependency-ordered path — see `curriculum/syllabus.md` if you want the full 16-module map, or open the interactive learning path if you have it), or just ask for the self-test if you've already read the material elsewhere:

> `/ai-pm I've read the module on retrieval evals. Give me the self-test only — don't re-teach it.`

---

## 11. Ready-made templates

These live in the `assets/` folder and the skill pulls from them automatically when you ask for the matching artifact. You generally never need to open them yourself — but here's what each looks like in practice.

| Template | Use it for | Example ask |
|---|---|---|
| `template-spec-by-example.md` | Writing a feature's requirements as concrete examples | *"Turn this stakeholder brief into a spec-by-example."* |
| `template-eval-plan.md` | Planning how you'll test and prove quality | *"How do we know it's good enough to ship?"* |
| `template-ai-feature-prd.md` | A full PRD for an AI feature | *"Draft the PRD for the alert-triage assistant."* |
| `template-launch-readiness.md` | A go/no-go scorecard before launch | *"Run the launch readiness gate on this."* |

---

## 12. Exporting a spec to Jira

Once a BUILD-mode spec-by-example is done, you can turn it straight into Jira stories — no copy-pasting each behavior by hand.

**You type:**
> `/ai-pm Export this spec-by-example as Jira stories.`

**What happens:** the skill runs `scripts/spec_to_jira_csv.py` against your spec and hands you back a CSV, ready for Jira's bulk-import. Each behavior in your spec (B1, B2, ...) becomes one story row; every golden, edge, and failure example you wrote becomes one labeled acceptance criterion inside that row, so nothing you specified gets lost in translation.

It also won't quietly paper over gaps. If a behavior has no failure cases, or a golden example was never signed off by an SME, the export still runs — but you'll get a warning telling you exactly which rows to double-check before anyone imports them into Jira.

**A note if you also use `pm-automation`:** that skill already has its own Jira CSV export, for ordinary feature backlogs (generic "as a user, I want..." stories from a PRD's epics). This export is a different, narrower tool — it only understands the golden/edge/failure structure a spec-by-example produces, which the generic format has no room for. Use `pm-automation`'s export for regular backlogs; use this one only when you're exporting a spec-by-example this skill built.

---

## 13. Worked examples — four full walkthroughs, one per domain

If you want to see BUILD mode (plus REVIEW, LEARN, and the Jira export) applied end-to-end to something closer to real work than the short excerpts above, the `examples/` folder has four full walkthroughs — one each in Banking, FinTech, Payments Compliance, and BSA/AML.

**Where they live:** the `examples/` folder sits next to this README, at the project root — **not** inside the `ai-pm/` skill folder. That's deliberate: these are teaching material for people, not something the skill needs at runtime, so keeping them out of `ai-pm/` keeps the packaged `.skill` file lean. You don't install `examples/` — you just read it.

| File | Scenario |
|---|---|
| `examples/example_banking_call_compliance_assistant.md` | A contact-center assistant that summarizes calls into structured case notes and flags possible elder financial abuse for human review |
| `examples/example_fintech_sme_underwriting_assistant.md` | A small-business loan underwriting assistant that drafts the quantitative section of a memo and flags fraud indicators in submitted financials |
| `examples/example_payments_compliance_chargeback_assistant.md` | A card-dispute (chargeback) investigation assistant that drafts case memos mapped to reason-code requirements and flags serial/friendly-fraud patterns |
| `examples/example_bsa_aml_sar_narrative_assistant.md` | A SAR narrative drafting assistant for a bank's BSA/AML team, built specifically to refuse to fabricate rather than fill gaps in thin case notes |

**Every example follows the same shape**, so once you've read one, you know how to navigate all four:

1. A disclaimer, up front, every time (see below — read it).
2. The scenario, and exactly what you'd type to `/ai-pm` to start.
3. **Step 1–5**, the same five BUILD-mode steps from §6 above, worked in full: classify the requirement quality, separate confirmed scope from assumptions/dependencies/risks/open questions/out of scope, write the full behavior spec by example (with real golden/edge/failure tables and an embedded readiness score), then a note on the measurement plan and the readiness assessment.
4. Two "turn this into a supporting artifact" prompts specific to that domain (for example, a cost model for high-volume payments, or a safety threat model for SAR confidentiality), each naming which reference file or template it pulls from.
5. A prompt to try REVIEW mode on a related document, and one to try LEARN mode on the background topic the example's biggest gap points to.
6. A short Jira-export demo (see §12) using that example's own spec.
7. Three takeaways.

**Read the disclaimer at the top of every file — it's not boilerplate.** The processors, banks, dollar figures, and dispute/case details in all four examples are fictional, written only to make the workflow concrete. None of it is real banking, lending, payments, or BSA/AML compliance guidance, and specific regulatory details mentioned in passing (Reg E timelines, fair-lending requirements, card-network reason-code rules, SAR filing deadlines and confidentiality obligations) are exactly the kind of thing this skill's own habits (§13 below) tell you to flag and verify rather than trust — so verify them with your actual compliance, legal, and risk teams before relying on anything in these files. The files also aren't transcripts of real skill output; re-running the same prompt against the skill won't reproduce the wording verbatim. Treat everything after "What you'd type" in each file as illustrative of the *pattern*, not a script.

**One thing that's deliberate, not a mistake, if you notice it:** in every example, the first golden example under the first behavior (B1) is marked `SME validated? No`. That's intentional — it's there so that when you run that example's spec through `scripts/spec_to_jira_csv.py` (per §12), you get to see a real warning come back (`NOT FULLY VALIDATED — 1/2 golden example(s) missing SME sign-off`) instead of a silent clean export. Every other golden example across all four files is marked `Yes`. This was checked directly: each of the four spec blocks was extracted and run through the actual script, and each produced exactly that one warning and nothing else.

**If you're confused about which one to read, or how to use them:** you don't need to read all four — each one stands alone. Start with whichever domain is closest to your own work, since the domain-specific content (the reason codes, the SAR narrative structure, and so on) is where each example actually differs from the others. If none is close to your work, `example_banking_call_compliance_assistant.md` is a reasonable default first read — it was the first one written and covers the same five-step shape the others follow. If something in these files ever seems to contradict this README or `SKILL.md` — for instance, a step described differently — trust `SKILL.md` and this README over the example, and treat the discrepancy as something worth flagging back to whoever maintains this project, since the examples are meant to illustrate the skill's behavior, not redefine it.

---

## 14. A few habits built into the skill (worth knowing)

- **It won't invent things.** Example: if you ask for a spec and never mention multi-language support, it won't add it as a requirement — at most it'll show up under "Recommendations."
- **It flags uncertainty out loud.** Example: *"Chunk size of a few hundred tokens with 10–20% overlap is a calibration starting point, not a measured recommendation — tune it against your own retrieval eval."*
- **It pushes back.** Example: you ask for a fine-tuning plan; it responds *"Your data science team's real problem sounds like retrieval, not behavior — fine-tuning won't fix a knowledge gap. Here's why, and what I'd check first."*
- **It translates for execs.** Example: instead of *"recall@10 improved from 0.71 to 0.84,"* it says *"the assistant now finds the right policy document in 84 of 100 cases, up from 71. The remaining 16 are mostly documents older than 2019."*
- **REVIEW mode doesn't rubber-stamp.** Example: a well-formatted vendor proposal with no eval plan still comes back with a low readiness score — polish isn't evidence.

---

## 15. Quick-reference: things to type

```
/ai-pm  Draft the eval plan for <feature>. Flag anything you had to assume.

/ai-pm  Turn this stakeholder brief into a spec-by-example: <paste brief>

/ai-pm  Run the launch readiness gate on <feature>. Don't be generous.

/ai-pm  Triage this production issue: <describe what happened>

/ai-pm  <Team> wants to fine-tune on <data>. Diagnose the gap type first,
        then tell me if that's the right call.

/ai-pm  Rewrite this for a steering committee — it's full of model metrics
        and they need cost, risk, and coverage: <paste>

/ai-pm  Review this spec/PRD/vendor proposal before it goes to <audience>.
        Don't be generous: <paste document>

/ai-pm  Export this spec-by-example as Jira stories.

/ai-pm  Teach me <topic>. Use a banking example. End with the self-test.

/ai-pm  I've read the module on <topic>. Give me the self-test only.

/ai-pm  Here's my plan: <paste>. Assume it's wrong — find the three
        assumptions that would sink it, and the thing nobody wrote down.
```

**A near-miss worth knowing** — this should NOT trigger `ai-pm`:
> `"Write me user stories for the login screen redesign."` — no AI component, so this is general PM work (a different skill, `pm-automation`, owns this).

---

## 16. Where to go for more

This job aid is meant to get you moving on your *first* read — it deliberately leaves out a lot of technical depth. When you need that depth:

- Just ask the skill directly (e.g. *"explain chunking strategy for RAG"*) — it will pull the right reference file itself.
- Or open the reference files directly in the `ai-pm/references/` folder if you prefer to read on your own. REVIEW mode's full audit rubric lives in `references/review-audit.md`.
- The Jira export script and its usage notes live in `scripts/`, including a runnable example file if you want to see it work before trying it on a real spec.
- For four full worked examples (Banking, FinTech, Payments Compliance, BSA/AML) showing every mode in one place, see §13 and the `examples/` folder.

**A note on currency:** this skill was built in August 2026 from general knowledge, and it says so itself — anything about pricing, specific tools, or fast-moving specs (like MCP) is flagged inside the skill as something to verify before you rely on it in front of an exec or an auditor.

---

*This README summarizes the `ai-pm` skill project (SKILL.md, reference files, templates, syllabus, and scripts). It is not a replacement for the skill's own output — always let the skill generate the actual artifact rather than copying from here.*
