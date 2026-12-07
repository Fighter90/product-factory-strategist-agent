# Quality review: Trial-to-paid decline in invoicing SaaS

## Auto-check (pfs check)
```
Quality check: 70/100 | errors 0, warnings 15
✔ No errors: 02_situation.md, 03_options.md, 04_product_strategy.md, 05_comms_strategy.md, 06_validation_plan.md
Remaining warnings: assumptions/hypotheses without external grounds (C001–C004, C023–C025, C031, C032 — by nature: brief defaults and hypotheses to test);
nine web sources flagged as low-content pages (S001, S002, S006–S010, S014, S016) — cited figures were verified against the stored text by the auditor.
```

## Rubric scoring (evidence-auditor, knowledge/rubrics/strategy_quality.md)
First pass: 16/22 (exactly at threshold, borderline) → judge model escalated and documents fixed; second pass: 20/22, verdict "ready".

| Criterion | Score 0–2 | Rationale | What to fix |
|---|---|---|---|
| 1. Source links | 1 | Sampled tags match sources; a few weakly relevant tags remain (C006 used for trial-length design points) | Optional: retag on the next revision |
| 2. Facts vs hypotheses | 2 | Claim kinds labelled; grade-D claims typed as assumptions (C029, C030) | — |
| 3. Honest gaps | 2 | Six gaps with reason, method, cost and decision impact (02) | — |
| 4. Plan from decision questions | 2 | Q1–Q7 each with a yes/no fork (01) | — |
| 5. Distinct options | 2 | Six options incl. status quo with forecast and an exit option | — |
| 6. Strong objections | 2 | Red-team changes recorded in 03 | — |
| 7. Product strategy complete | 2 | Economics on gross margin with cash payback [C053] | — |
| 8. Comms consistent with product | 1 → fixed | Unbuilt features now marked "roadmap — promise only after it ships" | — |
| 9. Validation plan | 2 | Alpha aligned (0.05); detectable effect stated [C045] | — |
| 10. Usable for decision | 2 | Recommendation, gate and change conditions explicit | — |
| 11. Transparency | 2 | Registry intact; no hidden no-tag markers | — |

## Sample spot-check of references
| Tag | What the document says | What the claim says | What the source says | Match? |
|---|---|---|---|---|
| C005 | Opt-in trials convert at 18.2% in one consultancy's client dataset | Opt-in 18.2%, opt-out 48.8% | "Free Trial (Opt-In) to Paid, Organic, 18.2%" (S001) | Yes |
| C007 | Card-required trials convert at about 30%, over 5x no-card | Same | "Free trials that require a credit card see 30% free-to-paid conversion" (S003) | Yes |
| C010 | FreshBooks Plus at $43/month from March 5, 2026 | Same | "Plus plans will be $43/month" (S004) | Yes |
| C049 | Specialists sell the agency billing job | Same, with FreshBooks/HoneyBook/Bonsai prices | "Pick the tool that turns hours, a retainer, or a signed proposal into a bill" (S011) | Yes (Productive price removed after audit) |
| C053 | Cash payback about 23–43 months | Computed from C047, C050, C046, C051 | Calculation (illustrative baseline) | Yes — recomputed |

## Fixed after the review
- Registry: dollar amounts lost in C041–C044 restored as C047, C050, C051, C053; C034 superseded by C048 (new trial design); C015 superseded by C049 (mis-attributed price removed); C054 added (QuickBooks annual increases).
- Economics restated on gross margin with cash payback in months; Option B cost raised to about 1.5 squad-quarters to include sync and retainer features; delivery score of B lowered.
- "Most likely cause" reworded to "leading candidate"; dataset description corrected; UK e-invoicing gap added.
- Comms: grade-D Harvest claim removed from external proof; unbuilt features marked as roadmap.
- Validation: 95% CI aligned with alpha 0.05; the detectable effect (about a 30% lift) and the fallback when the base case reads inconclusive stated; the leading-metric threshold labelled as a judgement.
- Hidden no-tag markers removed; numbers tagged or left visible as warnings.
