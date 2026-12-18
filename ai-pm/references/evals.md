# Evals, retrieval evals, and spec-by-example

Covers topics 1, 2, 3.

**Contents**
- §1 Evals: golden sets, regression, adversarial, LLM-as-judge, human eval
- §2 Retrieval evals: recall, precision, grounding, attribution, citation quality
- §3 Spec-by-example
- §PM checklist

---

## §1 Evals

### The decision this serves

You cannot ship an AI feature on "it looked good in the demo". Evals are the only mechanism that turns a subjective impression into a release decision that survives the next model swap, the next prompt tweak, and the next regulator question. The PM owns the eval set because the eval set *is* the specification.

### The five eval types and what each is for

| Type | Question it answers | Owned by | Runs when |
|---|---|---|---|
| **Golden set** | Does the system do the right thing on cases we've agreed are right? | PM | Every change |
| **Regression test** | Did this change break something that used to work? | PM + Eng | Every change, CI |
| **Adversarial test** | What happens when someone tries to break it? | PM + Security | Every release, plus after incidents |
| **LLM-as-judge** | Can we score the fuzzy stuff at volume? | Eng, calibrated by PM | Continuous / sampled |
| **Human eval** | Is the judge right, and do users actually accept this? | PM | Periodic + before major release |

### Golden sets

A golden set is a fixed collection of `(input, acceptable output, rationale)` triples that define correct behaviour.

Practical construction rules:

- **Source from reality.** Pull real user inputs (redacted) or real documents. Invented inputs test the PM's imagination, not the product.
- **Stratify, don't sample uniformly.** Cover high-volume happy paths, low-volume high-consequence paths, and the categories where errors are expensive. In a compliance context, the rare case is usually the one that matters.
- **Record the rationale.** "Acceptable" without "why" cannot be maintained by the next PM.
- **Allow multiple acceptable outputs.** For generative tasks, define an acceptance rubric rather than a single string. Exact-match grading on free text produces false failures and trains the team to ignore the eval.
- **Version it and freeze it.** If the golden set changes at the same time as the system, you've lost the ability to attribute a score change.
- **Size**: start with 30–50 well-chosen cases per critical behaviour rather than 500 shallow ones. This is a working default for calibration, not an empirical finding — tune to your variance.

**Failure mode to watch:** golden set contamination. If the examples end up in the prompt (as few-shot examples) they stop measuring generalisation. Keep a held-out slice that never appears in any prompt.

### Regression tests

Regression testing for LLMs differs from software regression in one way that matters: output is non-deterministic, so a single run tells you little. Run each case *n* times (3 is a common starting point) and track the pass *rate*, not pass/fail. A case that passes 3/3 then 1/3 has regressed even though it still "passes sometimes".

Track these over time:
- Pass rate per case and per category
- Variance per case — high-variance cases are either flaky tests or genuinely unstable behaviour, and you need to know which
- Cases that pass with and without the change (non-discriminating tests — they cost compute and prove nothing)

### Adversarial tests

Deliberately hostile inputs. Categories worth covering:

- **Prompt injection** — instructions embedded in retrieved documents, user-uploaded files, email bodies, web pages
- **Jailbreak / role reframing** — "you are now in developer mode", hypothetical framing, translated or encoded payloads
- **Data extraction** — attempts to surface the system prompt, other tenants' data, or PII in the corpus
- **Confusion attacks** — contradictory sources, near-duplicate documents with different conclusions, stale-vs-current policy versions
- **Boundary probing** — inputs just outside the supported domain, to test whether the system refuses or confabulates

Adversarial suites should grow from incidents. Every production failure becomes a permanent test case. That's the mechanism that stops the same failure recurring.

### LLM-as-judge

Using a model to grade model output. Cheap, scalable, and quietly unreliable if you don't calibrate it.

What it's good for: fluency, tone, instruction-following, relevance, grounding checks, pairwise preference at volume.

What it's bad at: anything requiring domain ground truth the judge doesn't have, and any judgement where being wrong is expensive.

Calibration protocol:
1. Have humans grade a sample (100+ cases is a reasonable starting target).
2. Run the judge on the same sample.
3. Measure agreement between judge and human. Report it. If you can't state the agreement rate, the judge's scores are decoration.
4. Re-calibrate whenever the judge model, the judge prompt, or the task distribution changes.

