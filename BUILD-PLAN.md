# Build plan — reusable `ai-pm` Claude skill

Author: Pranay | Date: 2026-08-10, updated 2026-08-15 | Status: v0.3 — worked examples added (Banking, FinTech, Payments Compliance, BSA/AML) and `readme.md` updated to explain them; `ai-pm.skill` unchanged since the examples live outside it (see §8); behavioural testing (phase 4) and trigger optimisation (phase 5) still not run

See §7 for what changed in v0.2, §8 for v0.3.

---

## 1. What was confirmed vs. assumed

Per your rules, these are kept apart.

### 1.1 Confirmed (from your brief and answers)

| # | Confirmed |
|---|---|
| C1 | The skill covers the 16 domains you listed, unchanged |
| C2 | Purpose is **produce AI PM artifacts** + **tutor/curriculum** |
| C3 | Packaging is **one skill + reference files**, not a plugin of sub-skills |
| C4 | Deliverables this session: plan, prompt pack, and a full build |
| C5 | Category `ai-related`; output under `\outputs\ai-related\ai-pm-skill\` |
| C6 | Your global rules (uncertainty flagging, no invented sources, scope discipline, readiness %) apply to the skill's own behaviour, not only to my responses |

### 1.2 Assumptions I made — confirm or correct

| # | Assumption | Impact if wrong |
|---|---|---|
| A1 | Primary use is **your own work**, not distribution to a PM team | If it's for a team, it needs a house-style section, worked examples from your actual products, and onboarding notes |
| A2 | Domain examples should be **banking / compliance / risk** | Generic examples would be blander but more portable |
| A3 | You want the skill to **challenge the request**, not just execute it | If you want pure execution speed, the challenge step adds turns |
| A4 | "Review/critique gate" wasn't selected, but your rule 13 mandates readiness assessment — so I folded a readiness gate into BUILD mode rather than making it a third mode | If you want a standalone audit mode that takes someone else's spec and tears it apart, that's a separate addition |
| A5 | You'll run the eval loop yourself (prompts provided) rather than have me spawn 12 subagents now | If you want me to run it, that's a follow-up session |
| A6 | British/neutral spelling in the skill body is fine | Trivial to change |

### 1.3 Dependencies

| # | Dependency | Owner |
|---|---|---|
| D1 | `skill-creator` skill for testing, description optimisation and packaging | Installed already |
| D2 | Real work artifacts (a spec you've written, an incident, a cost model) to test against | You |
| D3 | An SME or engineer to sanity-check the technical claims in the reference files | You |

### 1.4 Risks

| # | Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|---|
| R1 | **Content decay.** Model capabilities, MCP spec, pricing, provider features move on a months-long cycle. Parts of the reference files will be stale within two quarters | High | Medium | Every version- or price-specific claim carries a "verify current" flag; schedule a quarterly review; the skill instructs itself to flag staleness |
| R2 | **Undertriggering.** Claude tends not to invoke skills for tasks it thinks it can handle | Medium | High | Description is deliberately pushy and lists non-obvious trigger phrases; run description optimisation once the content is stable |
| R3 | **Overtriggering** on general PM work that has nothing to do with AI | Medium | Low | Negative test cases in the trigger eval set |
| R4 | **My own accuracy.** I wrote 16 domains of technical content from training knowledge. Some of it is standard and safe; some is judgement dressed as fact | Medium | High | See §5 — every claim is tiered by confidence, and the low-confidence ones are listed for you to verify |
| R5 | **Size creep.** Reference files grow until they're not worth loading | Medium | Medium | SKILL.md stays a router; reference files capped around 250 lines each |
| R6 | Overlap with your existing `pm-automation` skill causes trigger collisions | Low | Medium | `pm-automation` owns PRD/epic/story generation for general PM; `ai-pm` owns AI-specific behaviour. Test both descriptions together in the trigger eval |

### 1.5 Open questions (remaining)

| # | Question | Blocks |
|---|---|---|
| Q1 | Is this for you alone or for a team? | Whether to add house-style and onboarding sections |
| Q3 | Should the skill know your actual product context (systems, vendors, regulators in scope)? That would make outputs far sharper and makes the skill non-shareable | Content of a `context/` file |
| Q5 | Which real artifact do you want to test it on first? | Eval set design |

### 1.5a Resolved since v0.1

| # | Question | Resolution | Date |
|---|---|---|---|
| Q2 | Do you want a standalone REVIEW mode that audits someone else's AI spec? | Yes — built. Third mode added to `SKILL.md` (~14 lines, router-only), full rubric in new `references/review-audit.md`. Reuses the six reference files' existing `§PM checklist` sections as the domain-coverage-gap mechanism rather than duplicating content | 2026-08-14 |
| Q4 | Do you want CSV/Jira export like `pm-automation` has? | Yes — built, as a separate script, not a duplicate. Checked `pm-automation`'s SKILL.md first (per the original prompt's instruction): it exports generic epic/story CSVs with no field for golden/edge/failure examples or SME-validation status, so a new script was warranted rather than reusing it. `scripts/spec_to_jira_csv.py`, unit-tested against a real example file (parsing, missing-section warnings, `--strict` mode, missing/empty-file handling) | 2026-08-14 |

Q2 and Q4's resolution doesn't touch Q1, Q3 or Q5 — those still block what they always blocked.

### 1.6 Out of scope

- Writing code, model training pipelines, or eval harness implementation
- Vendor selection or tool recommendations
- Anything tied to a specific provider's current pricing or model lineup
- Replacing `pm-automation` for general PRD/story generation

---

## 2. The design decision that mattered most

**Spec-by-example is the spine, not one of sixteen topics.**

Fifteen of your topics are techniques. One — spec-by-example — is a change in how a PM writes a requirement, and it's the one that makes the other fifteen usable. Evals need examples. Guardrails need failure cases. Readiness gates need thresholds tied to concrete behaviours.

So the skill is built as: *define behaviour by example → prove it with evals → control it in production*. The 16 topics slot into that spine rather than sitting as a flat encyclopedia. A flat encyclopedia is what most "AI PM guide" content is, and it's why none of it changes how anyone works.

**Second decision: 6 reference files, not 16.** Progressive disclosure works on *what gets read together*. Retrieval evals are useless without evals. Caching is a context-budget decision. Cost and latency share the same instrumentation. Grouping by co-usage means one file read per task instead of four.

---

## 3. What was built

```
ai-pm-skill/
├── BUILD-PLAN.md            ← this file
├── PROMPT-PACK.md           ← the prompts
├── readme.md                ← simple-language job aid, added v0.2, §13 "Worked examples" added v0.3
├── ai-pm-learning-path.html ← interactive LEARN-mode curriculum, added v0.2
├── ai-pm.skill               ← packaged skill, repackaged v0.2, unchanged in v0.3 (see §8)
├── examples/                 ← four full BUILD-mode walkthroughs, added v0.3 — kept OUTSIDE ai-pm/
│   ├── example_banking_call_compliance_assistant.md
│   ├── example_fintech_sme_underwriting_assistant.md
│   ├── example_payments_compliance_chargeback_assistant.md
│   └── example_bsa_aml_sar_narrative_assistant.md
└── ai-pm/                   ← the skill (source of truth; ai-pm.skill is built from this)
    ├── SKILL.md             (router: 3 modes — BUILD, REVIEW, LEARN — domain index, honesty rules)
    ├── references/
    │   ├── evals.md                    topics 1, 2, 3
    │   ├── retrieval-and-context.md    topics 4, 5, 10
    │   ├── tools-and-agents.md         topics 6, 7, 8
    │   ├── runtime-ops.md              topics 9, 11, 12, 13
    │   ├── safety-and-adaptation.md    topics 14, 15
    │   ├── failure-modes.md            topic 16
    │   └── review-audit.md             REVIEW mode's full rubric — added v0.2
    ├── curriculum/
    │   └── syllabus.md      (dependency-ordered 16-module sequence + self-test design)
    ├── assets/
    │   ├── template-spec-by-example.md
    │   ├── template-eval-plan.md
    │   ├── template-ai-feature-prd.md
    │   └── template-launch-readiness.md
    └── scripts/              ← added v0.2
        ├── spec_to_jira_csv.py   spec-by-example → Jira bulk-import CSV
        ├── README.md             usage notes, incl. why this isn't pm-automation's export
        └── example-input.md      runnable example for trying the script
