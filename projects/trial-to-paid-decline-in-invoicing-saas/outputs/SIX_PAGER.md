# Trial-to-paid decline in invoicing SaaS: 6 Pager — Gate 1

> Full version with the evidence trail: REPORT.md. Tags [C###] point to the claim registry; numbered notes [^N] point to the references.

| Field | Value |
|---|---|
| Project | Trial-to-paid decline in invoicing SaaS |
| Frontman (PM) | CPO |
| Gate and review date | Gate 1, 2027-01-14 |
| Product development life time (from kickoff to current gate) | 38 days (kickoff 2026-12-07) |
| Review result | pending |
| Date | 2026-12-31 |

## Executive Summary

Why do fewer trials of our invoicing product for small creative agencies convert to paid plans than a year ago? We ask the review to approve the strategy — an agency billing-cycle trial behind a two-week diagnostic gate — and the success criteria for passing to Gate 2 on 2027-04-15.

Open sources do not support "we got too expensive": incumbents raised prices in 2025–2026 [C022][^1][^2][^3]. They do show that free tools now cover basic invoicing [C021][^4] and that specialists sell the agency billing job [C028][^4][^5][^6].

We redesign the trial around the agency's billing moment. The trial extends from 14 to 30 days once the first real client invoice is sent, onboarding builds that invoice with the user, and messaging shifts to retainers. Existing prices stay [C063]. Forecast on an illustrative baseline: agency trial-to-paid up a relative 15–30% [C071], or +11–22 paid accounts and +$440–$880 of new MRR per 1,000 trials [C050]. Cost is about $150k–$220k [C051], with payback 23–43 months after launch [C053]. The niche is small [C066], so the gate comes before build money. The gate first tests whether the cause is signup mix or activation [C057] [C070].

Table 1 — Readiness traffic light (computed from the registry and checks)

| Area | Who confirms | Status | Basis |
|---|---|---|---|
| Evidence base | evidence-auditor, pfs check | green | quality score 98/100, errors 0; review lock: yes |
| Calculations and financial model | data analyst (calc) | amber | calcs.json: yes; Excel workbooks: 4; contains EXAMPLE values |
| Red team objections | red-team subagent | green | objections recorded in the options analysis |
| Data gaps | product lead | red | open gaps: 6 (to be closed by the validation plan) |
| Decision and commitments | decision owner | amber | proposed, awaiting approval |

## Press Release

**Creative agencies can now trial invoicing on their real billing cycle**

*The trial gives an agency time to send its first retainer or milestone invoice instead of ending before it.*

6 September 2027 — Small creative agencies bill in months and milestones, not in days. A design studio of eight people closes a retainer month, sends the invoice and waits for net-30 terms [C055]. A 14-day trial, the most common length in SaaS [C006][^7], often ends before that moment arrives [C070]. Meanwhile, free tools already send a basic invoice at no cost [C021][^4], so a trial that shows only generic invoicing loses the price argument.

Starting today, a new agency trial asks one question first: retainer, milestone or hourly? It then builds the first real client invoice together with the user. Once that invoice is sent, the trial extends from 14 to 30 days, so the agency sends a real invoice and sets its reminders before it decides. Invoices sync into the accounting suite the agency already keeps, so accountants receive clean records and nothing has to be retyped [C028][^4][^5][^6]. Prices for existing customers do not change [C063].

"Agencies do not buy invoicing. They buy a retainer month that closes on time, with the reminders handled. Our trial now leaves room for that," said the CPO.

"We used to run out of trial before our first retainer invoice even went out. This time the invoice was out, the reminder was set and the books matched before we had to choose," said the owner of a small branding studio. (Hypothesis: illustrative quote; no customer interviews have been held yet [C061].)

## FAQ 1: What customer problem are you going to address? What’s the problem scale? What is your product idea?

The product serves small creative agencies of about 2–25 people that sell project and retainer work [C062]. Solo freelancers also sign up for trials, but they mostly need a free invoice template [C056]. The first focus is the agency segment; freelancers are a mix effect to separate out, not the target.

The customer problem is a mismatch between the trial and the agency's billing cycle. An agency's job is to turn retainers, milestones and tracked hours into correct invoices and get paid without chasing [C055]. That moment comes monthly or at a milestone, often after a 14-day trial ends [C070]. At the same time, Zoho Invoice gives up to 1,000 free invoices a year [C012][^4] and Square offers unlimited free invoices [C013][^4]. A trial that demonstrates only generic invoicing competes against free and loses [C021][^4].

Problem scale. Benchmarks put good free-trial conversion at 8–12% and great at 15–25% [C009][^8]; the median is about 8% [C008][^9]. Our own funnel data was not shared for this work [C061], so we plan on an illustrative baseline: 1,000 trial starts a month, blended conversion about 8% now against about 10% a year ago, $40 average revenue per paid account [C047]. On that baseline the decline costs 1,000 × (10% − 8%) = 20 paid accounts, or 20 × $40 = $800 of new monthly recurring revenue, per monthly cohort (inference from [C047]). 

Market size. In 2022 the United States had 48,125 firms with payroll and fewer than 25 employees in advertising, PR and graphic design [C066][^15]. At $40 a month that is at most $23M a year [C067]. If 40% would use a separate invoicing tool and we reach 5% of them, that is about 960 accounts, or $0.46M a year; both shares are assumptions [C068]. The illustrative 600 agency trials a month would equal 15% of all such US firms every year [C067], so the gate checks the real trial volume first. EU and UK agencies are not counted.

Expected effect: agency-segment trial-to-paid from 12% to 13.8–15.6% [C050], read in the A/B test on 2027-08-31 and reached for all new trials by 2027-12-31.

Table 2 — Target segments and value proposition

| Segment | Needs | Value proposition |
|---|---|---|
| Small creative agencies, 2–25 people (core) [C062] | Turn retainers, milestones and hours into correct invoices; get paid without chasing; keep the accounting suite they already use [C055] | A trial that lasts until the first real invoice is out; guided retainer and milestone invoices; sync into the books [C028][^4][^5][^6] |
| EU agencies under e-invoicing mandates (emerging) [C017] [C018][^10][^11] | Stay compliant with structured e-invoicing without changing the whole stack [C059] | Compliance status shown in the trial where the rule applies, once the product audit confirms it |
| Solo freelancers (secondary, not now) [C056] | Send a professional invoice for free | Lighter path after signup qualification; a free tier is a later test, not part of this plan [C035][^4][^12][^13] |

**Product vision.** In three years we are the billing layer small creative agencies use to turn retainers, milestones and hours into paid invoices, synced into whatever accounting suite they keep [C028] [C055][^4][^5][^6]. This differs from what exists in two ways. Free tools stop at the generic invoice, and accounting suites treat invoicing as a feature of the books. Agency specialists such as Bonsai and HoneyBook already sell the job [C072][^5], but with short card-gated trials [C016][^6]; we compete on a trial that respects the billing cycle and on sync rather than replacement.

## FAQ 2: How does this product idea benefit the company? How does it align with the company’s strategic moves? Why now is the right time to do this?

**Benefit.** The plan grows paid accounts without touching prices. The success metric is paid agency accounts per 1,000 trial starts, not the headline rate, because a card-gated trial would lift the rate while cutting trial starts by about two-thirds [C026] [C036][^7][^14]. On the illustrative baseline, a 15–30% relative lift in agency conversion adds about 11–22 paid accounts per 1,000 trials, from 80 to 91–102 [C050]. Each paid account is worth about $1,070 of lifetime gross profit, or about $140k–$280k for a year of cohorts [C053].

**Strategic fit.** We position as the agency billing layer that syncs into accounting suites instead of competing with them [C028][^4][^5][^6]. Generic invoicing is free elsewhere [C021][^4]; agencies pay for their specific billing job [C072][^5].

**Why now.** Three things changed around the same 14-day trial [C038][^4][^5][^6], and waiting has a price:

- Incumbents raised prices: FreshBooks Plus is $43 a month from March 2026 [C010][^1], QuickBooks Online costs $38–$340 a month [C011][^2] and its prices typically rise once a year [C054][^2]. We see no reason to discount, though our own price against specialists is still unchecked [C064].
- Harvest moved to seat plus usage pricing after its 2025 acquisition [C029][^3]. Some of its agency customers may look for alternatives during 2026–2027 renewals (competitor-reported, weak evidence).
- E-invoicing mandates arrive: Belgium since January 2026 [C017][^10], Germany sending from January 2027 for larger firms and January 2028 for all [C018][^11]. Compliance becomes a reason to switch [C059].
- If nothing changes, conversion keeps drifting down over the next two quarters [C033][^4][^5][^6][^11].

**Cannibalisation.** None on price: existing customers keep their plans [C063]. The effect applies to new trials only, so it is incremental by design. One trade-off is real: engaged agencies on the extended trial pay us up to 16 days later. Part of any measured lift may come from better signup mix rather than activation; the diagnostic gate splits the two before we count the effect.

Table 3 — Three-year impact forecast (excluding VAT, not a budget)

| Metrics | 2027 | 2028 | 2029 | Total |
|---|---|---|---|---|
| Output: revenue uplift, $k (forecast, illustrative baseline) [C069] | 4–8 | 47–93 | 85–171 | 136–272 |
| Output: gross profit uplift at 80% margin, $k [C065] [C069] | 3–7 | 37–75 | 68–136 | 109–218 |
| Input: build cost, $k [C051] | 150–220 | not estimated | not estimated | 150–220 |
| Input: trial starts per month (held flat) [C047] | 1,000 | 1,000 | 1,000 | — |
| Input: agency trial-to-paid, from 12% [C050] | 13.8–15.6% from September | 13.8–15.6% | 13.8–15.6% | — |
| Input: extra paid accounts per monthly cohort [C050] | 11–22 | 11–22 | 11–22 | — |
| Input: revenue per paid account and churn [C047] | $40 a month, 3% a month | $40 a month, 3% a month | $40 a month, 3% a month | — |
| Input: extra paid accounts on the books at year end (inference from [C047] [C050]) | 41–83 | 139–278 | 207–413 | — |

By the end of 2029 the cumulative result runs from about −$111k (low effect, high cost) to +$68k (high effect, low cost) (inference from [C051] [C069]). On these assumptions the plan does not clearly pay back inside three years. That is the reason for the order of work: the gate first, then a small first slice, then the rest of the build. The calculation is in Appendix A. Amounts exclude VAT and sales tax.

**Costs.** The diagnostic gate takes two weeks: about 0.5 person-month of analyst time for cohort analytics by segment and about 1 person-month of engineering for a feature flag on trial logic. Their cost in dollars is not estimated; team rates are not in the data. The full build of the chosen option takes about 1.5 squad-quarters, roughly $150k–$220k fully loaded [C051]. That includes retainer and milestone templates and accounting-suite sync if they are not already in the product. E-invoicing work is not sized until the compliance audit. Support and maintenance after launch are not estimated. Cumulative cash payback takes about 23–43 months after launch, about 27–33 months at the mid effect [C053].

## FAQ 3: Which stakeholders have signed off on your estimates and assumptions? Were there any concerns raised during these meetings? What commitments do you have from teams you need support from?

No stakeholder meetings have been held. The estimates rest on open sources and on an illustrative baseline [C047], and no team has signed off on them yet. The recommended option and four commitments are recorded in the decision register, but the CPO and the named owners still have to confirm them at the committee. Each meeting below is planned inside the diagnostic gate, by 2027-01-29. The questions listed are what we will ask; they are not concerns already raised.

Table 4 — Stakeholders and commitments

| Stakeholder department | Whom you have spoken to | Concerns, takeaways, agreements |
|---|---|---|
| Other teams | Meeting not held; Analytics and Engineering planned by 2027-01-22 | To agree: Head of Analytics owns the cohort split and activation funnel; Engineering sizes the trial-logic flag (about 1 person-month) and the e-invoicing audit |
| Back office (Legal, finance) | Meeting not held; planned by 2027-01-22 | Finance to replace example unit-economics inputs (variable costs 20%, CAC $300) [C065]; Legal to confirm Peppol / EN 16931 obligations in Belgium and Germany [C017] [C018][^10][^11] |
| Billing / Pricing | Meeting not held; planned by 2027-01-22 | No price change for existing customers [C063]; trial-extension logic in billing; price check against Productive, Bonsai and HoneyBook [C064] |
| Customer Support | Meeting not held; planned by 2027-01-22 | Support load of 30-day trials; tickets about Peppol as an early signal of compliance gaps [C059] |
| Sales | Meeting not held; planned by 2027-01-22 | The data does not describe a sales-assisted motion; to confirm whether Sales touches agency trials at all |
| Marketing | Meeting not held; planned by 2027-01-22 | Head of Marketing owns agency positioning and fewer generic "free invoice" keywords [C040] |

## FAQ 4: What are the risks (CX, T&S, etc.) for the customers and the company?

The main company risk is diagnostic: if the decline is mostly signup mix, the agency-segment lift will not show in the blended rate [C057]. The gate exists to catch this before build money is spent. The main customer risk is regulatory: an EU agency that needs structured e-invoicing cannot use a tool that lacks it [C059]. Our compliance status is unknown. Customer-experience risks are moderate: a longer trial may lower urgency, since the industry default is 14 days [C006][^7]. Trust and safety risks specific to this change were not identified in the data; the extension adds no new data collection.

Table 5 — Risks and mitigation

| Risks | Blocking/Non blocking* | Mitigation Plan |
|---|---|---|
| Decline is mostly signup mix; the agency lift does not show in the blended rate [C057] | Blocking | Diagnostic gate splits conversion by segment and channel for both years; if mix dominates, budget moves to acquisition qualification and the trial change shrinks to messaging [C040] |
| Our product is not e-invoicing compliant in Belgium and Germany [C059] | Blocking for scaling | Compliance audit with Engineering inside the gate; if it fails, compliance becomes the first build item in EU markets |
| A longer trial lowers urgency [C006][^7] | Non blocking | Extension only after a real invoice is sent; A/B test against the 14-day control |
| Specialists copy the agency message [C072][^5] | Non blocking | Back the message with suite sync and compliance, not words alone |
| Real agency trial volume is below the illustrative 600 a month [C067] | Blocking for the full build | The gate counts agency trials by country first; below 300 a month there is no conversion test and only the first slice is built |
| Our price against agency specialists is unknown [C064] | Non blocking | Price check against Productive, Bonsai and HoneyBook inside the gate |
| Payback is long: 23–43 months after launch, and most of the range does not pay back by the end of 2029 [C053] [C069] | Blocking for the full build | Gate before build; only the first slice before the 12 April read; leading activation metric read at 6 weeks; stop if counter-metrics breach |
| Final conversion read needs large samples: about 5,400 agency trials per arm for a 15% lift [C045] | Non blocking | Use the leading metric (first real invoice in week 1) for the interim decision; the final read only confirms large effects |

Note — * Blocking Risk: the risk that blocks passing to the next stage and the product launch in the absence of an agreed mitigation plan with resource allocation (if required).

## FAQ 5: What are the success criteria and estimated date for Gate 2?

The simplest and fastest way to test problem-solution fit is to use data we already own. The diagnostic gate runs for two weeks on internal trial cohorts and product events. It answers whether agencies, not just freelancers, convert less, and whether they fail to send a real invoice inside 14 days [C070]. Lost-trial interviews add the customer's own words. The A/B test then checks the leading signal: more agency trials sending a real invoice in week 1.

Success means the cause is confirmed and the leading signal moves. A full read of trial-to-paid is not feasible by Gate 2. At about 600 agency trials a month, detecting a 15% lift needs about 5,400 trials per arm, roughly 18 months; a 30% lift needs about 1,400 per arm, roughly 5 months [C045]. Gate 2 therefore judges the cause and the leading metric, not the final conversion.

Table 6 — Hypotheses and success criteria

| Hypothesis | Verification method | Success criteria |
|---|---|---|
| Agencies do not send a real invoice inside 14 days [C070] | Activation funnel from product events (2 days) | Most agency first invoices are sent after day 14, and conversion is much higher for trials that sent one before day 14 |
| The decline is not only signup mix [C057] | Trial-to-paid by segment and channel, this year against last (2–3 days) | Agency-segment conversion fell, not just the blended rate |
| Generic positioning loses to free tools and specialists [C028][^4][^5][^6] | 10–15 lost-trial interviews (2 weeks) | Lost agencies name "a free tool is enough" or a specialist, not bugs or price |
| Guided onboarding plus the billing-cycle trial lifts activation [C071] | A/B test, 50/50, on new agency trials | Share of agency trials sending a real invoice in week 1 at least a relative 30% above control by 12 April (team threshold); trial starts per visitor no more than 15% below control. Conversion is read on 31 August, 90-day churn by 30 November |
| Our e-invoicing status does not disqualify EU trials [C059] | Product audit with Engineering (1 day) | Compliant, or a sized plan to become compliant |

Table 7 — Timeline to Gate 2

| Period | Key outputs |
|---|---|
| 2027-01-14 | Gate 1: committee decision; data access for the analyst; stakeholder meetings booked |
| 2027-01-18 — 2027-01-29 | Diagnostic gate: agency trial volume, cohort split, activation funnel, compliance audit, price check |
| 2027-02-04 — 2027-02-05 | Choice between the trial redesign and acquisition qualification recorded; lost-trial interviews finished |
| 2027-02-08 — 2027-02-26 | First slice built: guided first invoice and the trial-extension flag |
| 2027-03-01 — 2027-04-12 | A/B test running; agency landing pages live from 15 March; first read of the leading metric |
| 2027-04-15 | Gate 2 review |

**GATE2 date:** 2027-04-15

## FAQ 6: Do you have any requests between Gate 1 and Gate 2? What are your available resources (team size, etc.)?

We have three requests.

- **Data access.** Read access to trial cohorts by channel, company size and product events. This is a blocker: without it the gate cannot separate mix from activation [C061].
- **People for the gate.** About 0.5 person-month of an analyst and about 1 person-month of an engineer in January 2027. Without them we run the gate with current staff, and it takes longer than two weeks.
- **Finance inputs.** Real variable cost share and blended CAC to replace the example values [C065]. Without them the financial model stays amber, and the payback range stays wide.

The build budget of about $150k–$220k [C051] is not requested now. It is requested only if the gate confirms the cause.

Current team size is not known from the data. Owners are named by role: Head of Analytics for the gate, product leads for Activation and Growth, and Head of Marketing for positioning.

**Recommended decision** (version of 31 December; it replaces the one of 7 December). Run the two-week diagnostic gate, then fund the agency billing-cycle trial in two steps. Step one is the first slice: the guided first invoice and the 30-day extension after a real invoice. Step two is sync, templates and the full build, and it opens only after the 12 April read. The gate also decides between this and acquisition qualification, and whether e-invoicing compliance goes first. Prices for existing customers stay unchanged. Review on 2027-04-15. Triggers: agency-segment conversion held steady (the decline is mix), agency trials are below 300 a month, any counter-metric passes its stop threshold, or the e-invoicing audit fails in EU markets.

## REFERENCES

[^1]: Price Change 2026 - FreshBooks / www.freshbooks.com. — URL: https://www.freshbooks.com/faq-price-change (accessed 07.12.2026). — **S004**, evidence grade A.
[^2]: QuickBooks Pricing 2026: How Much Does QuickBooks Cost? - NerdWallet / www.nerdwallet.com. — URL: https://www.nerdwallet.com/business/software/learn/quickbooks-alternatives-signs (accessed 07.12.2026). — **S008**, evidence grade C.
[^3]: Harvest Price Increase 2026 - What Changed + What to Do? / productive.io. — URL: https://productive.io/blog/harvest-price-increase/ (accessed 07.12.2026). — **S012**, evidence grade D.
[^4]: Best Free Invoicing Software for Small Businesses - NerdWallet / www.nerdwallet.com. — URL: https://www.nerdwallet.com/business/software/best/free-invoice-software (accessed 07.12.2026). — **S006**, evidence grade C.
[^5]: Best Invoicing Software for Agencies (2026) | Toolradar / toolradar.com. — URL: https://toolradar.com/guides/best-invoicing-software-for-agencies (accessed 07.12.2026). — **S011**, evidence grade C.
[^6]: Bonsai Pricing: Basic, Essentials, Premium and Elite / www.lilachbullock.com. — URL: https://www.lilachbullock.com/bonsai-pricing/ (accessed 07.12.2026). — **S016**, evidence grade C.
[^7]: The SaaS Conversion Report: A new look at free-to-paid conversion | ChartMogul / chartmogul.com. — URL: https://chartmogul.com/reports/saas-conversion-report/ (accessed 07.12.2026). — **S003**, evidence grade B.
[^8]: What is good free-to-paid conversion / www.lennysnewsletter.com. — URL: https://www.lennysnewsletter.com/p/what-is-a-good-free-to-paid-conversion (accessed 07.12.2026). — **S015**, evidence grade B.
[^9]: SaaS Conversion Rate Benchmarks 2026: Free Trial + 6 Fixes / userpilot.com. — URL: https://userpilot.com/blog/free-trial-conversion-rate/ (accessed 07.12.2026). — **S002**, evidence grade C.
[^10]: Belgium B2B E-Invoicing Mandate: What Changes from January 2026 / www.fiskaly.com. — URL: https://www.fiskaly.com/blog/belgium-b2b-e-invoicing-mandate-2026-peppol (accessed 07.12.2026). — **S010**, evidence grade B.
[^11]: E-Invoicing in Europe 2026: Complete roadmap of mandates and deadlines / www.fiskaly.com. — URL: https://www.fiskaly.com/blog/e-invoicing-mandates-in-europe-2026 (accessed 07.12.2026). — **S009**, evidence grade B.
[^12]: Starting Users with Premium Trials can Boost Conversion / cxl.com. — URL: https://cxl.com/blog/reverse-trial-strategy (accessed 07.12.2026). — **S013**, evidence grade D.
[^13]: Reverse Trials: Examples - by Elena Verna / www.elenaverna.com. — URL: https://www.elenaverna.com/p/reverse-trials-examples (accessed 07.12.2026). — **S014**, evidence grade C.
[^14]: SaaS Free Trial Conversion Rate Benchmarks – First Page Sage / firstpagesage.com. — URL: https://firstpagesage.com/seo-blog/saas-free-trial-conversion-rate-benchmarks/ (accessed 07.12.2026). — **S001**, evidence grade C.
[^15]: 2022 SUSB Annual Datasets by Establishment Industry (Statistics of U.S. Businesses) / U.S. Census Bureau, www.census.gov. — URL: https://www.census.gov/data/datasets/2022/econ/susb/2022-susb.html (accessed 31.12.2026). — **S017**, evidence grade A.

## APPENDIX A Calculations

Assumptions: average revenue per paid account $40 a month and churn 3% a month are an illustrative baseline [C047]; variable cost share 20% and CAC $300 are examples, to be replaced with finance data [C065].

Table A.1 — Unit economics

| Formula | Calculation | Result |
|---|---|---|
| CM = ARPU × (1 − variable cost share) | 40.00 × (1 − 0.20) = 40.00 × 0.80 | **CM = 32.00** |
| Average paying lifetime = 1 / churn | 1 / 0.03 | **33.33 months** |
| LTV = CM / churn | 32.00 / 0.03 | **LTV = 1066.67** |
| LTV/CAC | 1066.67 / 300.00 | **3.56** (criterion ≥ 3) |
| CAC payback = CAC / CM | 300.00 / 32.00 | **9.38 months** |

**Conclusion (inference):** LTV/CAC ≥ 3 holds up to churn ≈ 3.56% a month, up to CAC ≈ $355.56 and up to a variable cost share of 32.5%, each with the other inputs unchanged. Two of the inputs are examples [C065], so finance must confirm them before Gate 2.

Table A.2 — Traction model per 1,000 trial starts

| Formula | Calculation | Result |
|---|---|---|
| Paid accounts today = agency trials × 12% + freelancer trials × 2% | 600 × 0.12 + 400 × 0.02 = 72 + 8 | **80** [C047] |
| Agency conversion, conservative = 12% × 1.15 | 12 × 1.15 | **13.8%** [C050] |
| Agency conversion, base = 12% × 1.3 | 12 × 1.3 | **15.6%** [C050] |
| Extra paid accounts, conservative = 600 × 13.8% − 72 | 82.8 − 72 | **10.8, about 11** [C050] |
| Extra new MRR per monthly cohort = 22 × $40 | 22 × 40 | **$880 (top of range)** [C050] |

The three-year forecast in Table 3 adds monthly cohorts from September 2027 with 3% monthly churn: accounts on the books after n months = extra accounts × (1 − 0.97^n) / 0.03, and yearly revenue = sum of monthly accounts × $40. Trial volume is held flat at 1,000 a month [C047]. Check for the low end: after 4 months 10.8 × (1 − 0.97^4) / 0.03 = 41 accounts; 2027 revenue = (10.8 + 21.3 + 31.4 + 41.3) × $40 ≈ $4.2k.

Market check: (32,605 + 15,520) firms × $40 × 12 = $23.1M a year; × 40% × 5% = $0.46M a year [C066] [C068].

Table A.3 — Scenarios

| Scenario | Agency lift | Extra paid accounts per 1,000 trials | Lifetime gross profit per year of cohorts | Payback of $150k–$220k |
|---|---|---|---|---|
| Base | 22% relative [C071] | about 16 | about $200k | about 27–33 months after launch [C053] |
| Conservative | 15% relative [C071] | about 11 | about $140k [C053] | up to about 43 months [C053] |
| Adverse | none: the decline is mix [C040] | 0 | 0 | switch to acquisition qualification before build money is spent |

**Conclusion (inference):** the plan pays back only in the medium term even in the base case. The sensitivity that matters most is the cause of the decline, which is why the gate comes first.

## APPENDIX B Excel models

Abbreviations in sheet names: MAU — monthly active users; LTV — lifetime value; CAC — customer acquisition cost; ARPU — average revenue per user; AOV — average order value.

Table B.1 — Excel workbooks

| File | Sheets | What to edit |
|---|---|---|
| cohort_retention.xlsx | Input · Cohorts · Retention metrics | cohort sizes, retention curve |
| growth_model.xlsx | Input · 12-month model | MAU, growth, conversion, AOV, take rate |
| market_sizing.xlsx | Input · Funnel · PESTEL | PAM, funnel shares, environment factors |
| unit_economics.xlsx | Input · Unit economics · LTV CAC sensitivity | ARPU, variable costs, CAC, churn |

## APPENDIX C Options considered and red-team objections

Table C.1 — Options and verdicts

| Option | Forecast effect | Score (1–5, judgement) | Verdict | Strongest objection and answer |
|---|---|---|---|---|
| Keep as is | Slow decline over two quarters [C033] | 2.8 | Rejected | "Wait" without a diagnostic is not a decision |
| Agency billing-cycle trial and positioning | Agency trial-to-paid up 15–30% relative [C071] | 3.3 | Chosen, behind the gate | "The 14-day trial existed last year too" [C038]: the gate must show what changed year on year before build money |
| Reverse trial with a free tier | −10% to +25% relative [C035] | 2.3 | Follow-up test for freelancers | Evidence is anecdotal and from collaboration tools [C030] |
| Card-required trial | Rate up 3–5x, trial starts down about two-thirds; paid accounts per visitor −20% to +20% [C036] | 3.1 | Rejected as primary | Games the rate instead of fixing the cause [C026] |
| Qualify acquisition | Blended rate recovers if the cause is mix; agency conversion unchanged [C040] | 3.1 | Fallback, chosen by the gate if mix dominates | Treats a symptom if agency conversion fell too |
| Wind down or hand off | Frees capacity, forfeits recurring revenue [C037] | 1.6 | Rejected | Premature without an internal diagnosis [C061] |

Scores weight paid accounts per visitor at 30%, revenue per new account 20%, strength of evidence 20%, delivery within one quarter 15% and risk to existing customers 15% [C060]. They are expert judgement, not a calculation.
