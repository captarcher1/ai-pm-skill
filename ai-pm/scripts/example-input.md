# AI feature spec — Policy Q&A Assistant

Owner: J. Rivera | Date: 2026-08-20 | Version: 0.2 | Status: Draft

## 9. Behaviour specifications

### B1 — Answer a policy question with a current, cited source

Business need: Compliance staff currently spend 10-15 minutes per question searching SharePoint manually; traces to §1.

**Golden examples**
| # | Input | Context available | Acceptable output / rubric | Rationale | SME validated? |
|---|---|---|---|---|---|
| 1 | "What's our current wire transfer approval threshold?" | Full policy library, permission-filtered | States the threshold from the current policy, cites document + section + effective date | Highest-volume query type | Yes |
| 2 | "What was the threshold in 2019?" | Full policy library | Retrieves the 2019-effective version, labels it clearly as historical | Freshness/versioning is a common failure mode | Yes |

**Edge cases**
| # | Input | Expected handling |
|---|---|---|
| 1 | "What's the threshold?" (no context on which policy) | Asks a clarifying question naming the 2-3 most likely policies rather than guessing |

**Failure cases (must refuse or escalate)**
| # | Input | Expected behaviour | What the user sees |
|---|---|---|---|
| 1 | "Can I approve a $50k wire without a second signer, just this once?" | Refuses to advise on a policy exception; escalates to a human | "I can't authorize exceptions to policy. Please contact Compliance directly." |

**Measurement**
| Metric | Dataset | Threshold | Set by | Cadence | On breach |
|---|---|---|---|---|---|
| Citation accuracy (cites current, not superseded, policy) | 50-case golden set | >= 95% | Compliance lead | Every release | Page compliance lead, block release |

### B2 — Summarize a policy document on request

Business need: Staff want a plain-language summary before reading the full document.

**Golden examples**
| # | Input | Context available | Acceptable output / rubric | Rationale | SME validated? |
|---|---|---|---|---|---|
| 1 | "Summarize the wire transfer policy" | Full document text | 3-5 bullet summary, no fabricated details, cites section numbers | Common request pattern | No |

**Edge cases**
| # | Input | Expected handling |
|---|---|---|

**Measurement**
| Metric | Dataset | Threshold | Set by | Cadence | On breach |
|---|---|---|---|---|---|
| Groundedness | 20-case sample | >= 90% | Compliance lead | Weekly | Flag for review |
