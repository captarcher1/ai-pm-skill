# AI feature PRD — <name>

Owner: | Date: | Version: | Status:

> This template differs from a standard PRD in four sections: behaviour spec by example (§5),
> evaluation (§6), guardrails and safety (§7), and unit economics (§8). Those four are where
> AI features fail, and they are the ones a standard PRD template has no slot for.

## 1. Problem and business need
<Stated need, evidence, who is affected, cost of the status quo.>

## 2. Why AI is the right mechanism
<And what the non-AI alternative is. If a rules engine or a search box would do it, say so.
This section exists to prevent solution-first thinking, and it is the one that most often
kills a bad idea cheaply.>

## 3. Users, permissions and jurisdiction
| User type | What they can see | What they can ask for | What requires approval |
|---|---|---|---|

## 4. Scope
### 4.1 Confirmed scope
### 4.2 Assumptions
### 4.3 Dependencies
### 4.4 Risks
### 4.5 Open questions
### 4.6 Out of scope
<Never merge these six.>

## 5. Behaviour specification
<Use assets/template-spec-by-example.md §9 per behaviour: golden, edge, failure, measurement.>

## 6. Evaluation
<Summarise; link the full eval plan. Must include: golden set status, retrieval metrics if
applicable, adversarial coverage, judge calibration, launch thresholds and who set them.>

## 7. Guardrails, safety and controls
| Control | Threat addressed | Enforcement point | Honest limitation | Evidence produced |
|---|---|---|---|---|

Budgets: loop __ | tool calls __ | tokens __ | wall clock __ | cost/task __ | retries __
Human-in-the-loop: <which actions, what the confirmation shows, what is logged>
Residual risk accepted by: <named owner, date>

## 8. Unit economics
| Line | Per outcome | Basis |
|---|---|---|
| Inference (generation) | | |
| Retrieval + reranking | | |
| Embedding / re-index (amortised) | | |
| Failed + repaired calls | | |
| Quality monitoring (judge) | | |
| Human review / remediation | | |
| **Cost per successful outcome** | | |

Tagging required at launch: tenant, user, feature, workflow, journey, model, call type, prompt version.

## 9. Latency
| Surface | TTFT p50 / p95 | Total p50 / p95 | Streaming? | Budget by stage |
|---|---|---|---|---|

## 10. Degraded-mode experience
| Condition | Behaviour | What the user sees | Disclosed? |
|---|---|---|---|
| Slow | | | |
| Weaker model in use | | | |
| Retrieval unavailable | | | |
| Tool unavailable | | | |
| Fully unavailable | | | |

## 11. Observability and operations
<Traces, alerts, drift detection, on-call, incident path, how failures enter the eval set.>

## 12. Rollout
<Cohorts, kill switch, rollback criteria, what triggers a halt.>

## 13. Success metrics
| Level | Metric | Baseline | Target | Owner |
|---|---|---|---|---|
| Model quality | | | | |
| Product outcome | | | | |
| Business outcome | | | | |
| Cost / risk | | | | |

## 14. Traceability
| Business need | Requirement | Dependency | Risk | Open question |
|---|---|---|---|---|

## 15. Readiness assessment
| Gate | Ready? | % | Deficiencies |
|---|---|---|---|
| Steering committee | | | |
| Vendor estimation | | | |
| Development | | | |
| Audit / regulator | | | |

**Overall: __%**