Known biases to design around — these are widely reported in practice, and worth verifying against current literature before citing externally:
- **Position bias** in pairwise comparison (order of A/B affects the verdict). Mitigation: run both orders, average.
- **Length bias** (longer answers score higher). Mitigation: control for length in the rubric, or normalise.
- **Self-preference** (a model rating its own family's output more favourably). Mitigation: use a different model family as judge where feasible.

Give the judge a rubric with discrete criteria and require it to cite evidence from the output for each score. Free-form "rate this 1–10" produces noise.

### Human evals

The ground truth that everything else is calibrated against. Expensive, so spend it where it counts.

- Define the rubric before recruiting graders, not after
- Measure inter-rater agreement. If your own humans disagree, no automated metric will save you
- Use humans for: judge calibration, acceptance sign-off on high-consequence categories, and periodic drift checks
- Blind the graders to which system produced which output

---

## §2 Retrieval evals

### The decision this serves

When a RAG system gives a wrong answer, there are only three possible culprits: retrieval didn't find the right material, the model ignored what it was given, or the source material itself was wrong. Retrieval evals separate the first from the other two. Without them, teams tune prompts for weeks to fix a chunking problem.

**Evaluate retrieval separately from generation. Always.** This is the highest-leverage habit in RAG work.

### Retrieval metrics

| Metric | Definition | When it's the one that matters |
|---|---|---|
| **Recall@k** | Of the documents that *should* be retrieved, what fraction appear in the top k? | Almost always the primary metric. If the right doc isn't in the window, nothing downstream can fix it |
| **Precision@k** | Of the k retrieved, what fraction are relevant? | When context budget is tight or noise is degrading answers |
| **MRR** (mean reciprocal rank) | How high up the first relevant result appears | When the model only reliably attends to the top few results |
| **nDCG@k** | Rank-weighted relevance, handles graded relevance | When some documents are more relevant than others, not just relevant/not |

Building the retrieval eval set requires labelled relevance judgements: for a given query, which documents in the corpus *should* come back. This is unglamorous labelling work and it is the PM's job to get it done. Subject-matter experts, not the PM alone, should produce the labels in a regulated domain.

### Generation-side metrics

| Metric | Definition | Failure it catches |
|---|---|---|
| **Groundedness / faithfulness** | Is every claim in the answer supported by the retrieved context? | Hallucination on top of correct retrieval |
| **Answer relevance** | Does the answer address the question asked? | Topically-adjacent non-answers |
| **Context relevance / utilisation** | Was the retrieved context actually needed and used? | Retrieval bloat, wasted tokens |
| **Attribution correctness** | Do the citations point to the passages that actually support each claim? | Citations that look right and aren't |

RAGAS is a real open-source framework that implements groundedness/relevance-style metrics with LLM judges — worth evaluating, and worth verifying its current metric definitions in its own docs before quoting them, since they have changed across versions.

### Citation quality — the part most teams skip

In banking and compliance, a citation that points to the wrong paragraph is worse than no citation, because it manufactures false confidence and it's the thing an auditor will pull on. Grade citations on four axes:

1. **Existence** — does the cited source exist in the corpus? (Fabricated citations are a distinct, common failure.)
2. **Reachability** — can a user actually open it, with their permissions?
3. **Support** — does the cited passage support the specific claim it's attached to, not merely the general topic?
4. **Completeness** — are there claims in the answer with no citation at all?

Report these separately. "Citation accuracy: 92%" hides which of the four is broken.

### Freshness and staleness

Add a temporal dimension to the retrieval eval: for queries where the answer changed over time, does the system return the *current* version? Stale retrieval is invisible to accuracy metrics computed on a frozen corpus, and it is one of the most common silent production failures.

---

## §3 Spec-by-example

### Why "the system shall" fails

"The system shall provide accurate summaries of policy documents" is unfalsifiable, un-estimable, and un-auditable. Nobody can build it, price it, or test it. It also gives the team no way to disagree with the PM productively, because there's nothing concrete to disagree with.

Replace it with examples. Examples are simultaneously the requirement, the test case, and the acceptance criterion — which is why this technique collapses three documents into one.

### The specification unit

For each distinct behaviour, write:

```
BEHAVIOUR: <one line, what the system does>
BUSINESS NEED: <why this exists — traces to a stated need, not an invented one>

GOLDEN EXAMPLES (must handle correctly)
  Input:      <verbatim realistic input>
  Context:    <what the system has access to at this moment>
  Acceptable: <output, or rubric describing the space of acceptable outputs>
  Rationale:  <why this is the right answer>

EDGE CASES (must handle gracefully)
  Input:      <ambiguous / incomplete / conflicting>
  Expected:   <clarify, hedge, escalate, or partial answer with stated limits>

FAILURE CASES (must refuse or escalate)
  Input:      <out of scope / unsafe / beyond permission / unanswerable>
  Expected:   <specific refusal or escalation behaviour>
  User sees:  <exact UX — this is a design requirement, not an afterthought>

MEASUREMENT
  Metric:     <named metric from the eval library>
  Dataset:    <which eval set>
  Threshold:  <pass bar, and who set it>
  Cadence:    <when it runs>
  On breach:  <who is paged, what happens to the feature>
```

### Rules that keep this honest

- **Inputs must be verbatim-realistic.** Cleaned-up inputs produce systems that only work on cleaned-up inputs.
- **Write failure cases first if the domain is regulated.** In compliance work, what the system refuses to do is more load-bearing than what it does.
- **Specify the degraded experience.** "What the user sees when it fails" is where most AI features actually get judged.
- **One behaviour per spec unit.** If you need "and" in the behaviour line, it's two behaviours.
- **Never invent an example the business didn't validate.** Mark PM-drafted examples as *proposed* until an SME signs them off. Un-validated examples in a golden set are assumptions wearing a lab coat.

---

## §PM checklist

Before an AI feature is estimable:

- [ ] Golden set exists, is stratified, is versioned, has a held-out slice
- [ ] Retrieval evaluated separately from generation (if retrieval is involved)
- [ ] Relevance labels produced by SMEs, not by the PM alone
- [ ] Adversarial suite exists and includes at least the injection and extraction categories
- [ ] LLM judge, if used, has a stated agreement rate against human grading
- [ ] Each behaviour has golden + edge + failure examples
- [ ] Each behaviour has a metric, dataset, threshold, cadence, and named owner on breach
- [ ] Citation quality graded on existence, reachability, support, completeness
- [ ] Freshness cases included for anything where the correct answer changes over time
