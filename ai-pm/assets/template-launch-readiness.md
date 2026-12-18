# AI launch readiness gate — <feature>

Date: | Reviewer: | Decision: GO / GO WITH CONDITIONS / NO GO

Score each line: Met / Partial / Not met / N/A (with justification). "N/A" without justification counts as Not met.

## A. Behaviour is specified
| # | Check | Status | Evidence |
|---|---|---|---|
| A1 | Every behaviour has golden, edge and failure examples | | |
| A2 | Examples validated by an SME, not authored by PM alone | | |
| A3 | Failure and refusal UX designed, not left to a catch block | | |
| A4 | Assumptions separated from confirmed scope, each with an owner | | |

## B. Quality is proven
| B1 | Golden set frozen, versioned, with a held-out slice | | |
| B2 | Retrieval evaluated separately from generation | | |
| B3 | Launch thresholds set, with a named person who set them | | |
| B4 | Multi-run pass rates with variance, not single-run pass/fail | | |
| B5 | Evals run in CI and block release | | |
| B6 | LLM judge, if used, has a stated human agreement rate | | |
| B7 | Known coverage gaps documented explicitly | | |

## C. It is controlled
| C1 | Loop, tool, token, time, cost and retry budgets all have numbers | | |
| C2 | Loop detection implemented | | |
| C3 | Non-idempotent writes have idempotency keys or human confirmation | | |
| C4 | Structured output validated; repair bounded; fallback defined | | |
| C5 | Semantic validation rules exist, not only schema validation | | |
| C6 | Partial results are labelled as partial | | |

## D. It is safe
| D1 | Threat model covers direct and indirect injection | | |
| D2 | Least privilege applied to tools and data | | |
| D3 | Permission filtering happens at retrieval, before ranking | | |
| D4 | Cache keys include tenant and permission scope | | |
| D5 | Cross-tenant isolation tested adversarially in CI | | |
| D6 | Trace/log stores carry the same controls as source data | | |
| D7 | Permission revocation propagates within a stated SLA | | |
| D8 | Residual risk accepted by a named owner | | |

## E. It is observable
| E1 | Span-level traces with model version, tokens, cost | | |
| E2 | Alerts on errors, quality regression, drift, token anomalies | | |
| E3 | Silent-failure detectors (refusal rate, citation rate, repair rate) | | |
| E4 | Feedback signals instrumented and feeding the eval set | | |
| E5 | On-call owner named and briefed | | |

## F. It is affordable and fast enough
| F1 | Cost attributable by feature, workflow, tenant, journey | | |
| F2 | Cost per successful outcome modelled incl. retries and human remediation | | |
| F3 | Cost ceilings and anomaly alerts configured | | |
| F4 | Latency budget met at p95, not just p50 | | |
| F5 | Per-tenant margin checked against the pricing model | | |

## G. It can fail safely
| G1 | Degraded-mode UX defined for every degradation condition | | |
| G2 | Kill switch tested, not just present | | |
| G3 | Rollback criteria pre-agreed with a named decision maker | | |
| G4 | Pre-mortem run; every weak answer converted to a test, monitor or accepted risk | | |
| G5 | Audit evidence defined: what proves each control was operating, and where it's kept | | |

## Summary
- Met: __ / __  → **Readiness: __%**
- Blocking deficiencies:
- Conditions for GO WITH CONDITIONS (each with owner and date):
- Recommendation and rationale:
