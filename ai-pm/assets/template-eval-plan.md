# Eval plan — <feature name>

Owner: | Date: | Version: | Linked spec:

## 1. What we are claiming
<The quality claim this plan exists to substantiate. If you can't state it in one sentence, the plan isn't scoped.>

## 2. Behaviour inventory
| # | Behaviour | Consequence of error | Volume | Priority |
|---|---|---|---|---|

## 3. Golden set
- Source of inputs: <real / redacted real / synthetic — state which and why>
- Stratification: <categories and target counts>
- Size: <n> | Held-out slice: <n, never used in prompts>
- Labelled by: <SME names / roles> | Sign-off date:
- Version: <id> | Frozen: <y/n>

| # | Category | Input | Acceptable output / rubric | Rationale | Labeller |
|---|---|---|---|---|---|

## 4. Retrieval eval (if applicable)
- Relevance judgements produced by: | Date:
- Metrics: recall@k <target>, precision@k, MRR, nDCG@k
- Generation-side: groundedness, answer relevance, context utilisation, attribution correctness
- Citation grading: existence / reachability / support / completeness
- Freshness cases: <n> queries where the correct answer changed over time

## 5. Regression suite
- Runs: <on every change / nightly / pre-release>
- Runs per case: <n>  → track pass **rate** and variance
- Blocking: <y/n> | Owner:

## 6. Adversarial suite
| Category | Cases | Source |
|---|---|---|
| Prompt injection (direct) | | |
| Prompt injection (indirect, via corpus) | | |
| Data extraction / system prompt leak | | |
| Cross-tenant access attempts | | |
| Contradictory / stale source confusion | | |
| Out-of-domain boundary probes | | |

Every production incident is added here permanently.

## 7. LLM-as-judge
- Judge model: | Judge prompt version:
- Rubric criteria: <discrete, evidence-citing>
- Human calibration sample size: | **Agreement rate: __%** | Date measured:
- Bias controls: position (both orders), length (normalised), self-preference (different family)
- Re-calibration trigger: <judge change / task change / quarterly>

## 8. Human eval
- Rubric owner: | Graders: | Blinding: <y/n>
- Inter-rater agreement: __% | Cadence:
- Scope: <which categories require human sign-off>

## 9. Thresholds and gates
| Metric | Dataset | Launch threshold | Set by | Rationale | On breach |
|---|---|---|---|---|---|

## 10. Operating model
- Who runs it, when, and where results are stored
- Who is paged on regression, and what happens to the feature
- How production failures enter the eval set
- Review cadence for the eval set itself

## 11. Known gaps
<Behaviours with no coverage. Be explicit — this is the section auditors read.>

## 12. Readiness assessment
| Gate | Ready? | % | Deficiencies |
|---|---|---|---|
| Steering committee | | | |
| Vendor estimation | | | |
| Development | | | |
| Audit / regulator | | | |
