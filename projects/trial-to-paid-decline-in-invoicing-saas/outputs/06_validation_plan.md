# Validation plan: Trial-to-paid decline in invoicing SaaS

> The experiment cards are filled in BEFORE launch. Decision criteria are fixed in advance. Numbers rest on the illustrative baseline [C047] and are re-computed once the diagnostic gate delivers real figures [C061].

## Hypothesis 0 (diagnostic gate): the decline is mainly mix, not activation [C057] vs [C070]

### Expected change
- Not an intervention — a measurement. We expect the blended rate to have fallen by about 2 percentage points year on year (10% to 8% in the illustrative baseline [C047]), and we need to know how much of that is mix and how much is agency-segment conversion.

### Comparison baseline
- Same calendar months last year vs this year; trials split by company size (signup field or enrichment), channel and country. Share of trials that sent a real client invoice before trial end, both years. Number of agency trials a month, by country.

### Observation window
- 18–29 January 2027, two weeks of analyst work, before any build starts. Decision recorded by 4 February.

### Counter-metrics
| Counter-metric | Stop threshold |
|---|---|
| Data quality: share of trials with unknown segment | Above 30% → enrich or interview before deciding |
| Seasonality distortion (December/January trials) | Compare like-for-like months only |

### Decision criteria
- Go B: agency-segment conversion fell by at least half of the blended drop, and fewer than half of agency trials send a real invoice in the trial (a team judgement threshold).
- Go E (acquisition) + B messaging only: agency-segment conversion held within 1 percentage point and the freelancer/low-intent share rose.
- Compliance first: the decline is concentrated in Belgium/Germany and the audit shows no Peppol/EN 16931 support [C059].

### Test type, cost, owner
- Desk analysis + product audit; about 0.5 analyst-month; owner: Head of Analytics.

### If the trial volume is not what we assumed
- 600 or more agency trials a month: the plan stands. 300–600: only the first slice is built and the test needs up to twice as long. Below 300: no A/B test on conversion; we decide on the leading metric and the interviews (300 is half of the illustrative baseline [C047], a team judgement threshold).

## Hypothesis 1: agency onboarding + billing-cycle trial lifts agency trial-to-paid [C071]

### Expected change
- Agency-segment trial-to-paid up a relative 15–30% (12% to 13.8–15.6% in the illustrative baseline) by the read on 31 August 2027 [C071] [C050]; leading metric: share of agency trials sending a first real invoice in week 1 up by at least a relative 30% (a team judgement threshold, not a sourced benchmark; to be recalibrated on gate data).

### Comparison baseline
- A/B test, 50/50 split of new agency trials (identified at signup); control = current 14-day trial and onboarding.
- Sample size: about 5,400 agency trials per arm for a 15% relative lift, about 1,400 per arm for 30% (alpha 0.05, power 80%) [C045]. At about 300 agency trials per arm per month this is about 18 vs 5 months [C045]; therefore the final read targets the 30% effect, and the 6-week interim read uses the leading activation metric, which has a higher base rate and larger expected effect.

### Observation window
- Enrolment 1 March – 31 July 2027. Read of the activation metric on 12 April; conversion read on 31 August, when the last 30-day trials have ended; 90-day retention read by 30 November.

### Counter-metrics
| Counter-metric | Stop threshold |
|---|---|
| 90-day logo churn of new paid accounts | Variant worse than control by more than a relative 20% |
| Revenue per new paid account | Variant lower than control by more than 10% |
| Days from trial start to first payment | Variant longer by more than 14 days on average with no conversion gain |
| Trial starts per visitor (signup qualification friction) | Down more than 15% vs control |

### KPI of two planes
| Plane | Metric | Formula |
|---|---|---|
| Business | Revenue/MRR | payments × average check (per period) |
| Business | Payers | unique payers per period |
| Business | Conversion to payment | payers / registered |
| Business | LTV/CAC | (average check × margin × repeat purchases) / CAC |
| Product | Paid agency accounts per 1,000 trial starts (north-star) | paid agency accounts / trial starts × 1,000 |
| Product | First real invoice in week 1 (leading) | agency trials sending a real client invoice by day 7 / agency trials |
| Product | 90-day churn of new accounts (counter-metric) | new paid accounts churned by day 90 / new paid accounts |

### Decision criteria
- Continue (roll out to 100%): leading metric up at least a relative 30% at 6 weeks AND at 5 months agency conversion up with the 95% confidence interval above zero (alpha 0.05, the same as the sizing); the 5-month read can detect only about a 30% lift [C045], so a base-case 22% lift may read as inconclusive — in that case decide on the leading metric and 90-day retention, and extend the test by up to 3 months, with no counter-metric past its threshold.
- Change: leading metric up but conversion flat → keep onboarding, drop the trial extension, test Option C (reverse trial) next.
- Stop: leading metric flat at 6 weeks, or any counter-metric past its stop threshold → revert; return to options with the diagnostic data.

### Test type, cost, owner
- A/B test behind a feature flag; about 1.5 squad-quarters, about $150k–$220k [C051]; owner: Product lead, Activation; analysis: Head of Analytics.

## Hypothesis 2: agency positioning raises the agency share of trials [C040] [C028]

### Expected change
- Agency share of trial starts up from 60% (illustrative [C047]) toward 70% within one quarter, with total paid accounts not falling.

### Comparison baseline
- Before/after on new landing pages (live 15 March 2027), adjusted for seasonality using last year's same months; paid-keyword cut measured as a holdout by region where possible.

### Observation window
- 8 weeks after launch of the new pages.

### Counter-metrics
| Counter-metric | Stop threshold |
|---|---|
| Total trial starts | Down more than 25% without a rise in paid accounts |
| Paid accounts per month | Below the pre-launch 4-week average |

### Decision criteria
- Continue if the agency share rises and paid accounts hold; change the message if traffic holds but the agency share does not move; stop the keyword cut if paid accounts fall.

### Test type, cost, owner
- Marketing change + analytics; owner: Head of Marketing.

## Lost-trial interviews (qualitative check of C028 and C070)
- 10–15 interviews with agencies whose trial ended without payment in the last 3 months; consent and no personal data in notes; questions: what they compared us with, what they tried to bill, where they stopped. Owner: Product lead; done by 5 February 2027, in parallel with the gate.