```

Design choices baked into SKILL.md:

- **Three modes**, BUILD, REVIEW and LEARN, selected from the user's verb — REVIEW added v0.2 (§7)
- **BUILD is a 5-step workflow**: classify requirement quality → trace → spec by example → attach measurement → readiness assessment. Steps 1, 2 and 5 come directly from your rules 8, 15, 17 and 13
- **REVIEW reuses BUILD's requirement-quality taxonomy and the four readiness gates**, and audits a document against the six reference files' own `§PM checklist` sections rather than a separate rubric duplicating that content
- **Six-block LEARN module shape** so teaching is consistent and always starts from a decision, not a definition
- **An honesty section that overrides helpfulness**, because AI PM content is unusually full of confident-sounding numbers from someone's blog post
- **An exec-translation section**, since the failure mode for AI PMs at your level is presenting model metrics to people who need cost, risk and coverage

---

## 4. Build phases

| Phase | What | Status |
|---|---|---|
| 0 | Scope, clarify, decide packaging | Done |
| 1 | SKILL.md router + 6 reference files + 4 templates + syllabus | Done (v0.1) |
| 1a | REVIEW mode + `references/review-audit.md` + Jira export script + job aid/HTML updates | Done (v0.2, 2026-08-14) — resolves Q2/Q4, see §7 |
| 2 | **Your review pass** — technical accuracy, missing domains, tone | Next, needs you. Now also covers the v0.2 additions, which haven't had this pass either |
| 3 | Add real context: your products, regulators, vendors, house style | Blocked on Q1/Q3 |
| 4 | Behaviour evals — 3–5 realistic prompts, run with/without skill, review outputs | Prompts in PROMPT-PACK §3. **Still not run** — this is prose/LLM-behaviour testing, and it's distinct from the Jira script's own unit tests (done, §7) |
| 5 | Trigger optimisation — 20 should/shouldn't-trigger queries, run the optimiser | PROMPT-PACK §4. Still not run — should now also probe REVIEW-vs-BUILD triggering (§1, the "tell" the skill uses) alongside the original should/shouldn't set |
| 6 | Package as `.skill` and install | **Packaging done** (v0.2, via skill-creator's `package_skill.py`, validated clean). Install into your account is still a step only you can do |
| 7 | Quarterly staleness review | Not due yet — first review should be scheduled off the 2026-08-10 build date, not the v0.2 date, since most of the content is unchanged |

Realistic effort: phase 2 is 60–90 minutes of your reading (now a bit more, given the v0.2 additions). Phases 4–6 are one working session with Claude; phase 6's packaging step is now done, so that session is now really phases 4–5.

---

## 5. Source confidence — read this before quoting anything externally

Per your rule 1 and 3, here is what I'm confident about and what I'm not.

**High confidence (standard, well-established):**
- IR metrics: recall@k, precision@k, MRR, nDCG — standard information retrieval, definitions stable
- Prefill vs decode, TTFT, streaming mechanics — standard transformer inference behaviour
- Idempotency and retry-safety classification — standard distributed systems practice
- The structure of the RAG pipeline and the failure modes listed
- Groundedness / answer relevance / context relevance as an evaluation triad

**Medium confidence (real, but verify specifics before citing):**
- *"Lost in the Middle: How Language Models Use Long Contexts"*, Liu et al. — I'm confident this paper exists with that title and first author, published around 2023 with a TACL version. **Verify the exact year, venue and author list before putting it in a deck.** Also note the effect size varies by model and newer long-context models behave differently
- **RAGAS** — a real open-source RAG evaluation framework. Its metric definitions have changed across versions; check its own docs
- **OWASP Top 10 for LLM Applications** — real, and prompt injection has been the top-listed item. **I have deliberately not cited item numbers** because the list has been revised. Pull the current version from OWASP
- **OpenTelemetry GenAI semantic conventions** — real and were still evolving at my cutoff. Check current status before standardising field names
- LLM-as-judge biases (position, length, self-preference) — widely reported in practice and in literature. I did not cite a specific paper because I can't confirm one with certainty

**Low confidence / explicitly labelled as defaults, not findings:**
- Chunk size "a few hundred tokens, 10–20% overlap" — a calibration starting point, not a recommendation
- Golden set "30–50 cases per behaviour" — my judgement, not measured
- "3 runs per regression case" — common practice, not a standard
- "100+ cases for judge calibration" — order-of-magnitude judgement
- "50–100 candidates before reranking" — typical range, tune to your system
- Fine-tuning "hundreds to thousands of examples" — varies enormously by method and provider; verify against current provider guidance

**Deliberately omitted because I couldn't source them:**
- Any specific latency threshold in milliseconds
- Any pricing figure
- Any named commercial observability or eval vendor
- Any benchmark score or "X% improvement" claim

The skill instructs itself to flag these when it uses them. That's the mechanism that keeps the honesty rule alive at usage time, not just at authoring time.

**v0.2 note:** REVIEW mode and the Jira export script introduce no new external claims, papers, or figures — REVIEW mode is a structural reuse of BUILD mode's taxonomy and the six reference files' existing checklists, and the export script is deterministic code (parses markdown, writes CSV), not a source of factual claims. Nothing above needed a new confidence tier because of v0.2.

---

## 6. Readiness assessment

| Gate | Ready? | % | Deficiencies |
|---|---|---|---|
| **Personal use** | Yes | 85% *(unchanged — see note)* | Untested against a real artifact; no context about your actual products |
| **Team distribution** | Partial | 60% *(up from 55%, see note)* | No house style, worked examples exist now but are illustrative/fictional rather than from your actual product work (§8), Q1–Q3 unanswered (Q2/Q4 resolved, §1.5a), technical content not SME-reviewed |
| **Steering committee reference** | No | 40% | Medium-confidence sources must be verified before anything here goes in front of executives; several claims are my judgement presented in declarative prose |
| **Audit / regulator** | No | 25% | This is a working aid, not a control document. It has no evidence trail, no approval record, no version governance |

**Why "Team distribution" moved (55% → 60%):** a teammate now has four full, readable BUILD-mode walkthroughs instead of none — a real, if modest, reduction in onboarding friction. Kept to a 5-point move rather than more because these examples are still fictional/illustrative (per each file's own disclaimer), not drawn from your team's actual cases, and the other three deficiencies on that row — house style, Q1–Q3, SME review — are completely untouched by this addition.

**Overall for the stated purpose (your own reusable skill): 85%, unchanged from v0.1.**

**Why unchanged despite v0.2 adding real scope:** the 15% gap in v0.1 was behavioural testing (phase 4), trigger optimisation (phase 5), and Q1–Q3. None of those moved. v0.2 added a third mode and a script, resolved two open questions (Q2, Q4), and got packaging (phase 6) done — genuine progress — but it's progress on *scope*, not on the specific gap the percentage measures. Rolling that into the number would be exactly the kind of flattering-but-inaccurate score your rule 13 exists to prevent.

**One real exception:** `scripts/spec_to_jira_csv.py` is better-tested than anything else in this skill — it's deterministic code, and it was run against a real example file with assertions covering normal parsing, missing sections, unvalidated examples, `--strict` mode, and bad input. That's a different, stronger kind of testing than "phase 4" describes, precisely because it's code, not LLM-generated prose. The rest of v0.2 (REVIEW mode's actual output quality) has exactly the same untested status BUILD and LEARN mode had in v0.1 — nobody has run it against a real spec/PRD/proposal yet.

**The honest caveat:** I wrote 16 domains of technical content from training knowledge in a single pass, plus a REVIEW rubric derived from that same content in a second pass. The structure and the PM judgement I stand behind. The technical specifics deserve a review pass from an engineer who works on your actual stack before you rely on them in a design review. That's phase 2, and I'd do it before phase 4 rather than after — and phase 2 now covers the v0.2 additions too, since they haven't had that pass either.

---

## 7. Changelog — v0.2 (2026-08-14)

Everything below was requested explicitly, in this order, across the same working session. Nothing here was added speculatively — per your rule 16, anything that seemed like a good idea but wasn't asked for went unbuilt, not silently included.

**Added:**
- **REVIEW mode** — third mode in `SKILL.md` (§"Three modes" table + dedicated section). Audits someone else's spec/PRD/proposal: requirement-quality classification, domain coverage gaps (against the six reference files' `§PM checklist`s), unstated assumptions, a solution-fit check, a four-gate readiness score, and five questions for the document's author. Full rubric: `references/review-audit.md`.
- **Jira/CSV export** — `scripts/spec_to_jira_csv.py`, converting a spec-by-example artifact into a Jira-bulk-import CSV (one row per behaviour, golden/edge/failure examples assembled into labelled acceptance criteria). Checked `pm-automation` first per the original prompt's instruction; built as a separate tool rather than duplicating, since `pm-automation`'s export has no field for golden/edge/failure examples or SME-validation status. Documented in `scripts/README.md`, with a runnable `example-input.md`.
- **`readme.md`** — simple-language job aid covering all three modes with worked examples, meant to be the first thing a new user (including a teammate) reads.
- **`ai-pm-learning-path.html`** — interactive, click-to-expand LEARN-mode curriculum covering all 16 topics across the syllabus's 8-week sequence, with a note pointing to BUILD/REVIEW mode since those aren't part of the LEARN curriculum itself.
- **`ai-pm.skill` repackaged** — via skill-creator's `package_skill.py`, which validates frontmatter (name, description ≤1024 chars, no angle brackets, exactly one `SKILL.md`) before zipping. Description was trimmed from 1139 to 993 characters to pass validation after the REVIEW-mode addition pushed it over the limit.

**Changed:**
- `SKILL.md` frontmatter description — tightened to fit the 1024-character limit while still naming REVIEW mode as a trigger.
- `SKILL.md` artifact catalog — added a row for the Jira export.

**Not touched:** the six reference files' technical content, the four BUILD templates, and `curriculum/syllabus.md` are all unchanged from v0.1 — the phase 2 technical review this build plan has been asking for since 2026-08-10 still applies to that content unmodified.

**Explicitly not done as part of this changelog entry** (would need to be asked for separately, per your rule 16):
- Repackaging tested against the actual Claude skill-upload path (only local validation was run — `quick_validate.py` passed, but that's not the same as a real upload)
- Any update to `PROMPT-PACK.md` — its §2.1/§2.2 prompts describe what was just built, and could now be marked as executed rather than proposed, but that file wasn't part of this request
- Phase 4 (behavioural evals) or phase 5 (trigger optimisation) — still open, still block the same things they blocked before

---

## 8. Changelog — v0.3 (2026-08-15)

Requested explicitly, in this order: worked examples in four named domains, one BUILD-mode walkthrough per example file in a new `examples/` subfolder, and a `readme.md` update explaining how to read them.

**Added:**
- **`examples/` folder, four files** — one full BUILD-mode walkthrough each for Banking (contact-center call summarization + elder-abuse flagging), FinTech (SMB underwriting memo drafting + fraud flagging), Payments Compliance (chargeback case-memo drafting + serial/friendly-fraud flagging), and BSA/AML (SAR narrative drafting, built specifically around refusing to fabricate on thin case notes). Each file works the same five BUILD-mode steps from `readme.md` §6 in full — requirement classification, scope separation, a real spec-by-example artifact with golden/edge/failure tables, a measurement note, and a readiness score — plus two domain-specific supporting-artifact prompts, a REVIEW mode pointer, a LEARN mode pointer, and a Jira-export demo.
- **`readme.md` §13, "Worked examples"** — explains where `examples/` lives, the shared structure across all four files, the fictional/illustrative disclaimer, and the deliberate `SME validated? No` pattern on each file's first golden example (there so the Jira export demo produces a real warning). Sections 13–15 renumbered to 14–16 to make room.

**Verified, not just written:** each of the four files' spec-by-example blocks was extracted and run directly through `scripts/spec_to_jira_csv.py`. All four parsed cleanly into 2 Jira stories each. This surfaced a real defect — the FinTech and Payments Compliance files were each missing one markdown table cell (the `SME validated?` value on B2's second golden example), which produced an extra, unintended warning beyond the one deliberate one. Both source files were corrected before delivery; re-running confirmed all four files now produce exactly the one intended warning (on B1) and no others.

**Deliberately kept `examples/` outside `ai-pm/`:** these are teaching material for a person reading the project, not something the skill needs at runtime. Keeping them out of `ai-pm/` keeps the packaged `.skill` file lean and avoids shipping fictional-scenario content inside the actual skill a model loads.

**`ai-pm.skill` — not repackaged, and that's correct, not an oversight:** no file inside `ai-pm/` changed in this pass (`SKILL.md`, `references/`, `curriculum/`, `assets/`, `scripts/` are all untouched from v0.2). Since `ai-pm.skill` is built only from `ai-pm/`, repackaging it now would produce a byte-identical file — there's nothing new for it to contain. If `examples/` content should ever be surfaced *inside* the skill itself (for instance, referenced from `SKILL.md` or copied into `assets/`), that's a different, larger change that would need to be asked for explicitly, since it changes what ships to every install, not just what a reader sees in this project folder.

**Not touched:** `ai-pm/` (all of it), `ai-pm-learning-path.html`, `PROMPT-PACK.md`. The HTML learning path in particular still only covers the 16-topic LEARN curriculum — it was not asked to reference the new examples, and doing so wasn't assumed.
