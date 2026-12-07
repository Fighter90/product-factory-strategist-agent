# Home Workout Subscription Retention: 6 Pager — Gate 1

> Full version with the evidence — REPORT.md. Footnotes [^N] point to the reference list.

| Field | Value |
|---|---|
| Project | Home workout subscription retention |
| Frontman (PM) | Product lead |
| Gate and review date | Gate 1, 2026-12-07 |
| Product development life time (from kickoff to current gate) | 0 days |
| Review result | pending |
| Date | 2026-12-07 |

## Executive Summary

This document reports the results of discovery into the drop in subscription renewals after the first month. It asks the review to approve a staged strategy and the success criteria for moving to Gate 2. The key finding is uncomfortable: we have not established why renewals fell over the past six months. Persistent market factors do not explain it; something must have changed [^1][^2][^3][^4]. We do not yet have internal cohort data (assumption: the exports have not been shared). The candidate causes, in the order we will test them, are a shift in the mix of new subscribers [^5][^6], payment failures [^7], and weaker activation in the first weeks [^1][^4][^8].

We propose two steps. Now: diagnose on internal data, tune payment recovery within app store limits, run a cancellation survey with interviews, and show a "what you have done so far" summary before each charge (option B). At the January 2027 committee: launch the "First 6 Weeks" program (option C) if the diagnosis confirms that activation has dropped [^1][^2][^3][^4]. If the drop sits only in new acquisition channels, we change acquisition instead (option E) [^5][^6]; if price turns out to be the main cause, we move the first charge to match the time it takes to form a habit (option D) [^1][^3][^4][^6]. The economics are indicative. Assuming RUB 699 per month and 10,000 new subscribers per month, one quarter of a product team (about RUB 7.2m) pays back in revenue if renewal rises by about 3 percentage points (pp) [^1][^2][^4][^8][^9].

Table 1 — Readiness traffic light (computed from the registry and checks)

| Area | Who confirms | Status | Basis |
|---|---|---|---|
| Evidence base | evidence-auditor, pfs check | green | quality score 78/100, errors 0; review lock: yes |
| Calculations and financial model | data analyst (calc) | amber | calcs.json: yes; Excel workbooks: 2; contains EXAMPLE values |
| Red team objections | red-team subagent | green | objections recorded in the options analysis |
| Data gaps | product lead | amber | open gaps: 5 (closed by the validation plan) |
| Decision and commitments | decision owner | green | accepted by the decision owner |

## Press Release

**"First 6 Weeks": the home workout app now guides beginners to a habit, not just to their first charge**

*New subscribers get a six-week program with a schedule, reminders and a progress summary before renewal; the subscription price stays the same. Launch: Q3 2027 (forecast; only if the diagnosis confirms that activation has dropped).*

People subscribe to work out regularly at home and see progress, not to get access to a video library [^2][^9][^10]. But the first charge arrives on day 30, while a habit takes longer to form: 66 days on average [^3], and for new gym-goers at least 4 workouts a week over 6 weeks [^4]. Across the market, monthly subscriptions lose 39–58% of subscribers at the first renewal [^1], and the top cancellation reason in a Google Play survey is not using the app, at 37% [^2]. Users pay for something they have not had time to use, and the company loses revenue.

From day one the app asks for a goal and a convenient time, then builds a schedule: 4 short workouts a week (the threshold for home workouts is still to be tested) [^4]. Reminders arrive at the time the user chose. After a missed day the app offers a short comeback workout instead of "resetting the streak": a single missed day barely affects habit formation [^3]. Three to five days before the charge, the user gets a "what you have done so far" summary [^8]. Cancelling still takes one step: we do not hide the button. If a payment fails, the subscription does not lapse silently: a grace period starts and an in-app message explains what happened [^7].

"We were asking for payment before people had a chance to feel the results. Now the first six weeks are a program, not a catalog," said the product lead.

"I used to open the app, scroll through videos and close it. Now I know what I'm doing on Thursday evening, and I can see how many workouts I've already done," said a user (hypothesis; interviews have not been conducted yet).

## FAQ 1: What customer problem are you going to address? What’s the problem scale? What is your product idea?

