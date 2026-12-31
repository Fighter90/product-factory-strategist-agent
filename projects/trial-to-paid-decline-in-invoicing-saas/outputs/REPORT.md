# Trial-to-paid decline in invoicing SaaS: strategy and rationale

> Assembled 2026-12-31T17:34 by `pfs export`. Tags [C###] — claims, [S###] — sources, [D###] — decisions (see appendices).

## Brief: Trial-to-paid decline in invoicing SaaS

> Filled in at the intake step. Defaults marked "(assumed)" were accepted under QA autopilot and are recorded as assumption claims.

| Field | Value |
|---|---|
| Verbatim request | A B2B invoicing SaaS for small creative agencies: fewer trial accounts convert to paid plans than a year ago. We need to understand why, decide what to change in the product and pricing, and what to tell prospects. The decision goes to the product committee in a month. |
| Refined question | Why has the trial-to-paid conversion rate of our invoicing SaaS for small creative agencies (roughly 2–25 people) fallen versus a year ago — a change in who signs up (mix), in what they experience during the trial (activation), or in how our price/plan compares with alternatives (value/price) — and which product, pricing and messaging changes should we commit to? |
| Decision to be made from this work | The product committee chooses one direction for the next 1–2 quarters: (a) trial/onboarding redesign, (b) pricing & packaging change (free tier / plan restructuring / trial model), (c) repositioning toward an agency-specific job, or a combination — plus what we tell prospects. |
| Goal and success criterion | Restore trial-to-paid conversion to last year's level or better within two quarters (the plan shows the result can be read only by 31 August 2027) without lowering net revenue per new account or raising early churn; success = a committee decision with a validation plan and pre-registered decision criteria. |
| Recipient of the result and format | Product committee (CPO, CEO, Head of Growth, Head of Finance) — a six-pager plus Excel attachments and a short deck (assumed). |
| Constraints (deadline, budget, regulation, brand) | Committee on 2027-01-14, about five weeks after the request. Engineering capacity for one significant change per quarter (assumed). Must respect e-invoicing regulation in our selling markets (EU/UK mandates); no breaking changes for existing paying customers (assumed). |
| Available data and materials | No internal data handed over in this session (assumed: product analytics exists in-house — trial signups by channel, activation events, conversion by cohort — but is not shared). Research relies on open sources; internal metrics enter the work as explicit gaps and as the first validation step. |
| Permitted sources | open sources + materials provided by the user |
| What is out of scope | Enterprise segment, payment-processing pricing (take rate), a full rebrand, hiring plans. |
| Deadline | Committee materials ready by 2027-01-11; committee (Gate 1) on 2027-01-14. |

## The author's implicit hypotheses (to test, not to assume)

1. Something in our product or price got worse relative to alternatives (competitors added free tiers / bundled invoicing).
2. The trial itself no longer lets an agency reach the first real client invoice before it ends.
3. The mix of trial signups shifted (channels, freelancers vs. agencies) — conversion fell because different people sign up, not because the product changed.


---

## Research plan: Trial-to-paid decline in invoicing SaaS

> The research step. Built from the questions that could change the decision. A question with no influence on the decision is struck out.

## Decision and criterion
- The decision the leader will make: which single direction to fund for the next 1–2 quarters — trial/activation redesign, pricing & packaging change, repositioning on the agency billing job, or a combination — and what to tell prospects [C060].
- What will count as sufficient grounds: for each candidate cause of the decline (mix, activation, competitive value/price, compliance) either an open-source answer with a claim tag, or a named internal-data check that can be run in the first two weeks of validation. Internal analytics were not shared [C061], so internal causes remain hypotheses until checked.

## Questions that could change the decision

| # | Question | If "yes" → | If "no" → | Hypothesis | Method | Source/data | The answer counts as found when… | Cost/time | Status |
|---|---|---|---|---|---|---|---|---|---|
| Q1 | Did the mix of trial signups shift toward low-intent segments (freelancers, "free invoice" searchers)? | Fix acquisition/qualification and segment the metric; product change is secondary | Look for causes inside the trial | [C057] | data | Internal: trials by channel and company size, this year vs last | Conversion by segment computed for both years | 2–3 days of analyst time | gap — internal data not shared [C061] |
| Q2 | Do agencies fail to send a first real client invoice within the trial window? | Redesign trial (length / reverse trial / guided first invoice) | Trial mechanics are not the bottleneck | [C070] | data + desk | Internal activation events; open benchmarks on trial length [C006] | Share of trials sending a real client invoice before day 14, by cohort | 2 days | partly answered — benchmark found [C006], internal gap |
| Q3 | Did free tools raise the bar for paying for basic invoicing? | Differentiate on the agency billing job; consider a free tier | Price/packaging is not the issue | [C021] | desk | Competitor pricing pages and reviews | Free alternatives with comparable basic scope identified | 1 day | answered [C012] [C013] [C021] |
| Q4 | Are we more expensive than paid alternatives? | Price cut or cheaper entry plan | Price is not the main driver | — | desk | FreshBooks, QuickBooks, Harvest, Bonsai pricing | Current list prices and recent changes collected | 1 day | answered — incumbents got more expensive [C010] [C011] [C029] [C022] |
| Q5 | Do EU e-invoicing mandates disqualify us during trials? | Ship compliant e-invoicing; make it a headline message | Not a conversion driver for now | [C059] | desk + product audit | Official/advisory mandate trackers | Mandate dates confirmed per market; our compliance status known | 1 day + product check | partly answered [C017] [C018]; our compliance status is a gap |
| Q6 | Would changing the trial model (card-required, reverse trial, freemium) raise paid accounts per visitor, not just the rate? | Change trial model with a controlled test | Keep model, work on activation | [C026] [C027] | desk + test design | Conversion benchmarks [C005] [C007] [C009] [C030] | Expected effect range and trade-offs documented | 1 day | answered as a range; our own effect is a gap |
| Q7 | What do prospects need to hear to start and finish a trial? | Rewrite messaging around the agency job | — | [C028] | desk + interviews | Competitor positioning [C072]; lost-trial interviews | Positioning gap identified; interviews planned | 1 day desk; interviews in validation | partly answered [C072] [C028] |

## What we deliberately do not research, and why
- Enterprise and mid-market billing suites — out of scope per the brief.
- Payment-processing take rate — out of scope; it does not change the trial decision.
- Synthetic (AI) respondent interviews — skipped: without real trial data they would only restate the hypotheses already listed; real lost-trial interviews are placed in the validation plan instead.

## Sources: permitted and blocked
- Permitted: open sources, user-provided materials. Blocked: none specified; no closed customer or competitor data is used.


---

## Situation map: Trial-to-paid decline in invoicing SaaS

## Quick answer
Open sources do not support "we became too expensive": paid incumbents raised prices in 2025–2026 [C010] [C011] [C029] [C022]. They do show that free tools now cover basic invoicing [C012] [C013] [C021], and that specialists sell the agency billing job, not generic invoicing [C072] [C028]. The leading candidate explanations (hypotheses, not yet tested on our data) are (a) more low-intent signups [C057] [C056] and (b) agencies not sending a first real client invoice inside a 14-day trial [C070]. Confidence is moderate (grade C at best) because our own funnel data was not shared [C061]. The biggest unknown is the split of the decline between mix and activation.

## Market
- Free-to-paid benchmarks for free-trial products: 8–12% is good and 15–25% great [C009]; the median is about 8% with a bimodal spread [C008]. Opt-in trials convert at 18.2% in one consultancy's client dataset of SaaS companies [C005] (grade C).
- Trend: incumbent price increases (FreshBooks Plus at $43/month from March 2026 [C010]; QuickBooks Online at $38–$340 per month [C011]) → room for a mid-priced specialist; this is not a reason to discount.
- Trend: capable free invoicing (Zoho Invoice up to 1,000 invoices per year [C012]; Square with unlimited invoices [C013]) → generic invoicing no longer justifies a subscription on its own [C021].
- Trend: Harvest moved to seat plus usage pricing after its acquisition [C029] → some of its agency customers may be looking for alternatives (competitor-reported, grade D); the window is open during 2026–2027 renewals.
- Trend: EU e-invoicing mandates (Belgium live since January 2026 [C017]; Germany sending from January 2027 for larger firms and January 2028 for all [C018]) → compliance becomes a must-have feature in those markets and a reason to switch [C059].
- Trend: trial-model experiments (reverse trials at Canva, Notion, Airtable and others [C020]) → an option for us, with weak evidence in B2B invoicing [C027].

### Market size (order of magnitude)
The user asked about agencies, not about a country, so the only official count we could check is the US one. In 2022 the United States had 48,125 firms with payroll and fewer than 25 employees in advertising, PR and graphic design [C066]. At $40 a month that is at most about $23M a year [C067]. If 40% of them would use a separate invoicing tool and we reach 5% of those, the result is about 960 accounts, or $0.46M a year; both shares are planning assumptions [C068].

What follows for the decision: the niche is small. The illustrative baseline of 600 agency trials a month would equal 15% of all such US firms every year [C067], so either we already sell in many countries or the real trial volume is lower. The diagnostic gate has to check this number first, because payback depends on it. EU and UK agencies are not counted here.

## Competitors
| Player / way (incl. do-nothing and DIY) | Advantage | Growth mechanics | Weakness | Risk to us |
|---|---|---|---|---|
| Free tools (Zoho Invoice, Square, Wave) | Zero price, enough for basic invoicing [C012] [C013] | Freemium, ecosystem upsell | No agency workflows (retainers, approvals, team time) | Absorb freelancers and price-sensitive trial users [C021] |
| Accounting suites (QuickBooks, Xero, FreshBooks) | Accountant-endorsed, full books | Accountant channel, bundles | Price rising [C010] [C011]; generic, not agency-specific | Agencies already on a suite see invoicing as "included" |
| Agency specialists (Bonsai, HoneyBook, Productive, Harvest) | Sell proposal-to-invoice, retainer and time-to-bill jobs [C072] | Content and SEO for agencies; short card-required trials [C016] | Harvest pricing turmoil [C029]; Bonsai has no free plan [C016] | Own the "agency billing" positioning we need |
| Spreadsheets + bank transfer (DIY / do nothing) | Free, familiar | — | Manual chasing, errors, no e-invoicing compliance | Default for the smallest agencies |

## Segments
| Segment | Who | Size [C###] | Job (JTBD) | Today's solution | Entry barrier |
|---|---|---|---|---|---|
| Small creative agencies (core) | Design, branding, digital and content studios of about 2–25 people [C062] | 48,125 US employer firms with fewer than 25 people in advertising, PR and graphic design [C066]; our share of them is not known [C061] | Turn retainers, milestones and tracked hours into correct invoices and get paid without chasing [C055] | Accounting-suite invoicing, agency tools, spreadsheets | The billing cycle is longer than the trial [C070]; switching costs from their current tool |
| Solo freelancers (secondary) | Independent creatives | Not measured [C061] | Send a professional invoice for free [C056] | Free tools [C012] [C013] | Price: free alternatives are good enough [C021] |
| EU agencies under e-invoicing mandates (emerging) | Agencies in Belgium now, Germany from 2027 [C017] [C018] | Not measured | Stay compliant without changing the whole stack [C059] | Accounting suite or e-invoicing add-on | Need for proven Peppol/EN 16931 compliance |

The segment fixed for this work is **small creative agencies**. Freelancers are treated as a channel-mix effect to segment out, not as the target.

## What we know
### Q3–Q4. Competitive value and price
- Free tools cover basic invoicing: Zoho Invoice up to 1,000 invoices per year [C012] (grade C); Square offers unlimited invoices and recurring billing [C013] (grade C).
- Paid incumbents became more expensive: FreshBooks Lite/Plus/Premium at $23/$43/$70 per month from March 5, 2026 [C010] (grade A); QuickBooks Online at $38–$340 per month [C011], with prices typically rising once a year [C054] (grade C); Harvest moved to usage pricing [C029] (grade D, competitor source).
- Agency specialists sell job-specific billing [C072] (grade C); Bonsai runs a 7-day trial with a card required afterwards [C016] (grade C).

### Q6. Trial-model benchmarks
- Most common trial length: 14 days (62% of products) [C006] (grade B).
- Card-required trials convert at about 30%, more than 5x no-card trials [C007] (grade B); in one dataset opt-out trials convert at 48.8% vs 18.2% for opt-in, while visitor-to-trial falls to 2.5% from 8.5% [C005] (grade C).
- Reverse trials: practitioner reports of a 10–40% lift [C030] (grade D, assumption); used by Canva, Notion and others [C020] (grade C).

### Q5. Regulation
- Belgium: structured B2B e-invoicing mandatory since January 1, 2026 [C017] (grade B).
- Germany: receiving mandatory since 2025; sending from January 2027 (turnover above €800k) and January 2028 (all) [C018] (grade B).

## Hypotheses and forecasts
| Hypothesis/forecast | Grounds | What would confirm it | What would refute it |
|---|---|---|---|
| Signup mix shifted toward low-intent users [C057] | ← C032, C021 | Freelancer/"free invoice" channel share up year on year; agency-segment conversion stable | Agency-segment conversion fell as much as the total |
| Agencies don't send a first real invoice inside 14 days [C070] | ← C055, C006 | Conversion much higher for trials that sent a real invoice before day 14; most first invoices are sent after day 14 | Most trials send a real invoice within a week, yet still don't convert |
| Generic positioning loses to free tools and job-specific specialists [C028] | ← C015, C016, C012 | Lost-trial interviews name "free tool is enough" or a specialist | Lost trials cite bugs, missing integrations or price |
| Missing e-invoicing compliance disqualifies EU trials [C059] | ← C017, C018 | Conversion drop concentrated in Belgium and Germany; support tickets about Peppol | No geographic pattern |
| Card-required trial raises the rate but not paid accounts per visitor [C026] | ← C005, C007 | Test shows paid per visitor flat or down | Paid per visitor up |

## What we don't know
| Gap | Why we don't know | How to find out | Cost/time | Does it affect the decision? |
|---|---|---|---|---|
| 1. Our own trial-to-paid rate by segment and channel, this year vs last | Internal data not shared [C061] | Analyst query on trial cohorts by company size and channel | 2–3 days | Yes — separates mix from product causes |
| 2. Share of trials sending a real client invoice before trial end | Internal data not shared | Activation funnel from product events | 2 days | Yes — decides whether trial redesign is the lever [C061] [C070] |
| 3. Our e-invoicing compliance status (Peppol/EN 16931) | Not in the brief | Product audit with engineering | 1 day | Yes for EU markets |
| 4. Why lost trials left, in their words | No interviews in this run | 10–15 lost-trial interviews | 2 weeks | Yes — validates positioning [C061] |
| 5. Reverse-trial effect in B2B invoicing | No published B2B evidence [C030] | Controlled test | 6–8 weeks | Yes — sizes option B |
| 6. UK e-invoicing obligations for our UK customers | Not researched in this run; the brief names UK mandates | Check official UK guidance | 1 day | Only if UK is a material market |

## Contradictions between sources
- C005 vs C007: card-required conversion of 48.8% (First Page Sage, client dataset) [C005] vs about 30% (ChartMogul survey) [C007]. Kept open: different samples and definitions; we use the more conservative ChartMogul figure for planning.
- C008 vs C005: median free-trial conversion around 8% [C008] vs 18.2% for organic opt-in trials [C005]. Resolved as sample difference (broad survey vs one agency's clients); for planning, the 8–12% "good" band [C009] is used.

## Questions that could change the decision
1. Is the decline concentrated in low-intent signups (mix), or did agency-segment conversion fall too? (Gap 1)
2. Do agencies send a first real invoice before the trial ends? (Gap 2)
3. Are EU trials failing on e-invoicing compliance? (Gap 3)


---

## Options: Trial-to-paid decline in invoicing SaaS

> Six meaningfully different bets: do nothing, fix the trial for the agency job, change the free/paid model, change the trial gate, fix acquisition, or exit. Every number carries a claim tag.

## Option A: Keep as is (status quo)
**Essence.** Keep the 14-day no-card trial, current plans and generic "online invoicing" messaging. The base forecast is not "zero": conversion keeps drifting down as free tools and agency specialists squeeze the generic middle [C033].
**What would have to be true.** The decline is temporary or caused by a channel blip that fixes itself [C057]; competitors' price increases pull agencies back to us on their own [C022].
**Effect.** (forecast) Continued slow decline over two quarters [C033].
**Costs and revenue.** No new spend; revenue from new accounts keeps falling with conversion.
**Risks.** German e-invoicing sending obligations from 2027 [C018] give EU agencies a reason to switch to compliant tools.
### Objections
- "The committee asked for a decision; 'wait' without a diagnostic is not one."
- "Price increases by incumbents [C010] help only if prospects find us and see the difference — they currently don't."
**What would refute this option.** Gap 1 shows agency-segment conversion is flat and the whole decline comes from a one-off channel change.

## Option B: Agency billing-cycle trial and agency-job positioning
**Essence.** Keep pricing; redesign the trial around the agency's billing moment. The trial is extended from 14 to 30 days as soon as the user sends a first real client invoice (so value is not held hostage to the client's net-30 terms and an idle trial cannot run forever); onboarding asks "retainer, milestone or hourly?" and builds the first real invoice with the user; e-invoicing compliance is shown where relevant. Messaging moves from "online invoicing" to "get paid for retainers and milestones without chasing", with sync into the agency's accounting suite rather than competing with it [C028] [C055].
**For whom / which job.** Small creative agencies [C062]: turn retainers, milestones and hours into invoices and get paid [C055].
**What would have to be true.** Most agency trials don't send a first real invoice inside 14 days [C070]; this friction became decisive this year because free tools and specialists changed around it, not because the trial changed [C038]; agencies value job-specific billing over free generic tools [C028]; our price is competitive with the specialists [C064].
**Effect.** (forecast) Agency-segment trial-to-paid up a relative 15–30% [C071], read in the A/B test by 31 August 2027.
**Costs and revenue.** About 1.5 squad-quarters, $150k–$220k [C051] (onboarding + trial-length logic + messaging); no price change, no risk to existing customers [C063].
**Risks.** If the decline is mostly mix [C057], the agency-segment lift will not show in the blended rate.
### Objections
- "A longer trial delays revenue and can lower urgency — only 14% of products run 30-day trials and 62% run 14 days [C006]; the industry default is short."
- "You are building on hypothesis C070 with no internal data yet [C061] — and a 14-day trial existed last year too, so it cannot by itself explain a drop [C038]."
- "Our price against Productive, Bonsai and HoneyBook is unknown [C064]; 'keep pricing' is untested."
- "Positioning on the agency job puts us head-to-head with Bonsai and HoneyBook [C072]."
**What would refute this option.** Gap 2 shows most agency trials already send a real invoice within 14 days but still don't convert [C070].

## Option C: Reverse trial with a limited free tier
**Essence.** Every signup gets full features for 14 days, then falls back to a free tier [C020] (for example, up to 3 clients, no retainers, no team seats). Agencies upgrade when they need retainers or a second user; freelancers stay free.
**For whom / which job.** Both segments: freelancers get a free invoice tool [C056]; agencies get time to reach their billing moment [C027].
**What would have to be true.** The free tier is useful enough to retain non-converters but limited enough that agencies outgrow it [C027]; reverse-trial lifts reported elsewhere [C030] [C020] transfer to B2B invoicing.
**Effect.** (forecast) Paid conversion of the trial cohort from -10% to +25% relative, plus a free base that may upgrade later [C035].
**Costs and revenue.** Packaging work, billing changes, support load for free users; risk of downgrades from the cheapest paid plan to free.
**Risks.** Competes on the price axis where free tools are strongest [C021]; cannibalisation of entry-plan revenue.
### Objections
- "Evidence for reverse trials is anecdotal and from collaboration tools, not invoicing [C030]."
- "A free tier attracts even more freelancers and makes the blended conversion metric worse, even if revenue holds."
- "Existing customers on the entry plan will ask why they pay for what is now free [C063]."
**What would refute this option.** A test where paid accounts per signup fall, or the free-to-paid upgrade rate after 90 days is negligible [C035].

## Option D: Card-required (opt-out) trial
**Essence.** Require a card to start the trial; auto-convert at day 14 unless cancelled.
**What would have to be true.** Fewer but more committed trials produce at least as many paid accounts [C026].
**Effect.** (forecast) Trial-to-paid up roughly 3–5x, trial starts down by about two-thirds; paid accounts per visitor from -20% to +20% [C036].
**Costs and revenue.** Small build; potential refund and chargeback costs.
**Risks.** Improves the reported rate without fixing the cause; makes the funnel smaller and less informative.
### Objections
- "This games the metric the committee is watching instead of fixing why agencies don't see value [C026]."
- "Card-gated trials suit products with fast time-to-value; invoicing value appears only at the billing moment [C070]."
**What would refute this option.** A test shows paid accounts per visitor drop or early churn rises.

## Option E: Qualify acquisition (fix the mix)
**Essence.** Cut or re-target channels and keywords that bring freelancers and "free invoice" searchers; add a qualification question at signup (team size, billing model) and route freelancers to a lighter path.
**For whom / which job.** Protects the agency funnel [C062]; does not change the product.
**What would have to be true.** The decline is mainly a shift in signup mix [C057] [C056].
**Effect.** (forecast) Blended trial-to-paid recovers quickly if the cause is mix, with fewer trials; agency conversion does not grow [C040].
**Costs and revenue.** Marketing and analytics time; possible loss of some future agency customers who start as freelancers.
**Risks.** Improves the blended rate without adding paid accounts; leaves the competitive gap [C028] untouched.
### Objections
- "If agency-segment conversion fell too, this treats a symptom."
- "Fewer trials shrink the top of the funnel at a time when Harvest customers are shopping for alternatives [C029]."
**What would refute this option.** Gap 1 shows agency-segment conversion fell as much as the blended rate.

## Option F: Wind down the direction (shut down / hand off)
**Essence.** Stop investing in new-customer acquisition, keep serving existing customers, and negotiate a migration partnership with an accounting suite.
**What would have to be true.** The agency invoicing niche cannot be defended between free tools and suites [C021] [C028].
**Effect.** Frees engineering capacity; forfeits recurring revenue and the window from incumbent price increases [C037].
**Costs and revenue.** Revenue declines with churn; migration and partnership costs.
**Risks.** Exiting while competitors' price changes [C010] [C029] are pushing agencies to look for alternatives.
### Objections
- "We have not shown the product is the problem; exiting on a conversion dip with no internal diagnosis is premature [C061]."
**What would refute this option.** Any of the diagnostics shows a fixable cause (mix or activation).

## Comparison
Scores 1 (weak) to 5 (strong). Weights follow the brief's goal: restore conversion without lowering revenue per account or raising early churn, with one significant change per quarter [C060].

Scores are the team's expert judgement on the evidence above, not a calculation; they show the reasoning, not precision.

| Criterion (from the brief's goal) | Weight and why | A | B | C | D | E | F |
|---|---|---|---|---|---|---|---|
| Paid accounts per visitor (the real goal, not the rate) | 30% — the committee's outcome | 1 | 3 | 3 | 2 | 2 | 1 [C060] |
| Revenue per new account | 20% — brief constraint | 3 | 4 | 2 | 3 | 3 | 1 [C060] |
| Strength of evidence behind the option | 20% — decision in a month | 2 | 2 | 2 | 3 | 2 | 2 [C060] |
| Delivery within one quarter of capacity | 15% — brief constraint [C060] | 5 | 3 | 2 | 5 | 5 | 3 |
| Risk to existing customers | 15% — no breaking changes [C063] | 5 | 5 | 2 | 4 | 5 | 2 |
| **Weighted score** | | 2.8 | 3.3 | 2.3 | 3.1 | 3.1 | 1.6 |

## Red-team objections that changed the options
- B (strongest objection): a 14-day trial existed last year too, so it cannot alone explain a drop [C038]. B is now framed as fixing a friction that became decisive because the alternatives changed; the diagnostic gate must show what changed year on year before build money is committed.
- B: "trial until first client payment" depended on clients' net-30 terms; replaced with "extend to 30 days once the first real invoice is sent". [C071]
- B: our price against specialists is unknown [C064]; a price check against Productive, Bonsai and HoneyBook is added to the diagnostic gate.
- B's evidence score lowered from 3 to 2; scores are labelled as judgement, not calculation.
- B: with a 30-day limit we cannot promise that the agency sees its client pay: net-30 clients pay after the trial ends. The promise is now "send your first real invoice, with reminders set, before you decide" (revision of 31 December).
- New Option E (fix acquisition) added — it was a fallback, though mix [C057] is an equal candidate cause. Option F is the exit.
- Billing-layer positioning (sync into Xero/QuickBooks rather than compete) folded into B's messaging.
- B: added a diagnostic gate — the first two weeks run gaps 1–3 before build starts; if gap 1 shows the decline is mainly mix, the budget moves to acquisition qualification and B shrinks to messaging only.
- C: reframed from "fix the decline" to "follow-up test" — it optimises a different metric (free base) and has the weakest evidence [C030].
- D: kept as a testable alternative but marked as metric-gaming risk; the success metric for every option is paid accounts per visitor, not trial-to-paid rate [C026].
- A: base forecast made explicit (drift down) instead of "no change" [C033].

## Recommendation
Option B, with a two-week diagnostic gate that also decides between B and E, because it targets a leading candidate cause (agencies not reaching their billing moment [C070]) and the strongest positioning gap [C028], without touching prices for existing customers [C063], while incumbents' price increases [C022] make our price easier to defend. Option C is the follow-up test for the freelancer segment.

The recommendation changes if: gap 1 shows agency-segment conversion held steady and the decline is mostly mix → Option E plus B's messaging only; gap 2 shows agencies already send real invoices inside the trial [C070] → test Option C or D instead; gap 3 shows we are not e-invoicing compliant → compliance becomes the first build item in EU markets.


---

## Product strategy: Trial-to-paid decline in invoicing SaaS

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


---

## Communication strategy: Trial-to-paid decline in invoicing SaaS

> Aligned with 04_product_strategy.md: same segment (small creative agencies), same job (turn retainers, milestones and hours into paid invoices), same north-star (paid agency accounts per 1,000 trial starts). Every promise below rests on a product feature from the strategy.

## Audience and situation
- Who: the founder, managing director or operations lead of a creative studio of about 2–25 people [C062]; they bill retainers and milestones and usually keep an accounting suite for the books [C055].
- When: at a switching moment — a price increase from their current tool (FreshBooks, QuickBooks, Harvest) [C010] [C011] [C029], a month-end of chasing late payments, or an e-invoicing deadline in Belgium or Germany [C017] [C018].
- Where: search for "alternatives to" their current tool, agency communities, their accountant, and the suite marketplace.

## Barrier of understanding or choice
- Main barrier — confusion about category and value: "invoicing is free, why pay?" [C021]. Our current generic message puts us next to free tools instead of next to the agency job [C028].
- Secondary barrier — risk and habit: switching billing mid-retainer feels risky, and the value appears only at the billing moment, often after a 14-day trial ends [C070] [C006].
- Explicitly not the main barrier — price versus paid incumbents, who have become more expensive [C022]; price against specialists is still being checked [C064].

## Key message
- One sentence: **"Send every retainer and milestone invoice on time, with reminders handled, without leaving your accounting software."** (used externally only once Initiatives 2–3 ship; until then the test message is "Built for how agencies bill")
- Supporting points:
  1. Built for how agencies bill: retainers, milestones and team hours become the right invoice automatically [C055].
  2. Works with your books: syncs to the accounting suite you already use [C028].
  3. Ready for e-invoicing where the law requires it (shown only in markets where gap 3 confirms compliance) [C059].
- Alternative wordings to test: "The billing layer for creative agencies"; "Close the month, send the invoices — built for agencies, not shops".

## Proof
| Point | Evidence (feature, data, demonstration) | [C###] |
|---|---|---|
| Built for agency billing | Guided first retainer/milestone invoice in onboarding (Initiative 2); demo with a real retainer | [C055] |
| Works with your books | Accounting-suite sync shown on the first screen (Initiative 2) | [C028] |
| Try it on a real billing cycle | Trial extends to 30 days after the first real invoice (Initiative 3) | [C071] |
| E-invoicing ready | Only after the compliance audit in the diagnostic gate confirms it | [C059] |
| A sensible alternative when incumbents raise prices | Public price changes of FreshBooks and QuickBooks (Harvest's change is from a competitor source and is not used in external copy) | [C010] [C011] |

## Role of channels
| Channel | Job along the journey (learn/understand/try/stay) | Format | Metric |
|---|---|---|---|
| Search: "alternatives to Harvest / FreshBooks / Bonsai" pages | Learn — catch agencies at the switching moment | Honest comparison pages | Agency share of trial starts |
| Agency landing page and signup | Understand — category and fit | Job-first page; signup asks billing model and team size | Signup-to-first-invoice rate |
| In-product onboarding and emails | Try — reach the first real invoice and the billing moment | Guided setup; reminder on the client's due date | Trials that sent a real invoice |
| Accountant and suite marketplaces | Learn / stay — endorsement and sync | Listing, partner note | Trials from partner channels |
| Sales/CS for teams of 10 or more | Try — help migrate mid-retainer | 20-minute migration call | Trial-to-paid for assisted trials |
| Paid "free invoice" keywords | Reduce — they bring low-intent signups [C057] | — | Spend cut; freelancer share falls |

## Promises backed by the product
| Promise | What backs it in the product | Overselling risk |
|---|---|---|
| "Retainers and milestones become the right invoice" | Retainer/milestone invoice setup in onboarding (Initiative 2, roadmap — promise only after it ships) [C055] | Medium — complex retainers (overage, roll-over) may need manual steps; show a real example, avoid "fully automatic" |
| "Without leaving your accounting software" | Accounting-suite sync (Initiative 2, roadmap — promise only after it ships) [C028] | Medium — list the supported suites explicitly; do not promise suites we do not sync with |
| "Try it on a real billing cycle" | Trial extension to 30 days after the first real invoice (Initiative 3, roadmap — promise only after it ships) [C071] | Low — the condition must be stated on the pricing page |
| "E-invoicing ready" | Only if the compliance audit confirms Peppol/EN 16931 support [C059] | High — remove the promise in any market where the audit fails |
| "Reminders handled" | Automatic reminders tied to the client's due date (Initiative 3, roadmap — promise only after it ships) [C070] | Medium — we cannot guarantee clients pay; say "reminders go out on their own", not "guaranteed payment"; with net-30 terms the payment arrives after the trial ends |


---

## Validation plan: Trial-to-paid decline in invoicing SaaS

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


---

## Quality review: Trial-to-paid decline in invoicing SaaS

## Auto-check (pfs check)
```
Quality check: 98/100 | errors 0, warnings 1
✔ No errors: 02_situation.md, 03_options.md, 04_product_strategy.md, 05_comms_strategy.md, 06_validation_plan.md
⚠ C008/S002: numbers in the source title (6) do not match the claim numbers (2, 8, 20, 23, 25); the number is confirmed by the text of sources/S002.md — possibly different metrics
```

## Revision of 31 December 2026
What was wrong in the version of 7 December and what changed:
- The success date did not fit the test. A conversion read needs about five months of enrolment, so a result "by 1 July" was not possible. Now: test from 1 March, conversion read on 31 August, all new trials by the end of 2027. Gate 2 moved from 7 March to 15 April, after the first six-week read.
- The 30-day trial promised that the agency would see its client pay. With net-30 terms that happens after the trial ends. The promise is now a first real invoice sent, with reminders set.
- Table 3 had revenue without costs. With costs in, most of the range does not pay back by the end of 2029. The build is split: a small first slice, then the rest only after the April read.
- Market size was empty. The US count from the Census Bureau is added (48,125 firms), and it shows that the illustrative 600 agency trials a month is a high number for this niche. The gate checks it first.
- The variable cost threshold was wrong: LTV/CAC stays at 3 or above up to a 32.5% share, not 15.63%.
- Nine assumptions and hypotheses had no stated origin. Each now says where it came from. "Four things changed" listed three. A duplicated footnote is removed.
- Decision D002 replaces D001.

What this revision did not do: no internal data was added, no interviews were held, no team has confirmed the estimates. The rubric table below is the scoring of 7 December and was not repeated by an independent auditor.

## Rubric scoring of 7 December (evidence-auditor, knowledge/rubrics/strategy_quality.md)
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
| C053 | Cash payback about 23–43 months after launch | Computed from C047, C050, C065, C051 | Calculation (illustrative baseline) | Yes — recomputed |
| C066 | 48,125 US firms with fewer than 25 employees | Same | Census file: 32053 + 552 and 15431 + 89 (S017) | Yes |

## Fixed after the review of 7 December
- Registry: dollar amounts lost in C041–C044 restored as C047, C050, C051, C053; C034 superseded by C048 (new trial design); C015 superseded by C049 (mis-attributed price removed); C054 added (QuickBooks annual increases).
- Economics restated on gross margin with cash payback in months; Option B cost raised to about 1.5 squad-quarters to include sync and retainer features; delivery score of B lowered.
- "Most likely cause" reworded to "leading candidate"; dataset description corrected; UK e-invoicing gap added.
- Comms: grade-D Harvest claim removed from external proof; unbuilt features marked as roadmap.
- Validation: 95% CI aligned with alpha 0.05; the detectable effect (about a 30% lift) and the fallback when the base case reads inconclusive stated; the leading-metric threshold labelled as a judgement.
- Hidden no-tag markers removed; numbers tagged or left visible as warnings.


---

## Trial-to-paid decline in invoicing SaaS: 6 Pager — Gate 1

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


---

# Appendix A. Claims registry

| ID | Type | Claim | Sources / grounds | Grade | Status |
|---|---|---|---|---|---|
| C001 | assumption | The product committee will choose one primary direction for the next 1–2 quarters; engineering capacity allows one significant change per quarter. | — | medium | superseded → C060 |
| C002 | assumption | Internal product analytics (trial signups by channel, activation events, cohort conversion) exists in-house but was not shared for this work; internal metrics are treated as gaps. | — | medium | superseded → C061 |
| C003 | assumption | Target customers are small creative agencies of roughly 2–25 people selling project- and retainer-based work, plus a long tail of freelancers who also sign up for trials. | — | medium | superseded → C062 |
| C004 | assumption | Changes must not break pricing for existing paying customers (grandfathering is required for any price increase). | — | medium | superseded → C063 |
| C005 | fact | Across First Page Sage's SaaS client dataset, organic opt-in (no card) free trials convert to paid at 18.2% while opt-out (card-required) trials convert at 48.8%; but visitor-to-trial for opt-out is only 2.5% vs 8.5% for opt-in. | S001 | C | active |
| C006 | fact | ChartMogul's conversion report: the most common trial length is 14 days (62% of products), followed by 7 and 30 days (14% each). | S003 | B | active |
| C007 | fact | ChartMogul: free trials that require a credit card see about 30% free-to-paid conversion — more than 5x trials that don't; only 20% of free-trial products require a card. | S003 | B | active |
| C008 | fact | Median free-trial conversion across B2B products is about 8%, and the distribution is bimodal: 20% of products convert below 2.5% and 23% convert above 25%. | S002 | C | active |
| C009 | fact | Benchmarks for good free-to-paid conversion: free-trial products 8–12% good and 15–25% great; self-serve freemium 3–5% good and 6–8% great. | S015 | B | active |
| C010 | fact | FreshBooks raised list prices from March 5, 2026: Lite $23/month, Plus $43/month, Premium $70/month (USD). | S004 | A | active |
| C011 | fact | QuickBooks Online pricing ranges from $38 to $340 per month (NerdWallet, 2026). | S008 | C | active |
| C012 | fact | Zoho Invoice offers a free plan allowing up to 1,000 invoices per year, with billable expenses and time tracking. | S006 | C | active |
| C013 | fact | Square offers free invoicing with unlimited contracts, invoices and estimates, recurring invoices and automated payment reminders. | S006 | C | active |
| C014 | fact | After Bending Spoons acquired Harvest in 2025, Harvest moved from flat per-seat pricing to seat fees plus usage charges; a competitor reports some renewals 8 to 16 times higher. | S012 | D | superseded → C029 |
| C015 | fact | Agency-focused tools position invoicing around the agency's billing job — turning hours, a retainer or a signed proposal into a bill (Productive $9/seat, FreshBooks Plus $43, HoneyBook $29, Bonsai Essentials $19). | S011 | C | superseded → C049 |
| C016 | fact | Bonsai offers no ongoing free plan: a 7-day full-access trial, after which a plan and a credit card are required. | S016 | C | active |
| C017 | fact | Belgium has required structured e-invoicing (EN 16931 / Peppol) for domestic B2B transactions since January 1, 2026. | S010 | B | active |
| C018 | fact | Germany: mandatory receiving of e-invoices since January 2025; mandatory sending from January 2027 for businesses above €800k turnover and from January 2028 for all. | S009 | B | active |
| C019 | fact | Elena Verna reports that reverse trials (start on premium trial, fall back to a free tier) increased freemium-to-premium conversion by 10–40% in her experience; no published methodology. | S013 | D | superseded → C030 |
| C020 | fact | Reverse-trial examples in practice include Canva, Asana, Notion, Airtable and Dropbox. | S014 | C | active |
| C021 | inference | Free tools now cover the basic 'send an invoice and get paid' job at zero cost (Zoho Invoice, Square, Wave), so a trial that only demonstrates generic invoicing competes against free and loses the price argument. | ←C012, ←C013 | medium | active |
| C022 | inference | Price is unlikely to be the main cause relative to paid incumbents: FreshBooks, QuickBooks and Harvest all became more expensive in 2025–2026, widening rather than narrowing any price gap for a mid-priced specialist. | ←C010, ←C011, ←C029 | medium | active |
| C023 | hypothesis | Trial-signup mix has shifted toward low-intent signups (solo freelancers and searchers for a free invoice generator) whose conversion is structurally lower than small agencies'. | — | medium | superseded → C057 |
| C024 | hypothesis | A 14-day trial is shorter than a typical agency billing cycle (monthly retainer or milestone invoice), so many agencies never reach the 'client paid an invoice through us' moment before the trial ends. | — | medium | superseded → C058 |
| C025 | hypothesis | In EU markets with B2B e-invoicing mandates (Belgium live, Germany sending from 2027), an invoicing tool without compliant structured e-invoicing (Peppol/EN 16931) is disqualified during the trial. | — | medium | superseded → C059 |
| C026 | inference | Moving from no-card to card-required trial would raise trial-to-paid sharply but cut trial starts by roughly two-thirds; the headline rate is therefore a misleading target and the committee should optimise paid accounts per visitor. | ←C005, ←C007 | medium | active |
| C027 | inference | A reverse trial (full features during trial, then a limited free tier) could lift conversion by keeping non-converting agencies inside the product until their billing moment, but the evidence is anecdotal and mostly from collaboration tools, not B2B invoicing. | ←C030, ←C020, ←C012 | medium | active |
| C028 | inference | Competing specialists sell the agency billing job (hours, retainers, proposal-to-invoice) rather than generic invoicing; a product positioned on generic invoicing sits between free tools and job-specific tools. | ←C072, ←C016, ←C012 | medium | active |
| C029 | assumption | Harvest moved from flat per-seat pricing to seat fees plus usage charges after its 2025 acquisition by Bending Spoons; a competitor's blog reports some renewals 8 to 16 times higher (unverified, competitor source). | S012 | D | active |
| C030 | assumption | Reverse trials raise freemium-to-premium conversion by 10–40% (practitioner anecdote by Elena Verna, no published methodology). | S013 | D | active |
| C031 | hypothesis | Primary job of a small creative agency (2–25 people): turn retainers, project milestones and tracked hours into correct client invoices and get paid on time without chasing — billing is monthly or milestone-based, not per sale. | — | medium | superseded → C055 |
| C032 | hypothesis | Secondary segment: solo freelancers who mainly need a free invoice template; they rarely need team, retainer or approval features and are the most price-sensitive trial users. | — | medium | superseded → C056 |
| C033 | forecast | If nothing changes, trial-to-paid keeps drifting down over the next two quarters as free tools and agency specialists keep absorbing the generic-invoicing middle, and German e-invoicing (2027) adds a compliance reason to switch away. | ←C021, ←C028, ←C018 | medium | active |
| C034 | forecast | Agency-billing-cycle trial (trial lasts until the first client payment or 30 days, guided first retainer/milestone invoice, agency-job onboarding) raises agency-segment trial-to-paid by a relative 15–30% within two quarters, if gap 2 confirms that most agencies don't reach a paid invoice inside 14 days. | ←C024, ←C031, ←C006 | medium | superseded → C048 |
| C035 | forecast | Reverse trial with a limited free tier changes paid conversion of the trial cohort by roughly -10% to +25% relative in B2B invoicing; it also creates a free base that can upgrade later, but adds support and infrastructure cost. | ←C030, ←C027, ←C021 | medium | active |
| C036 | forecast | Switching to a card-required trial raises trial-to-paid roughly 3–5x but reduces trial starts by about two-thirds, leaving paid accounts per visitor in a range of -20% to +20%. | ←C005, ←C007, ←C026 | medium | active |
| C037 | inference | Winding down or handing customers to an accounting-suite partner returns engineering capacity but forfeits recurring revenue and the window created by incumbent price increases and Harvest's pricing change. | ←C010, ←C011, ←C029 | medium | active |
| C038 | inference | The 14-day trial was likely the same length last year, so trial friction alone cannot explain a year-on-year drop; it can become decisive only because something around it changed — free tools became good enough and specialists sharpened agency positioning — or because the signup mix changed. | ←C021, ←C028, ←C057 | medium | active |
| C039 | assumption | Our own list price versus agency specialists (Productive, Bonsai, HoneyBook) is not known in this work; 'keep pricing' is untested against the specialists we would position against. | — | medium | superseded → C064 |
| C040 | forecast | Qualifying acquisition (cutting or re-targeting channels that bring freelancers and 'free invoice' searchers) restores the blended trial-to-paid rate quickly if the decline is mainly mix, at the cost of fewer trials; it does not grow agency conversion. | ←C057, ←C056 | medium | active |
| C041 | assumption | Illustrative planning baseline until internal data replaces it: 1,000 trial starts per month; 60% agencies converting at 12% and 40% freelancers converting at 2% (blended 8% now vs about 10% a year ago); average revenue per paid account  per month; monthly logo churn 3%. | — | medium | superseded → C047 |
| C042 | forecast | Under the illustrative baseline, a 15–30% relative lift in agency-segment conversion adds about 11–22 paid accounts per 1,000 trials (from 80 to 91–102), i.e. about – of new MRR per monthly trial cohort and blended trial-to-paid of 9.1–10.2%. | ←C047, ←C048 | medium | superseded → C050 |
| C043 | forecast | Under the illustrative baseline (ARPA /month, 3% monthly churn) lifetime revenue per paid account is about ,330, so the extra 11–22 accounts per monthly cohort are worth about k–k of lifetime revenue per cohort, or k–k per year of cohorts. | ←C047, ←C050 | medium | superseded → C052 |
| C044 | assumption | Delivering Option B takes about one quarter of one product squad (onboarding flow, trial-extension logic, messaging), estimated at roughly k–k fully loaded. | — | medium | superseded → C051 |
| C045 | inference | Under the illustrative baseline (about 600 agency trials per month, 12% conversion), a 50/50 A/B test needs about 5,400 agency trials per arm to detect a 15% relative lift and about 1,400 per arm for a 30% lift (alpha 0.05, power 80%), i.e. about 18 vs 5 months; the final conversion read is therefore only feasible for large effects, and a leading activation metric is needed. | ←C047, ←C071 | medium | active |
| C046 | assumption | Example unit-economics inputs to be replaced with internal finance data: variable costs about 20% of revenue (hosting, payment fees, support) and blended CAC about $300 per new paid account. | — | medium | superseded → C065 |
| C047 | assumption | Illustrative planning baseline until internal data replaces it: 1,000 trial starts per month; 60% agencies converting at 12% and 40% freelancers converting at 2% (blended 8% now vs about 10% a year ago); average revenue per paid account $40 per month; monthly logo churn 3%. | — | medium | active |
| C048 | forecast | Agency billing-cycle trial (trial extended from 14 to 30 days once the first real client invoice is sent, guided first retainer/milestone invoice, agency-job onboarding) raises agency-segment trial-to-paid by a relative 15–30% within two quarters, if gap 2 confirms that most agencies do not reach a paid invoice inside 14 days. | ←C058, ←C055 | medium | superseded → C071 |
| C049 | fact | Agency-focused tools position invoicing around the agency billing job — turning hours, a retainer or a signed proposal into a bill (for example FreshBooks Plus at $43/month for retainer shops, HoneyBook Starter at $29/month for proposal-led studios, Bonsai Essentials from $19). | S011 | C | superseded → C072 |
| C050 | forecast | Under the illustrative baseline, a 15–30% relative lift in agency-segment conversion adds about 11–22 paid accounts per 1,000 trials (from 80 to 91–102), i.e. about $440–$880 of new MRR per monthly trial cohort and blended trial-to-paid of 9.1–10.2%. | ←C047, ←C071 | medium | active |
| C051 | assumption | Delivering Option B takes about 1.5 squad-quarters (onboarding flow, trial-extension logic, messaging, plus retainer/milestone invoice templates and accounting-suite sync if not already in the product), estimated at roughly $150k–$220k fully loaded. | — | medium | active |
| C052 | forecast | Under the illustrative baseline (ARPA $40/month, 3% monthly churn, 80% gross margin) lifetime gross profit per paid account is about $1,070, so the extra 11–22 accounts per monthly cohort are worth about $12k–$23k of lifetime gross profit per cohort, or about $140k–$280k per year of cohorts — enough to cover the $150k–$220k cost at the mid and high effect, but not at the low effect with the high cost. | ←C047, ←C050, ←C046, ←C051 | medium | superseded → C053 |
| C053 | forecast | Under the illustrative baseline (ARPA $40/month, 3% monthly churn, 80% gross margin) lifetime gross profit per paid account is about $1,070, so the extra 11–22 accounts per monthly cohort are worth about $12k–$23k of lifetime gross profit per cohort (about $140k–$280k for a year of cohorts). Cumulative cash payback of the $150k–$220k cost takes about 23–43 months (about 27–33 months at the mid effect): Option B is a medium-term investment, not a quick win. | ←C047, ←C050, ←C065, ←C051 | medium | active |
| C054 | fact | QuickBooks Online prices tend to increase once a year, typically in the summer (NerdWallet price history). | S008 | C | active |
| C055 | hypothesis | Primary job of a small creative agency (2–25 people): turn retainers, project milestones and tracked hours into correct client invoices and get paid on time without chasing — billing is monthly or milestone-based, not per sale. | ←C072 | medium | active |
| C056 | hypothesis | Secondary segment: solo freelancers who mainly need a free invoice template; they rarely need team, retainer or approval features and are the most price-sensitive trial users. | ←C012, ←C013 | medium | active |
| C057 | hypothesis | Trial-signup mix has shifted toward low-intent signups (solo freelancers and searchers for a free invoice generator) whose conversion is structurally lower than small agencies'. | ←C021, ←C056 | medium | active |
| C058 | hypothesis | A 14-day trial is shorter than a typical agency billing cycle (monthly retainer or milestone invoice), so many agencies never reach the 'client paid an invoice through us' moment before the trial ends. | ←C006, ←C055 | medium | superseded → C070 |
| C059 | hypothesis | In EU markets with B2B e-invoicing mandates (Belgium live, Germany sending from 2027), an invoicing tool without compliant structured e-invoicing (Peppol/EN 16931) is disqualified during the trial. | ←C017, ←C018 | medium | active |
| C060 | assumption | The product committee will choose one primary direction for the next 1–2 quarters; engineering capacity allows one significant change per quarter. | — | medium | active |
| C061 | assumption | Internal product analytics (trial signups by channel, activation events, cohort conversion) exists in-house but was not shared for this work; internal metrics are treated as gaps. | — | medium | active |
| C062 | assumption | Target customers are small creative agencies of roughly 2–25 people selling project- and retainer-based work, plus a long tail of freelancers who also sign up for trials. | — | medium | active |
| C063 | assumption | Changes must not break pricing for existing paying customers (grandfathering is required for any price increase). | — | medium | active |
| C064 | assumption | Our own list price versus agency specialists (Productive, Bonsai, HoneyBook) is not known in this work; 'keep pricing' is untested against the specialists we would position against. | — | medium | active |
| C065 | assumption | Example unit-economics inputs to be replaced with internal finance data: variable costs about 20% of revenue (hosting, payment fees, support) and blended CAC about $300 per new paid account. | — | medium | active |
| C066 | fact | The United States had 48,125 employer firms with fewer than 25 employees in advertising, PR and related services (NAICS 5418: 32,605) and graphic design (NAICS 54143: 15,520) in 2022 | S017 | A | active |
| C067 | inference | At $40 a month the whole US universe of small agencies is worth at most about $23M a year (48,125 × $480). The illustrative 600 agency trials a month equal 7,200 a year, or 15% of all such US firms, so the baseline is plausible only if we sell in several countries; the real trial volume must be checked first | ←C066, ←C047 | medium | active |
| C068 | assumption | Planning shares for the US market model: 40% of small agencies use or would consider a separate invoicing tool, and 5% of them are reachable within three years, about 960 accounts or $0.46M a year | ←C066, ←C067 | medium | active |
| C069 | forecast | With the trial redesign open to everyone from September 2027 and a 15-30% relative lift, extra revenue on the illustrative baseline is about $4k-$8k in 2027, $47k-$93k in 2028 and $85k-$171k in 2029, or $136k-$272k in total; the $150k-$220k build pays back 23-43 months after launch | ←C047, ←C050, ←C051, ←C053 | medium | active |
| C070 | hypothesis | A 14-day trial is shorter than a typical agency billing cycle (a monthly retainer or a milestone), so many agencies reach the end of the trial before they have sent a first real client invoice. | ←C006, ←C055 | medium | active |
| C071 | forecast | Agency billing-cycle trial (extended from 14 to 30 days once the first real client invoice is sent, guided first retainer or milestone invoice, agency onboarding) raises agency-segment trial-to-paid by a relative 15–30%, if gap 2 confirms that most agencies do not send a first real invoice inside 14 days. | ←C070, ←C055 | medium | active |
| C072 | fact | Agency-focused tools position invoicing around the agency billing job — turning hours, a retainer or a signed proposal into a bill (for example FreshBooks Plus at $43/month for retainer shops, HoneyBook Starter at $29/month for proposal-led studios, Bonsai Essentials from $19). | S011 | C | active |

# Appendix B. Sources

| ID | Title | Link / file | Origin | Retrieved |
|---|---|---|---|---|
| S001 | SaaS Free Trial Conversion Rate Benchmarks – First Page Sage | https://firstpagesage.com/seo-blog/saas-free-trial-conversion-rate-benchmarks/ | public | 2026-12-07 |
| S002 | SaaS Conversion Rate Benchmarks 2026: Free Trial + 6 Fixes | https://userpilot.com/blog/free-trial-conversion-rate/ | public | 2026-12-07 |
| S003 | The SaaS Conversion Report: A new look at free-to-paid conversion / ChartMogul | https://chartmogul.com/reports/saas-conversion-report/ | public | 2026-12-07 |
| S004 | Price Change 2026 - FreshBooks | https://www.freshbooks.com/faq-price-change | public | 2026-12-07 |
| S005 | https://support.freshbooks.com/hc/en-us/articles/360006873232-What-is-the-pricing | https://support.freshbooks.com/hc/en-us/articles/360006873232-What-is-the-pricing | public | 2026-12-31 |
| S006 | Best Free Invoicing Software for Small Businesses - NerdWallet | https://www.nerdwallet.com/business/software/best/free-invoice-software | public | 2026-12-07 |
| S007 | Pricing Plans / Xero USXero homepageIncludedIncludedIncludedIncludedIncludedIncludedIncludedIncludedIncludedIncludedIncludedIncludedIncludedIncludedIncludedIncludedIncludedIncludedIncludedIncludedIncl | https://www.xero.com/us/pricing-plans/update/ | public | 2026-12-07 |
| S008 | QuickBooks Pricing 2026: How Much Does QuickBooks Cost? - NerdWallet | https://www.nerdwallet.com/business/software/learn/quickbooks-alternatives-signs | public | 2026-12-07 |
| S009 | E-Invoicing in Europe 2026: Complete roadmap of mandates and deadlines | https://www.fiskaly.com/blog/e-invoicing-mandates-in-europe-2026 | public | 2026-12-07 |
| S010 | Belgium B2B E-Invoicing Mandate: What Changes from January 2026 | https://www.fiskaly.com/blog/belgium-b2b-e-invoicing-mandate-2026-peppol | public | 2026-12-07 |
| S011 | Best Invoicing Software for Agencies (2026) / Toolradar | https://toolradar.com/guides/best-invoicing-software-for-agencies | public | 2026-12-07 |
| S012 | Harvest Price Increase 2026 - What Changed + What to Do? | https://productive.io/blog/harvest-price-increase/ | public | 2026-12-07 |
| S013 | Starting Users with Premium Trials can Boost Conversion | https://cxl.com/blog/reverse-trial-strategy | public | 2026-12-07 |
| S014 | Reverse Trials: Examples - by Elena Verna | https://www.elenaverna.com/p/reverse-trials-examples | public | 2026-12-07 |
| S015 | What is good free-to-paid conversion | https://www.lennysnewsletter.com/p/what-is-a-good-free-to-paid-conversion | public | 2026-12-07 |
| S016 | Bonsai Pricing: Basic, Essentials, Premium and Elite | https://www.lilachbullock.com/bonsai-pricing/ | public | 2026-12-07 |
| S017 | 2022 SUSB Annual Datasets by Establishment Industry (Statistics of U.S. Businesses), U.S. Census Bureau | https://www.census.gov/data/datasets/2022/econ/susb/2022-susb.html | public | 2026-12-31 |

# Appendix C. Decisions and commitments

| ID | Decision | Owner | Grounds | Metrics | Review | Status |
|---|---|---|---|---|---|---|
| D001 | Trial-to-paid recovery: agency billing-cycle trial behind a diagnostic gate: Fund Option B: agency onboarding, 30-day extension after the first real invoice, agency-job positioning; a 2-week diagnostic gate first decides B vs E (acquisition qualification) and whether e-invoicing compliance goes first. Prices for existing customers unchanged. | CPO | C024, C028, C021, C022, C048, C050, C053, C045 | Paid agency accounts per 1,000 trial starts: 80 → 91-102 by 2027-07-01 | 2027-07-01; Gate shows agency-segment conversion held steady (mix) -> switch to Option E; any counter-metric past its stop threshold; e-invoicing audit fails in EU markets | superseded |
| D002 | Trial-to-paid recovery: diagnostic gate first, then the agency trial in two steps: Run the two-week diagnostic gate (18-29 January 2027), then fund Option B in two steps. Step one: guided first invoice and a 30-day extension after a real invoice, A/B test from 1 March. Step two: suite sync, templates and the full build, only after the 12 April read. The gate also decides B vs E (acquisition qualification) and whether e-invoicing compliance goes first. Prices for existing customers unchanged. | CPO | C070, C028, C021, C022, C071, C050, C053, C045, C066, C067, C069 | Paid agency accounts per 1,000 trial starts: 80 → 91-102 by 2027-12-31 | 2027-04-15; Agency-segment conversion held steady (mix) -> Option E; fewer than 300 agency trials a month; any counter-metric past its stop threshold; e-invoicing audit fails in EU markets | proposed |

# Appendix D. Transparency

```
Total: actual $6.43 (~611 ₽) | API-price equivalent $6.43 (~611 ₽) | sessions 1 | tokens 13 439 948 | session time 0 min | human time 0 min
By models:
  claude-opus-5-5          $6.18 | tokens 12 858 322 (input 205 · output 109 576 · cache 12 448 434/300 107)
  claude-sonnet-5-5        $0.22 | tokens 237 518 (input 11 · output 6 045 · cache 181 357/50 105)
  claude-haiku-5-5         $0.02 | tokens 344 108 (input 14 · output 28 589 · cache 250 424/65 081)
By steps:
  intake       tokens 1 477 785 · equivalent $0.72
  sources      tokens 300 879 · equivalent $0.13
  research     tokens 534 277 · equivalent $0.24
  situation    tokens 753 654 · equivalent $0.59
  choice       tokens 654 269 · equivalent $0.35
  strategy     tokens 828 344 · equivalent $0.31
  validation   tokens 4 093 162 · equivalent $1.37
  review       tokens 524 495 · equivalent $0.15
  decision     tokens 4 273 083 · equivalent $2.56
Retries: 119 messages · 13 385 180 tokens · equivalent $6.41
Quality check: 98/100 | errors 0, warnings 1
✔ No errors: 02_situation.md, 03_options.md, 04_product_strategy.md, 05_comms_strategy.md, 06_validation_plan.md
⚠ C008/S002: numbers in the source title (6) do not match the claim numbers (2, 8, 20, 23, 25); the number is confirmed by the text of sources/S002.md — possibly different metrics
```

# Appendix E. Excel workbooks

| File | Sheets | What to edit |
|---|---|---|
| cohort_retention.xlsx | Input · Cohorts · Retention metrics | cohort sizes, retention curve |
| growth_model.xlsx | Input · 12-month model | MAU, growth, conversion, AOV, take rate |
| market_sizing.xlsx | Input · Funnel · PESTEL | PAM, funnel shares, environment factors |
| unit_economics.xlsx | Input · Unit economics · LTV CAC sensitivity | ARPU, variable costs, CAC, churn |
