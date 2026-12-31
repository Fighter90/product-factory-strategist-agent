# Product strategy: Trial-to-paid decline in invoicing SaaS

> Chosen option: B — agency billing-cycle trial and agency-job positioning, behind a two-week diagnostic gate that decides between B and E (see 03_options.md). Every number has a claim tag; economics use an illustrative baseline [C047] until internal data replaces it [C061].

## Vision
- In three years we are the billing layer small creative agencies use to turn retainers, milestones and hours into paid invoices, synced into whatever accounting suite they keep [C028] [C055].
- What we believe: generic invoicing is free now [C021]; agencies pay for their specific billing job [C072]; compliance with e-invoicing mandates becomes a must-have in the EU [C017] [C018].

| Goal | Metric | Today | Target | Date | Basis |
|---|---|---|---|---|---|
| Restore conversion | Agency-segment trial-to-paid | 12% (illustrative) [C047] | 13.8–15.6% [C050] | A/B read 2027-08-31, all new trials by 2027-12-31 | [C071] |
| Grow paid accounts, not just the rate | Paid accounts per 1,000 trials | 80 [C047] | 91–102 [C050] | 2027-12-31 | [C050] |

- Tenets:
  - We optimise paid accounts per visitor, not the trial-to-paid rate, even when a gated trial would make the rate look better — because the rate can be gamed [C026].
  - We sell the agency billing job, not "invoicing", even when "free invoice" keywords bring more signups — because generic invoicing is free elsewhere [C021].
  - We sync into accounting suites instead of competing with them [C028].
  - We do not change prices for existing customers [C063].