**Context and first focus.** The problem affects every new subscriber: the renewal decision comes before the habit has formed [^1][^3][^4]. We assume churn is not uniform [^1][^3][^4][^5]. Our first focus is beginners driven by a burst of motivation and people returning to exercise; regular home exercisers come second. Segment sizes are unknown: the split is a hypothesis, and we have no internal data [^1][^3][^4][^5].

**Problem scale.** Market benchmarks: a monthly subscription loses 39–58% of subscribers at the first renewal [^1]; almost 30% of annual subscriptions are cancelled within the first month [^6]. Cancellation reasons in the Google Play survey: not using the app, 37%; price, 35% [^2]. In the 2026 report price moved to first place, with non-use at 26–40% depending on category [^9]. Stated reasons are unreliable, though: in a SaaS study the reason customers gave matched the real one in only 27.4% of cases [^9].

**Involuntary churn and our own baseline.** Part of churn is involuntary: on Google Play, 32.3% of cancellations come from payment failures [^7], roughly twice the App Store share [^7]. Our own scale is a gap: renewal trends by cohort, channel and platform have not been exported. The addressable flow in our calculations is an assumption: 10,000 new paying subscribers a month and 50% renewal after the first month (near the middle of the market range).

**Expected effect in one line:** each +1 pp of renewal after the first month adds about RUB 2.4m of revenue over the lifetime of two quarters of subscribers (indicative); the target is at least +3 pp, the program's break-even point [^1][^2][^4][^8][^9].

Table 2 — Target segments and value proposition

| Segment | Needs | Value proposition |
|---|---|---|
| Beginners driven by a burst of motivation (joined after a "decision moment" such as New Year or a holiday) — first priority [^1][^3][^4][^5] | A clear plan for the coming weeks; not quitting after a week; feeling results before the charge [^1][^3][^4] | A six-week program with a schedule and reminders; a progress summary before renewal [^8] |
| Returners (used to exercise, fell out of the routine) — first priority [^1][^3][^4][^5] | Getting back to a routine without a gym; seeing progress; not starting over after a missed day | Gentle comeback after missed days and visible progress — what free videos do not offer [^10] |
| Regular exercisers (already work out at home) — second priority [^1][^3][^4][^5] | Variety and progressive load; not getting bored | A program with progressive load; they compare us with paid alternatives on content [^2] |

