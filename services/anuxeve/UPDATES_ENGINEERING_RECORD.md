# Updates backend evidence pass

Baseline: `4eb39e87a9f5a875c3d29f933c96229bbe2f343d` on main. Scope: Go,
PostgreSQL query contracts, and offline ranking tools. Product UI, rollout
flags, production data, migrations, and deployment are outside this pass.

| Sector | Code evidence |
|---|---|
| 1. Holdout intake | Bounded line reads, duplicate-key and malformed-number rejection. |
| 2. Time separation | Frozen start and exclusive end required for release evidence. |
| 3. Judgments | Bounded relevance ratings, matched candidate/selection IDs, no forbidden posts in judgment pool. |
| 4. Exposure audit | Baseline and candidate checked; insufficient privacy fixture coverage blocks. |
| 5. Independence | Group repeated requests by opaque evaluation unit before comparing quality. |
| 6. Uncertainty | Paired simultaneous bounds; no claim of an interval below 30 independent units. |
| 7. Retrieval | Distinguish candidate-pool recall from top-100 recall. |
| 8. Ranking | Report bpref and nDCG separately and enforce judgment coverage. |
| 9. Language | Explicit inventory; unevaluated required languages block, not silently grouped. |
| 10. Tenure | Require new and established cohorts and each language intersection. |
| 11. Latency | Use matched measurements and enforce independent-unit floor and p95 limits. |
| 12. Decision | Deterministic offline review gate, never automatic model activation. |
| 13. Training intake | Enforce bounded line reads, strict JSON, opaque unique requests/posts, and pre-cutoff labels. |
| 14. Taxonomy | Disabled topics excluded from explicit and learned lexical scoring and diversity. |
| 15. Model fencing | Rich retrieval and vector diversity re-check the active semantic revision. |
| 16. ANN availability | Optional ANN keeps a stricter PostgreSQL statement budget. |
| 17. Ranking deadline | Slate selection observes cancellation between output slots. |
| 18. Preference retries | Identical language/learning settings and interest sets keep the cursor; explicit reset still invalidates. |
| 19. Exposure receipts | One bounded SQL batch validates eligible new claims and applies the exact quota. |
| 20. Read availability | Bounded Following, Saved, search, trends, and reply projections; no index scan for negation-only/non-indexable search. |

Evidence level: source inspection only for this pass. The existing local
fault-lab report applies to its recorded earlier commit, not to these
changes. A real privacy-safe judged corpus and a product-approved language
inventory are still needed. Next: capture read-only baseline and candidate
from an approved isolated corpus; compare their reports; run the separately
authorized fault/capacity exercises before rollout review. Never infer
ranking parity from implementation alone.