## Audience and its job
| Segment | Who | Size [C###] | Job (JTBD): "When …, I want …, so that …" | Entry barrier | Priority |
|---|---|---|---|---|---|
| Small creative agencies | Studios of about 2–25 people [C062] | 60% of trials (illustrative) [C047] | When a retainer month or project milestone closes, I want the right invoice out on time and the reminders handled, so that cash flow is predictable [C055] | Billing moment falls after the trial [C070] | First |
| EU agencies under mandates | Belgium now, Germany from 2027 [C017] [C018] | Not measured [C061] | When the mandate applies, I want compliant e-invoices without changing my stack, so that I avoid penalties [C059] | Proof of compliance | First, if gap 3 confirms |
| Solo freelancers | Independent creatives [C056] | 40% of trials (illustrative) [C047] | When I finish a job, I want a professional invoice for free [C056] | Free tools are enough [C021] | Not now (Option C test later) |

## Alternatives
| How they solve it today | Why they choose it | Weakness | Risk to us | Source |
|---|---|---|---|---|
| Free invoicing (Zoho Invoice, Square) | Free, capable for basics [C012] [C013] | No retainers, approvals or team time | Absorbs freelancers [C021] | S006 |
| Accounting suites (FreshBooks, QuickBooks, Xero) | Full books, accountant channel | Rising prices [C010] [C011] | Agencies see invoicing as "included" | S004, S008 |
| Agency specialists (Bonsai, HoneyBook, Productive, Harvest) | Job-specific billing [C072] | Short card-gated trials [C016]; Harvest pricing turmoil [C029] | Own our target positioning | S011, S012, S016 |
| Spreadsheets and bank transfer | Free, familiar | Manual chasing, no compliance | Default for the smallest studios | — |

## Value proposition
- For small creative agencies that bill retainers and milestones, our product is the agency billing layer that turns closed work into paid invoices and syncs them to the books; unlike free invoice tools, we handle retainers, milestones and team hours, and unlike accounting suites we are built around the agency billing cycle [C072] [C028] [C055].

| Stage | Today: action and pain | Loss [C###] | Tomorrow: what changes | Stage metric |
|---|---|---|---|---|
| Signup | Generic "invoicing" promise attracts freelancers | Low-intent mix [C057] | Signup asks billing model and team size | Agency share of trials |
| First session | Empty invoice editor | No path to the agency's real invoice [C070] | Guided setup of the first retainer or milestone invoice | First real invoice sent |
| Trial window | Trial ends before the billing moment | 14-day default [C006] | Trial extends to 30 days when the first real invoice is sent | Trials that sent a real invoice and set reminders |
| Decision | Compare with free tools | Price argument lost [C021] | Value shown: first real invoice sent, reminders set, books in sync | Trial-to-paid, agency segment |

## Chosen direction
- The bet: keep pricing, redesign the trial around the agency billing moment and reposition on the agency job [C028] [C055]. The strongest red-team objection — a 14-day trial existed last year too, so it cannot alone explain the drop [C038] — is answered by the diagnostic gate: build money is committed only after we see what changed year on year.
- **Initiative 1 — Diagnostic gate (18–29 January 2027):** split conversion by segment and channel for both years; measure the share of trials sending a real invoice, and the real number of agency trials a month; audit e-invoicing compliance; check our price against Productive, Bonsai, HoneyBook [C064]. **Result by 4 February:** B vs E decision recorded.
- **Initiative 2 — Agency onboarding (February–March 2027):** signup qualification; guided first retainer/milestone invoice; accounting-suite sync on the first screen. **Result by 12 April:** share of agency trials sending a real invoice in week 1 up against control.
- **Initiative 3 — Billing-cycle trial (A/B from 1 March 2027):** extend to 30 days on first real invoice; reminder at the client's due date. **Result by 31 August:** agency trial-to-paid lift read against control [C071].
- **Initiative 4 — Agency positioning and compliance message (Q1–Q2 2027):** new landing pages and messaging; e-invoicing compliance shown where it applies. **Result by Q2:** agency share of trials up.

| Initiative | Focus | User needs | Solutions (tactics) | Effect (range) | Owner |
|---|---|---|---|---|---|
| 1. Diagnostic gate | Evidence | — | Cohort split, activation funnel, compliance audit, price check | Decision quality | Head of Analytics |
| 2. Agency onboarding | Activation | Get the first real invoice out fast | Qualification, guided invoice, suite sync | Part of 15–30% lift [C071] | Product lead, Activation |
| 3. Billing-cycle trial | Trial model | Reach the billing moment | 30-day extension on first invoice | Part of 15–30% lift [C071] | Product lead, Growth |
| 4. Positioning | Acquisition mix | Understand fit | Agency landing pages, compliance message | Agency share of trials up [C040] | Head of Marketing |

## Roadmap
| Quarter | What we launch | Outcome | Checkpoint / decision |
|---|---|---|---|
| 18–29 January 2027 | Diagnostic gate | Cause split known (mix vs activation vs compliance) | B vs E decision |
| 1 March – 31 July 2027 | Agency onboarding + billing-cycle trial (A/B, 50/50) | More agency trials send a real invoice | Read of the leading metric at 6 weeks, 12 April [C045]; Gate 2 on 15 April |
| August – September 2027 | Conversion read on 31 August; rollout to all new trials from 6 September if the test holds | Agency trial-to-paid 13.8–15.6% [C050] | Committee review 2 September 2027 |
| Q4 2027 | Option C test for freelancers (reverse trial) if B holds | Free base with upgrade path | Go/no-go on free tier |

## Required capabilities
| Capability | Have now | Need | Who / effort (person-months) | When | Bottleneck? |
|---|---|---|---|---|---|
| Cohort analytics by segment | Partly (assumed) [C061] | Segment field at signup | Analyst, 0.5 | Jan 2027 | Yes |
| Experimentation on trial length | Unknown | Feature flag on trial logic | Engineer, 1 | Q1 2027 | No |
| E-invoicing (Peppol/EN 16931) | Unknown — gap 3 | Compliance if missing | Engineering, to be sized | After gate | Possibly |

## Go-to-market
- Channels: agency-focused content and comparison pages (Harvest and Bonsai alternatives) [C029] [C016]; accountant and suite marketplaces for sync; fewer generic "free invoice" keywords [C040].
- Launch order: A/B test on new agency trials → leading-metric read at 6 weeks [C045] → conversion read on 31 August → rollout to all new trials → EU compliance messaging where gap 3 confirms.
- Pricing and packaging unchanged in this phase [C063]; a price check against specialists runs inside the gate [C064].

## Conscious trade-offs
- We do not add a free tier now: it competes where free tools are strongest [C021] and has the weakest evidence [C030]; freelancers are deprioritised and may convert less.
- We do not require a card at trial start: it improves the rate, not paid accounts per visitor [C026] [C036].
- We do not change prices this half [C063], accepting that we leave possible price upside unexplored.
- We accept a longer trial for engaged agencies, which delays first payment by up to two weeks for that group.

## Economics
- Revenue formula: new MRR = trial starts × agency share × agency conversion × ARPA + freelancer starts × freelancer conversion × ARPA.
- Illustrative baseline: 1,000 trial starts per month, blended 8% now vs about 10% a year ago, ARPA $40 per month, churn 3% per month [C047].
- Effect (forecast): +11–22 paid accounts per 1,000 trials, +$440–$880 new MRR per monthly cohort [C050]; about $140k–$280k of lifetime gross profit per year of cohorts [C053].
- By year, if the change is open to all new trials from September 2027: extra revenue of $4k–$8k in 2027, $47k–$93k in 2028 and $85k–$171k in 2029, $136k–$272k in total [C069]. At 80% gross margin [C065] that is $109k–$218k against a cost of $150k–$220k [C051]: by the end of 2029 only the upper half of the range pays back.
- What this means: at 600 agency trials a month the full build is hard to justify on money alone. The first slice (guided invoice and the 30-day flag) goes first; sync and templates are built only after the 12 April read. If the gate finds fewer than about 600 agency trials a month, the payback gets proportionally longer and the build is cut to the first slice.
- Cost: about $150k–$220k for about 1.5 squad-quarters, including retainer/milestone templates and accounting-suite sync if they are not already in the product [C051]. On gross margin, cumulative cash payback takes about 23–43 months after launch (about 27–33 months at the mid effect) [C053]: a medium-term investment, which is why the diagnostic gate comes first and the leading metric is read at 6 weeks.
- Scenarios: base = 22% relative agency lift; conservative = 15% [C071]; adverse = no lift (mix was the cause) → switch to Option E [C040].

## Metrics
- North-star: paid agency accounts per 1,000 trial starts — it rewards both better mix and better activation and cannot be gamed by gating [C026].
- Tree: agency share of trials → share sending a real invoice in week 1 → share sending one by the end of the trial → trial-to-paid (agency) → 90-day retention.
- Counter-metrics: 90-day logo churn of new accounts (alarm: higher than control); revenue per new account (alarm: lower than control); trial starts (alarm: falls more than the agency-share gain explains).

## Risks and mitigation
| Risk | Type | Probability | Impact | Mitigation | Early warning signal |
|---|---|---|---|---|---|
| Decline is mostly mix; B shows no blended lift [C057] | Diagnosis | Medium | High | Gate decides B vs E | Gap 1 result |
| Longer trial lowers urgency (untested; industry default is 14 days [C006]) | Product | Medium | Medium | Extension only after a real invoice | Lower conversion in variant |
| Real trial volume is lower than the illustrative 600 a month; the US universe is only 48,125 firms [C066] [C067] | Economics | Medium | High | First number the gate checks; the build is cut to the first slice | Agency trials in the January export |
| Specialists copy the message [C072] | Competitive | High | Medium | Back message with suite sync and compliance | Competitor landing pages change |
| We are not e-invoicing compliant [C059] | Regulatory | Unknown | High in EU | Compliance audit in gate | Support tickets on Peppol |