**Product vision.** In three years, someone who starts working out at home trains regularly after 6 weeks and renews because they see results, not because they forgot to cancel [^4]. Today we, like free apps and YouTube, offer what is essentially an open catalog [^10]. Our bet on the difference: the program length matches the time it takes to form a habit [^4], the value summary appears before the charge [^8], and after a missed day the app brings people back instead of penalising them [^3]. This is a hypothesis: everyone has onboarding (the user's first experience) and reminders, and only an A/B test (comparing two variants on random groups) will confirm the difference [^1][^2][^4][^8][^9].

## FAQ 2: How does this product idea benefit the company? How does it align with the company’s strategic moves? Why now is the right time to do this?

**Benefit to the company.** We recover revenue without touching the price. Options B and C do not change the subscription price, so revenue per paying user stays intact. This rests on the assumption that the price has not changed materially over the past six months; we will verify it against the change log. Health and fitness converts users to paying subscribers well [^6], so we rejected a move to a free, ad-supported model: it would wipe out subscription revenue and run into strong free alternatives [^2][^10]. The data package does not describe how this ties into corporate strategy. That is a gap, and we ask the committee to confirm that retention is a priority.

**Why now.** The January wave of "New Year" subscribers is the most motivated and the most fragile: chargebacks rise in the category, and some users quit after a week [^11]. If the audience-mix hypothesis is right and we change nothing, the January 2027 cohort will cause a further renewal dip in February (a forecast built on a hypothesis) [^1][^5][^6][^11]. Diagnosis on internal data takes 1–3 days per gap and lets us choose an option before the committee [^7][^12]. Payment recovery works fast: 90% of recovered payments come within the first 10 days after a failed charge [^12]. The program cannot be ready by January, so for now we do what is cheap and reversible.

**Cannibalisation and net uplift.** Program C does not change the price and does not take revenue from other sources. The alternatives do: option D cuts first-payment revenue per user by 15–35% if longer plans are discounted [^1][^3][^4][^6][^13]; option E reduces the number of new subscribers by 10–30% [^1][^3][^4][^5][^6]. In payments, only effects beyond the store's standard retry logic count as uplift, because the store runs those retries itself. The developer controls the grace period, account hold (a period when access is suspended while payment is retried) and the messaging [^7]. Web billing benchmarks (payments on a website: recovery from 53% to 71% [^12]) do not transfer to app store subscriptions [^7][^12]. We measure the program's uplift only through an A/B test against a control group [^1][^2][^4][^8][^9].

Table 3 — Three-year impact forecast (excluding VAT, not a budget)

| Metrics | 2027 | 2028 | 2029 | Total |
|---|---|---|---|---|
| Output: revenue uplift, RUB m | indicative 2.4–7.2 (over the lifetime of two quarters of subscribers, at +1 to +3 pp renewal) [^1][^2][^4][^8][^9] | estimate by Gate 2 | not estimated: depends on the 2027 A/B results and Gate 2 | estimate by Gate 2 |
| Input: new paying subscribers per month | 10,000 (assumption) | estimate by Gate 2 | not estimated: depends on the 2027 A/B results and Gate 2 | — |
| Input: renewal after the first month, % | 50 (assumed baseline) → target +3 pp [^1][^2][^4][^8][^9] | estimate by Gate 2 | not estimated: depends on the 2027 A/B results and Gate 2 | — |
| Input: monthly churn after the second month, % | 15 (assumption) | estimate by Gate 2 | not estimated: depends on the 2027 A/B results and Gate 2 | — |
| Input: net revenue per subscriber per month, RUB | 594 (RUB 699 minus a 15% store fee, assumption) | estimate by Gate 2 | not estimated: depends on the 2027 A/B results and Gate 2 | — |

We have deliberately not estimated 2028–2029: the renewal baseline, CAC (customer acquisition cost) and audience size will only be known after the diagnosis. Sensitivity: at 10% monthly churn instead of 15%, each percentage point of renewal is worth 1.5 times more.

**Costs.** Discovery and quick wins (Q1 2027): about 3 person-months — an analyst (cohorts and A/B), a developer (store settings, payment message) and a researcher (survey and interviews). This is an expert estimate of the work plan; the cost in money is a gap. The "First 6 Weeks" program (Q2–Q3 2027): a product team of 6 at RUB 400k per person per month, about RUB 7.2m per quarter, or RUB 7.2–14.4m for one to two quarters. These amounts are indicative, exclude VAT and must be replaced with actuals. Infrastructure costs are not estimated in the data package.

## FAQ 3: Which stakeholders have signed off on your estimates and assumptions? Were there any concerns raised during these meetings? What commitments do you have from teams you need support from?

The series of team meetings (roadshow) has not taken place yet. As of 2026-12-07, no team has signed off on the estimates and assumptions, there are no commitments, and no decision on the discovery results has been recorded. The table shows whom we will meet before the committee, on what topics, and which concerns the analysis already surfaces. All calculations rest on indicative assumptions (price, renewal baseline, churn, team cost), so the first meeting is with finance and analytics.

Table 4 — Stakeholders and commitments

| Stakeholder department | Whom you have spoken to | Concerns, takeaways, agreements |
|---|---|---|
| Other teams | Data analytics and the product team: meeting not held, planned by 2026-12-11 | We need exports of renewal cohorts by month, channel and platform, plus workout events (2–3 days of analyst time) [^7][^12]; the product team reserves 6 people for Q2–Q3, only after the committee decides |
| Back office (Legal, finance) | Legal counsel and finance: meeting not held, planned by 2026-12-18 | Legal: cancellation-retention screens and pause must not become a "dark pattern" (a design that misleads users or makes cancelling harder). Finance: replace the assumed price, fee and team cost with actuals |
| Billing / Pricing | Payment integration owner: meeting not held, planned by 2026-12-11 | Enable the grace period and account hold on Google Play [^7]; confirm the price has not changed in six months; store intro-period offers apply only to option D [^1][^3][^4][^6] |
| Customer Support | Head of support: meeting not held, planned by 2026-12-18 | Export of tickets about cancellation and payment errors; counter-metric: complaints about cancelling |
| Sales | Not applicable: the subscription is sold through app stores (assumption) | — |
| Marketing | Head of marketing: meeting not held, planned by 2026-12-18 | We need channels and campaign dates for the past six months to analyse cohort mix [^5][^6]; if the hypothesis holds, narrower acquisition and an honest promise, with 10–30% fewer new subscribers [^1][^3][^4][^5][^6] |

## FAQ 4: What are the risks (CX, T&S, etc.) for the customers and the company?

**For customers (customer experience, CX; trust and safety, T&S).** Persistent reminders and retention screens at cancellation can feel like pressure. We set the constraint up front: cancelling is never hidden or made harder. The second customer risk is a subscription that lapses silently after a payment error, so the user loses access without knowing why [^7]. **For the company**, the main risk is launching a program that fixes the wrong thing: persistent factors do not explain why the drop happened in the past six months [^1][^2][^3][^4]. The second risk is self-selection: motivated users already work out and renew, and nudging the rest to be active may not produce renewals [^1][^4][^8]. The sequence of work closes the blocking risks: the product bet comes only after the diagnosis, and the effect counts only if an A/B test shows it.

Table 5 — Risks and mitigation

| Risks | Blocking/Non blocking* | Mitigation Plan |
|---|---|---|
| No access to internal data: cohorts, payment statuses, workout events | Blocking | Request access to billing and analytics exports in week one; analyst, 1 person-month [^7][^12] |
| Activation is stable across cohorts, so "First 6 Weeks" fixes the wrong thing [^1][^2][^3][^4] | Blocking | Launch the program only if a drop in activation is confirmed; otherwise prioritise acquisition (E) or the first period (D) [^5][^6] [^1][^3][^4][^6] |
| Self-selection: early activity does not lead to renewal [^1][^4][^8] | Blocking for scale-up | An A/B test on new cohorts instead of correlation; roll out only if renewals grow, not activity alone |
| Price, not non-use, is the main cause [^9] | Non blocking | Cross-check the cancellation survey against pre-cancellation behaviour and interviews, since stated reasons cannot be trusted [^9]; if confirmed, option D |
| Intrusive reminders and "dark patterns" at cancellation (CX, trust) | Non blocking | The user picks the time, frequency is capped; one-step cancellation; pause screens only after legal review; signal: more notification opt-outs and cancellation complaints |
| The 6-week finding from gym-goers may not transfer to home workouts [^4] | Non blocking | Treat workouts per week as a parameter tested in the A/B test, not a constant; a habit takes 66 days on average [^3], so 6 weeks will not be enough for everyone |
| An underpowered A/B test (low chance of detecting a real effect) and distortion from the January cohort [^1][^2][^4][^8][^9] [^11] | Non blocking | Power calculation before launch; do not compare the January cohort with spring ones |
| Subscription pause may be unavailable on the App Store (no confirmation in the sources) | Non blocking | Check before designing option D; on iOS, cancellation goes through system settings, so not everyone will see a pause screen |

Note — * Blocking Risk: the risk that blocks passing to the next stage and the product launch in the absence of an agreed mitigation plan with resource allocation (if required).

## FAQ 5: What are the success criteria and estimated date for Gate 2?

**The simplest way to test problem-solution fit** is not to build the program but to break down the data we already have first: renewal cohorts, the share of payment errors, the share of users with 3 or more workouts in the first 7 days by cohort, and the change log for the past six months [^7][^12]. In parallel, we run a one-tap cancellation survey and 10–12 interviews with churned users. The only product test before Gate 2 is the "what you have done so far" summary before the charge, run as an A/B test against a control group [^8]. Success at Gate 2 is not higher renewal. It is a cause of the drop named on data and a chosen bet: C, D or E. Without that, a team quarter (about RUB 7.2m, indicative) is a blind bet.

Table 6 — Hypotheses and success criteria

| Hypothesis | Verification method | Success criteria |
|---|---|---|
| The mix of new subscribers has changed: cold channels (reaching people unfamiliar with the product), promo and January subscriptions [^5][^6] | Renewal cohorts by month, channel and platform | The drop is concentrated in new channels or seasonal cohorts while older ones are stable → prioritise E; an even drop everywhere → hypothesis rejected |
| The share of involuntary cancellations has grown [^7] | Retry and grace-period statuses by month | The share has grown; after setting up the grace period and account hold it falls below baseline [^7][^12]; if it accounts for more than half of losses, expand the payment work and defer the product bet |
| Activation in the first 7 days predicts renewal [^1][^4][^8] | Renewal among users with 3+ workouts in 7 days versus the rest, by cohort | Renewal among activated users is 2+ times higher, and the activated share has fallen over six months → launch program C |
| Non-use weighs at least as much as price among reasons to leave [^2] | Cancellation survey + 10–12 interviews + cross-check with workouts before cancelling [^9] | Non-use ≥ price → C; price is the main reason → D [^1][^3][^4][^6] |
| A value summary before the charge raises renewal [^8] | A/B test against control on new cohorts (excluding January) | Renewal grows with no rise in complaints; detecting a 3 pp effect needs about 4,360 subscribers per group, roughly a month of enrolment plus 30 days to renewal [^1][^2][^4][^8][^9]; first results by Gate 2 |

Table 7 — Timeline to Gate 2

| Period | Key outputs |
|---|---|
| 2026-12-07 — 2026-12-18 | Access to exports; renewal cohorts, payment error share, change log [^7][^12]; grace period and account hold enabled [^7]; stakeholder meetings |
| 2026-12-21 — 2027-01-15 | Cancellation survey live, 10–12 interviews done; A/B test of the pre-charge summary started; the price / non-use / alternative split [^2] |
| January 2027 | Product committee: choose C, D or E based on the diagnosis [^1][^2][^3][^4] |
| February 2027 | January cohort renewal under watch [^11]; summary A/B enrolment; if C is chosen, program design and power calculation [^1][^2][^4][^8][^9] |
| 2027-03-01 — 2027-03-07 | Results: cause named, payment losses compared with baseline, first results of the summary A/B test; plan for the program A/B test in Q2 |

**GATE2 date:** 2027-03-07

## FAQ 6: Do you have any requests between Gate 1 and Gate 2? What are your available resources (team size, etc.)?

**Current resources.** The data package does not state the team size. This is a gap; we will confirm it at the review. Today we have the product lead and discovery working documents based on open sources; we have no internal data.

**Requests until Gate 2** (expert estimate of the work plan, excluding VAT; the cost in money is a gap):
- **Access:** billing and subscription analytics exports, workout events, retry statuses, and the product, price and channel change log for the past six months [^7][^12]. Lack of data access is **the main blocker**: without it we cannot run the diagnosis, and choosing between C, D and E remains a blind bet.
- **Analyst, about 1.5 person-months:** cohorts and the A/B power calculation. If not granted, the product lead does it, 2–3 weeks later and without a platform breakdown.
- **Developer, about 0.5 person-months:** grace period, account hold, the payment problem message and the cancellation survey screen [^7]. If not granted, the payment work slips past January and misses the February renewal of the January cohort [^11].
- **Researcher, about 1 person-month:** survey and 10–12 interviews. If not granted, the product lead runs fewer interviews.
- **After Gate 2, only if C is chosen:** a product team of 6 for Q2–Q3 2027, about RUB 7.2m per quarter (indicative). We do not request this resource before the committee decides.

Expected split of the initiatives' contribution to the overall result (expert estimate, to be refined after the diagnosis):
- 50 % — the "First 6 Weeks" program
- 25 % — payment recovery
- 15 % — summary before renewal
- 10 % — cancellation survey and interviews (choosing the right bet)


## REFERENCES

[^1]: Curse of the first renewal: how to cure churn for each subscription duration | RevenueCat / www.revenuecat.com. — [Online resource]. — URL: https://www.revenuecat.com/blog/growth/first-renewal-churn (accessed 07.12.2026). — **S002**.
[^2]: Churn in subscription apps: top 5 cancelation reasons (and what to do about them) | RevenueCat / www.revenuecat.com. — [Online resource]. — URL: https://www.revenuecat.com/blog/growth/subscription-app-churn-reasons-how-to-fix (accessed 07.12.2026). — **S001**.
[^3]: How to form a habit | BPS, The British Psychological Society / bps.org.uk. — [Online resource]. — URL: https://bps.org.uk/research-digest/how-form-habit (accessed 07.12.2026). — **S008**.
[^4]: How Long Does It Really Take to Form a Habit? | Scientific American / www.scientificamerican.com. — [Online resource]. — URL: https://www.scientificamerican.com/article/how-long-does-it-really-take-to-form-a-habit/ (accessed 07.12.2026). — **S010**.
[^5]: Challenges in Participant Engagement and Retention Using Mobile Health Apps: Literature Review | PMC / pmc.ncbi.nlm.nih.gov. — [Online resource]. — URL: https://pmc.ncbi.nlm.nih.gov/articles/PMC9092233/ (accessed 07.12.2026). — **S009**.
[^6]: State of Subscription Apps 2025 | RevenueCat / www.revenuecat.com. — [Online resource]. — URL: https://www.revenuecat.com/state-of-subscription-apps-2025/ (accessed 07.12.2026). — **S004**.
[^7]: Google Play's billion-dollar billing leak: How to recover the subscribers you're losing to payment failures | RevenueCat / www.revenuecat.com. — [Online resource]. — URL: https://www.revenuecat.com/blog/growth/google-play-billing-error-churn-how-to-fix (accessed 07.12.2026). — **S005**.
[^8]: State of Subscription Apps 2026 | RevenueCat / www.revenuecat.com. — [Online resource]. — URL: https://www.revenuecat.com/state-of-subscription-apps-2026/ (accessed 07.12.2026). — **S013**.
[^9]: 'Not Enough Usage' vs. Price: How to Diagnose Subscription Churn | RevenueCat / www.revenuecat.com. — [Online resource]. — URL: https://www.revenuecat.com/blog/growth/not-enough-usage-churn (accessed 07.12.2026). — **S003**.
[^10]: Three completely free fitness services that are actually worth using | TechRadar / www.techradar.com. — [Online resource]. — URL: https://www.techradar.com/features/3-free-fitness-apps-and-software-actually-worth-your-time (accessed 07.12.2026). — **S012**.
[^11]: How to tackle New Year’s subscription churn | RevenueCat / www.revenuecat.com. — [Online resource]. — URL: https://www.revenuecat.com/blog/growth/how-to-tackle-new-year-subscription-churn (accessed 07.12.2026). — **S007**.
[^12]: Failed Payment Recovery: What the Data Shows / recurly.com. — [Online resource]. — URL: https://recurly.com/blog/failed-payment-recovery-data-based-strategy/ (accessed 07.12.2026). — **S006**.
[^13]: Pause Subscription: A Powerful Retention Tactic / recurly.com. — [Online resource]. — URL: https://recurly.com/blog/why-pausing-a-subscription-can-be-a-powerful-retention-tactic (accessed 07.12.2026). — **S011**.

## APPENDIX A Calculations

All calculations rest on assumptions, since we have no internal data: a price of RUB 699 per month and a 15% store fee, a 50% renewal baseline after the first month, 15% monthly churn after the second month, 10,000 new paying subscribers per month, and a team cost of 6 × RUB 400k per month. Revenue per new subscriber = net price × (1 + renewal after the first month / monthly churn). Margin and CAC are excluded, so this is revenue break-even, not profit break-even [^1][^2][^4][^8][^9].

Table A.1 — Unit economics and break-even threshold (indicative)

| Metric | Calculation | Result |
|---|---|---|
| Net revenue per subscriber per month | 699 × 0.85 | ≈ RUB 594 |
| Expected months after the first renewal | 0.50 / 0.15 | ≈ 3.33 months |
| Lifetime revenue per new subscriber | 1 + 0.50 / 0.15 = 4.333; 594 × 4.333 | ≈ RUB 2,574 (≈ RUB 2,570) |
| Uplift per subscriber from +1 pp renewal | 594 × 0.01 = 5.94; 5.94 / 0.15 | ≈ RUB 39.6 (≈ RUB 40) |
| New subscribers over 2 quarters | 10k per month × 6 months | 60,000 |
| Uplift per 1 pp over 2 quarters | 39.6 × 0.06 | ≈ RUB 2.38m (≈ 2.4) |
| One product team quarter | 6 × 1.2 | RUB 7.2m |
| Revenue break-even threshold | 7.2 / 2.38 | ≈ 3.03 pp (≈ 3) [^1][^2][^4][^8][^9] |
| Threshold at 10% monthly churn | 5.94 / 0.10 = 59.4; 59.4 × 0.06 = 3.56; 7.2 / 3.56 | ≈ 2.02 pp (≈ 2) [^1][^2][^4][^8][^9] |

Table A.2 — Two-quarter scenarios (60,000 new subscribers, indicative)

| Scenario | Calculation | Result |
|---|---|---|
| Base: renewal +3 pp | 3 × 2.38 | ≈ RUB 7.1m — pays back one team quarter [^1][^2][^4][^8][^9] |
| Conservative: renewal +1 pp | 1 × 2.38 | ≈ RUB 2.4m — does not pay back; switch to option D [^1][^3][^4][^6] |
| Downside: no effect | 0 × 2.38 | 0 — the program is wound down after the A/B test, loss of ≈ RUB 7.2m |

Sensitivity: with a renewal baseline of 45–55% the threshold barely moves; the value of 1 pp is inversely proportional to monthly churn [^1][^2][^4][^8][^9]. A/B test power: with a 50% baseline and a minimum detectable effect of 3 pp (significance level α = 0.05; 80% power), we need about 4,360 new subscribers per group — roughly a month of enrolment at 10,000 new subscribers a month, plus 30 days to the first renewal [^1][^2][^4][^8][^9]. CAC and the lifetime-value-to-CAC ratio remain a gap until the data is exported.

## APPENDIX B Excel models

Abbreviations in sheet names: MAU — monthly active users; LTV — customer lifetime value; CAC — customer acquisition cost; ARPU — average revenue per user; AOV — average order value; PESTEL — analysis of the external environment (political, economic, social, technological, environmental and legal factors); take rate — commission share; PAM — parent market (the broader market that contains the total addressable market); VC — variable costs.

| File | Sheets | What to edit |
|---|---|---|
| cohort_retention.xlsx | Input · Cohorts · Retention metrics | cohort sizes, retention curve |
| growth_model.xlsx | Input · 12-month model | MAU, growth, conversion, AOV, take rate |
| market_sizing.xlsx | Input · Funnel · PESTEL | PAM, funnel shares, environmental factors |
| unit_economics.xlsx | Input · Unit economics · LTV CAC sensitivity | ARPU, VC, CAC, churn |

## APPENDIX C Options considered and red team objections

Scores on a 1–5 scale are expert judgements, since we have no internal data. Weights come from the brief's criteria: renewal growth 35%, preserving revenue per paying user 25%, durability 20%, speed 10%, reversibility 10%.

Table C.1 — Options and verdicts

| Option | What it is | Weighted score | Verdict |
|---|---|---|---|
| A. Keep as is | Do not spend a team quarter; observe | 2.40 | Rejected: observing needs the same diagnosis, and the January cohort may cause a dip in February [^1][^5][^6][^11] |
| B. Diagnosis and quick wins | Cohorts, payment recovery, survey and interviews, pre-charge summary | 3.55 | Accepted as the first step: it resolves the uncertainty between C, D and E [^7][^12] |
| C. "First 6 Weeks" | A habit program for the first 6 weeks | 3.70 | The main bet if a drop in activation is confirmed [^1][^2][^3][^4] |
| D. First period matched to habit formation | A six-week introductory first period, longer plans, pause | 2.90 | Fallback if price turns out to be the main cause [^1][^3][^4][^6]; first-payment revenue falls 15–35% with a discount [^1][^3][^4][^6][^13] |
| E. Change acquisition and the promise | Narrow the channels, make an honest promise in ads | 3.05 | Priority if the drop is only in new channels and seasons [^5][^6]; 10–30% fewer new subscribers [^1][^3][^4][^5][^6] |
| F. Shut down the paid subscription | Free ad-supported model or closure | 1.00 | Rejected: irreversible, and the free market is crowded [^2][^10] |

Sensitivity: if C's renewal-growth score drops from 3 to 2 (activation is stable), C scores 3.35 and B moves to first place; if cohorts confirm a shift in audience mix, E scores 3.40. The diagnosis, not the table, decides between C and E.

Red team objections that changed the recommendation:
- "You are treating a persistent cause, not what changed in six months" → we added the main caveat and the launch condition for C: activation has dropped [^1][^2][^3][^4].
- "The +3–8 pp forecast has no basis" → we removed the range; C's effect is set as a minimum detectable effect and tested by A/B [^1][^2][^4][^8][^9].
- "Web billing data overstates the payment opportunity" → we rewrote the forecast to reflect app store constraints [^7][^12].
- "There are no cheaper alternatives" → we added the diagnosis (B) and the introductory first period (D) [^1][^3][^4][^6].
- "Price was dismissed despite the 2026 data" → price is now weighed equally with non-use [^9]; revenue preservation holds only under the assumption that the price has not changed.
