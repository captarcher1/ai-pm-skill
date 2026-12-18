# LEARN mode syllabus

Dependency-ordered. Each module teaches one topic using the six-block shape in SKILL.md. If the learner asks for a topic out of order, name the prerequisite and offer to cover it first — but don't refuse; they may already have it.

## Sequence and dependencies

| Wk | Module | Topic | Prereq | The decision it serves |
|---|---|---|---|---|
| 1 | M1 | Spec-by-example (3) | — | How do we write a requirement for something probabilistic? |
| 1 | M2 | Evals (1) | M1 | How do we know it's good enough to ship? |
| 2 | M3 | Retrieval evals (2) | M2 | Is the problem retrieval or generation? |
| 2 | M4 | RAG architecture (5) | M3 | Where is quality actually won? |
| 3 | M5 | Context engineering (4) | M4 | What earns a place in the window? |
| 3 | M6 | Adaptation choice (15) | M4, M5 | Fine-tune, RAG, prompt or distil? |
| 4 | M7 | Tool and MCP design (6) | — | Why does the agent keep using the wrong tool? |
| 4 | M8 | Structured output (7) | M7 | What happens when the format breaks? |
| 5 | M9 | Agent guardrails (8) | M7, M8 | What stops it running away? |
| 5 | M10 | Safety engineering (14) | M7, M9 | Can it be made to do something it shouldn't? |
| 6 | M11 | Latency engineering (11) | M5 | Why does it feel slow, and which part do we fix? |
| 6 | M12 | Model routing and fallback (9) | M11 | Which model, when, and what if it's down? |
| 7 | M13 | Caching (10) | M5, M11 | Which kind of cache, and where's the correctness risk? |
| 7 | M14 | Observability (12) | M2, M9 | How do we see degradation before a customer does? |
| 8 | M15 | Cost attribution (13) | M14 | Where does the money go and what do we cut? |
| 8 | M16 | Failure modes (16) | all | What breaks in production and how do we triage it? |

Two natural stopping points: **M1–M6** is the "can I spec and evaluate an AI feature" block, which is enough to be effective. **M7–M16** is the "can I run one in production" block.

## Module shape

Follow the six blocks in SKILL.md — decision, mental model, vocabulary, worked example, what-if paths, self-test. Keep worked examples in banking / compliance / risk, since that's where this learner works and transfer is much stronger when the domain is familiar.

## Self-test design

Write questions where a wrong answer reveals a *specific* misconception, not a memory gap. Examples of the right shape:

- *"Your RAG answer quality is 60%. Retrieval recall@10 is 0.95. Where is the problem, and what would you check next?"* — tests whether the learner separates retrieval from generation.
- *"A cascade routes 80% of traffic to a cheap model. Cost went up. Give two explanations."* — tests whether they understand detection cost and escalation latency.
- *"Your golden set pass rate is unchanged after a model upgrade, but users complain. Name three ways both can be true."* — tests understanding of coverage, contamination and single-run grading.
- *"Which of these can a fine-tuned model not do, and why does it matter in a regulated context?"* — tests the citation/explainability limit.

Give the answers, and explain what a wrong answer would have meant.

## Applied track

Learning sticks when it produces an artifact. After each block, offer the matching BUILD-mode exercise on a real feature the learner owns:

- After M1–M3: write a spec-by-example plus eval plan for one behaviour
- After M4–M6: write the retrieval design and an adaptation decision memo
- After M7–M10: write the tool contract set, guardrail budgets and threat model
- After M11–M16: write the latency budget, observability plan, cost attribution model and pre-mortem
