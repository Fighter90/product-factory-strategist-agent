# Пакет данных six-pager — Trial-to-paid decline in invoicing SaaS

> Собран 2026-12-07T07:38. Единственный вход текста six-pager-writer: пишите по слотам `outputs/SIX_PAGER.md` из этого пакета по спецификации `knowledge/templates/SIX_PAGER_PROMPT_GATE.md`. Рабочие документы 02–07 не вставляются: полная версия с доказательствами — REPORT.md. Чего в пакете нет — честный пробел.

## Запрос

A B2B invoicing SaaS for small creative agencies: fewer trial accounts convert to paid plans than a year ago. We need to understand why, decide what to change in the product and pricing, and what to tell prospects. The decision goes to the product committee in a month.

## Ситуация

### Quick answer

Open sources do not support "we became too expensive": paid incumbents raised prices in 2025–2026 [C010] [C011] [C029] [C022]. They do show that free tools now cover basic invoicing [C012] [C013] [C021], and that specialists sell the agency billing job, not generic invoicing [C049] [C028]. The leading candidate explanations (hypotheses, not yet tested on our data) are (a) more low-intent signups [C023] [C032] and (b) agencies not reaching the first-paid-invoice moment inside a 14-day trial [C024]. Confidence is moderate (grade C at best) because our own funnel data was not shared [C002]. The biggest unknown is the split of the decline between mix and activation.

### Market

- Free-to-paid benchmarks for free-trial products: 8–12% is good and 15–25% great [C009]; the median is about 8% with a bimodal spread [C008]. Opt-in trials convert at 18.2% in one consultancy's client dataset of SaaS companies [C005] (grade C).
- Trend: incumbent price increases (FreshBooks Plus at $43/month from March 2026 [C010]; QuickBooks Online at $38–$340 per month [C011]) → room for a mid-priced specialist; this is not a reason to discount.
- Trend: capable free invoicing (Zoho Invoice up to 1,000 invoices per year [C012]; Square with unlimited invoices [C013]) → generic invoicing no longer justifies a subscription on its own [C021].
- Trend: Harvest moved to seat plus usage pricing after its acquisition [C029] → some of its agency customers may be looking for alternatives (competitor-reported, grade D); the window is open during 2026–2027 renewals.
- Trend: EU e-invoicing mandates (Belgium live since January 2026 [C017]; Germany sending from January 2027 for larger firms and January 2028 for all [C018]) → compliance becomes a must-have feature in those markets and a reason to switch [C025].
- Trend: trial-model experiments (reverse trials at Canva, Notion, Airtable and others [C020]) → an option for us, with weak evidence in B2B invoicing [C027].

### Competitors

| Player / way (incl. do-nothing and DIY) | Advantage | Growth mechanics | Weakness | Risk to us |
|---|---|---|---|---|
| Free tools (Zoho Invoice, Square, Wave) | Zero price, enough for basic invoicing [C012] [C013] | Freemium, ecosystem upsell | No agency workflows (retainers, approvals, team time) | Absorb freelancers and price-sensitive trial users [C021] |
| Accounting suites (QuickBooks, Xero, FreshBooks) | Accountant-endorsed, full books | Accountant channel, bundles | Price rising [C010] [C011]; generic, not agency-specific | Agencies already on a suite see invoicing as "included" |
| Agency specialists (Bonsai, HoneyBook, Productive, Harvest) | Sell proposal-to-invoice, retainer and time-to-bill jobs [C049] | Content and SEO for agencies; short card-required trials [C016] | Harvest pricing turmoil [C029]; Bonsai has no free plan [C016] | Own the "agency billing" positioning we need |
| Spreadsheets + bank transfer (DIY / do nothing) | Free, familiar | — | Manual chasing, errors, no e-invoicing compliance | Default for the smallest agencies |

### Segments

| Segment | Who | Size [C###] | Job (JTBD) | Today's solution | Entry barrier |
|---|---|---|---|---|---|
| Small creative agencies (core) | Design, branding, digital and content studios of about 2–25 people [C003] | Not measured — internal data gap [C002] | Turn retainers, milestones and tracked hours into correct invoices and get paid without chasing [C031] | Accounting-suite invoicing, agency tools, spreadsheets | The billing cycle is longer than the trial [C024]; switching costs from their current tool |
| Solo freelancers (secondary) | Independent creatives | Not measured [C002] | Send a professional invoice for free [C032] | Free tools [C012] [C013] | Price: free alternatives are good enough [C021] |
| EU agencies under e-invoicing mandates (emerging) | Agencies in Belgium now, Germany from 2027 [C017] [C018] | Not measured | Stay compliant without changing the whole stack [C025] | Accounting suite or e-invoicing add-on | Need for proven Peppol/EN 16931 compliance |

The segment fixed for this work is **small creative agencies**. Freelancers are treated as a channel-mix effect to segment out, not as the target.

### What we know

### Q3–Q4. Competitive value and price
- Free tools cover basic invoicing: Zoho Invoice up to 1,000 invoices per year [C012] (grade C); Square offers unlimited invoices and recurring billing [C013] (grade C).
- Paid incumbents became more expensive: FreshBooks Lite/Plus/Premium at $23/$43/$70 per month from March 5, 2026 [C010] (grade A); QuickBooks Online at $38–$340 per month [C011], with prices typically rising once a year [C054] (grade C); Harvest moved to usage pricing [C029] (grade D, competitor source).
- Agency specialists sell job-specific billing [C049] (grade C); Bonsai runs a 7-day trial with a card required afterwards [C016] (grade C).

### Q6. Trial-model benchmarks
- Most common trial length: 14 days (62% of products) [C006] (grade B).
- Card-required trials convert at about 30%, more than 5x no-card trials [C007] (grade B); in one dataset opt-out trials convert at 48.8% vs 18.2% for opt-in, while visitor-to-trial falls to 2.5% from 8.5% [C005] (grade C).
- Reverse trials: practitioner reports of a 10–40% lift [C030] (grade D, assumption); used by Canva, Notion and others [C020] (grade C).

### Q5. Regulation
- Belgium: structured B2B e-invoicing mandatory since January 1, 2026 [C017] (grade B).
- Germany: receiving mandatory since 2025; sending from January 2027 (turnover above €800k) and January 2028 (all) [C018] (grade B).

### Hypotheses and forecasts

| Hypothesis/forecast | Grounds | What would confirm it | What would refute it |
|---|---|---|---|
| Signup mix shifted toward low-intent users [C023] | ← C032, C021 | Freelancer/"free invoice" channel share up year on year; agency-segment conversion stable | Agency-segment conversion fell as much as the total |
| Agencies don't reach the first paid invoice inside 14 days [C024] | ← C031, C006 | Conversion much higher for trials with an invoice paid before day 14; most first invoices are sent after day 14 | Most trials send and get paid within a week, yet still don't convert |
| Generic positioning loses to free tools and job-specific specialists [C028] | ← C015, C016, C012 | Lost-trial interviews name "free tool is enough" or a specialist | Lost trials cite bugs, missing integrations or price |
| Missing e-invoicing compliance disqualifies EU trials [C025] | ← C017, C018 | Conversion drop concentrated in Belgium and Germany; support tickets about Peppol | No geographic pattern |
| Card-required trial raises the rate but not paid accounts per visitor [C026] | ← C005, C007 | Test shows paid per visitor flat or down | Paid per visitor up |

### What we don't know

| Gap | Why we don't know | How to find out | Cost/time | Does it affect the decision? |
|---|---|---|---|---|
| 1. Our own trial-to-paid rate by segment and channel, this year vs last | Internal data not shared [C002] | Analyst query on trial cohorts by company size and channel | 2–3 days | Yes — separates mix from product causes |
| 2. Share of trials reaching "invoice paid" before trial end | Internal data not shared | Activation funnel from product events | 2 days | Yes — decides whether trial redesign is the lever [C002] [C024] |
| 3. Our e-invoicing compliance status (Peppol/EN 16931) | Not in the brief | Product audit with engineering | 1 day | Yes for EU markets |
| 4. Why lost trials left, in their words | No interviews in this run | 10–15 lost-trial interviews | 2 weeks | Yes — validates positioning [C002] |
| 5. Reverse-trial effect in B2B invoicing | No published B2B evidence [C030] | Controlled test | 6–8 weeks | Yes — sizes option B |
| 6. UK e-invoicing obligations for our UK customers | Not researched in this run; the brief names UK mandates | Check official UK guidance | 1 day | Only if UK is a material market |

### Contradictions between sources

- C005 vs C007: card-required conversion of 48.8% (First Page Sage, client dataset) [C005] vs about 30% (ChartMogul survey) [C007]. Kept open: different samples and definitions; we use the more conservative ChartMogul figure for planning.
- C008 vs C005: median free-trial conversion around 8% [C008] vs 18.2% for organic opt-in trials [C005]. Resolved as sample difference (broad survey vs one agency's clients); for planning, the 8–12% "good" band [C009] is used.

### Questions that could change the decision

1. Is the decline concentrated in low-intent signups (mix), or did agency-segment conversion fall too? (Gap 1)
2. Do agencies reach the first paid invoice before the trial ends? (Gap 2)
3. Are EU trials failing on e-invoicing compliance? (Gap 3)

## Claims (grade A–D)

| ID | Type | Grade | Claim | Sources |
|---|---|---|---|---|
| C001 | assumption | — | The product committee will choose one primary direction for the next 1–2 quarters; engineering capacity allows one significant change per quarter. | — |
| C002 | assumption | — | Internal product analytics (trial signups by channel, activation events, cohort conversion) exists in-house but was not shared for this work; internal metrics are treated as gaps. | — |
| C003 | assumption | — | Target customers are small creative agencies of roughly 2–25 people selling project- and retainer-based work, plus a long tail of freelancers who also sign up for trials. | — |
| C004 | assumption | — | Changes must not break pricing for existing paying customers (grandfathering is required for any price increase). | — |
| C005 | fact | C | Across First Page Sage's SaaS client dataset, organic opt-in (no card) free trials convert to paid at 18.2% while opt-out (card-required) trials convert at 48.8%; but visitor-to-trial for opt-out is only 2.5% vs 8.5% for opt-in. | S001 |
| C006 | fact | B | ChartMogul's conversion report: the most common trial length is 14 days (62% of products), followed by 7 and 30 days (14% each). | S003 |
| C007 | fact | B | ChartMogul: free trials that require a credit card see about 30% free-to-paid conversion — more than 5x trials that don't; only 20% of free-trial products require a card. | S003 |
| C008 | fact | C | Median free-trial conversion across B2B products is about 8%, and the distribution is bimodal: 20% of products convert below 2.5% and 23% convert above 25%. | S002 |
| C009 | fact | B | Benchmarks for good free-to-paid conversion: free-trial products 8–12% good and 15–25% great; self-serve freemium 3–5% good and 6–8% great. | S015 |
| C010 | fact | A | FreshBooks raised list prices from March 5, 2026: Lite $23/month, Plus $43/month, Premium $70/month (USD). | S004 |
| C011 | fact | C | QuickBooks Online pricing ranges from $38 to $340 per month (NerdWallet, 2026). | S008 |
| C012 | fact | C | Zoho Invoice offers a free plan allowing up to 1,000 invoices per year, with billable expenses and time tracking. | S006 |
| C013 | fact | C | Square offers free invoicing with unlimited contracts, invoices and estimates, recurring invoices and automated payment reminders. | S006 |
| C016 | fact | C | Bonsai offers no ongoing free plan: a 7-day full-access trial, after which a plan and a credit card are required. | S016 |
| C017 | fact | B | Belgium has required structured e-invoicing (EN 16931 / Peppol) for domestic B2B transactions since January 1, 2026. | S010 |
| C018 | fact | B | Germany: mandatory receiving of e-invoices since January 2025; mandatory sending from January 2027 for businesses above €800k turnover and from January 2028 for all. | S009 |
| C020 | fact | C | Reverse-trial examples in practice include Canva, Asana, Notion, Airtable and Dropbox. | S014 |
| C021 | inference | — | Free tools now cover the basic 'send an invoice and get paid' job at zero cost (Zoho Invoice, Square, Wave), so a trial that only demonstrates generic invoicing competes against free and loses the price argument. | — |
| C022 | inference | — | Price is unlikely to be the main cause relative to paid incumbents: FreshBooks, QuickBooks and Harvest all became more expensive in 2025–2026, widening rather than narrowing any price gap for a mid-priced specialist. | — |
| C023 | hypothesis | — | Trial-signup mix has shifted toward low-intent signups (solo freelancers and searchers for a free invoice generator) whose conversion is structurally lower than small agencies'. | — |
| C024 | hypothesis | — | A 14-day trial is shorter than a typical agency billing cycle (monthly retainer or milestone invoice), so many agencies never reach the 'client paid an invoice through us' moment before the trial ends. | — |
| C025 | hypothesis | — | In EU markets with B2B e-invoicing mandates (Belgium live, Germany sending from 2027), an invoicing tool without compliant structured e-invoicing (Peppol/EN 16931) is disqualified during the trial. | — |
| C026 | inference | — | Moving from no-card to card-required trial would raise trial-to-paid sharply but cut trial starts by roughly two-thirds; the headline rate is therefore a misleading target and the committee should optimise paid accounts per visitor. | — |
| C027 | inference | — | A reverse trial (full features during trial, then a limited free tier) could lift conversion by keeping non-converting agencies inside the product until their billing moment, but the evidence is anecdotal and mostly from collaboration tools, not B2B invoicing. | — |
| C028 | inference | — | Competing specialists sell the agency billing job (hours, retainers, proposal-to-invoice) rather than generic invoicing; a product positioned on generic invoicing sits between free tools and job-specific tools. | — |
| C029 | assumption | D | Harvest moved from flat per-seat pricing to seat fees plus usage charges after its 2025 acquisition by Bending Spoons; a competitor's blog reports some renewals 8 to 16 times higher (unverified, competitor source). | S012 |
| C030 | assumption | D | Reverse trials raise freemium-to-premium conversion by 10–40% (practitioner anecdote by Elena Verna, no published methodology). | S013 |
| C031 | hypothesis | — | Primary job of a small creative agency (2–25 people): turn retainers, project milestones and tracked hours into correct client invoices and get paid on time without chasing — billing is monthly or milestone-based, not per sale. | — |
| C032 | hypothesis | — | Secondary segment: solo freelancers who mainly need a free invoice template; they rarely need team, retainer or approval features and are the most price-sensitive trial users. | — |
| C033 | forecast | — | If nothing changes, trial-to-paid keeps drifting down over the next two quarters as free tools and agency specialists keep absorbing the generic-invoicing middle, and German e-invoicing (2027) adds a compliance reason to switch away. | — |
| C035 | forecast | — | Reverse trial with a limited free tier changes paid conversion of the trial cohort by roughly -10% to +25% relative in B2B invoicing; it also creates a free base that can upgrade later, but adds support and infrastructure cost. | — |
| C036 | forecast | — | Switching to a card-required trial raises trial-to-paid roughly 3–5x but reduces trial starts by about two-thirds, leaving paid accounts per visitor in a range of -20% to +20%. | — |
| C037 | inference | — | Winding down or handing customers to an accounting-suite partner returns engineering capacity but forfeits recurring revenue and the window created by incumbent price increases and Harvest's pricing change. | — |
| C038 | inference | — | The 14-day trial was likely the same length last year, so trial friction alone cannot explain a year-on-year drop; it can become decisive only because something around it changed — free tools became good enough and specialists sharpened agency positioning — or because the signup mix changed. | — |
| C039 | assumption | — | Our own list price versus agency specialists (Productive, Bonsai, HoneyBook) is not known in this work; 'keep pricing' is untested against the specialists we would position against. | — |
| C040 | forecast | — | Qualifying acquisition (cutting or re-targeting channels that bring freelancers and 'free invoice' searchers) restores the blended trial-to-paid rate quickly if the decline is mainly mix, at the cost of fewer trials; it does not grow agency conversion. | — |
| C045 | inference | — | Under the illustrative baseline (about 600 agency trials per month, 12% conversion), a 50/50 A/B test needs about 5,400 agency trials per arm to detect a 15% relative lift and about 1,400 per arm for a 30% lift (alpha 0.05, power 80%), i.e. about 18 vs 5 months; the final conversion read is therefore only feasible for large effects, and a leading activation metric is needed. | — |
| C046 | assumption | — | Example unit-economics inputs to be replaced with internal finance data: variable costs about 20% of revenue (hosting, payment fees, support) and blended CAC about $300 per new paid account. | — |
| C047 | assumption | — | Illustrative planning baseline until internal data replaces it: 1,000 trial starts per month; 60% agencies converting at 12% and 40% freelancers converting at 2% (blended 8% now vs about 10% a year ago); average revenue per paid account $40 per month; monthly logo churn 3%. | — |
| C048 | forecast | — | Agency billing-cycle trial (trial extended from 14 to 30 days once the first real client invoice is sent, guided first retainer/milestone invoice, agency-job onboarding) raises agency-segment trial-to-paid by a relative 15–30% within two quarters, if gap 2 confirms that most agencies do not reach a paid invoice inside 14 days. | — |
| C049 | fact | C | Agency-focused tools position invoicing around the agency billing job — turning hours, a retainer or a signed proposal into a bill (for example FreshBooks Plus at $43/month for retainer shops, HoneyBook Starter at $29/month for proposal-led studios, Bonsai Essentials from $19). | S011 |
| C050 | forecast | — | Under the illustrative baseline, a 15–30% relative lift in agency-segment conversion adds about 11–22 paid accounts per 1,000 trials (from 80 to 91–102), i.e. about $440–$880 of new MRR per monthly trial cohort and blended trial-to-paid of 9.1–10.2%. | — |
| C051 | assumption | — | Delivering Option B takes about 1.5 squad-quarters (onboarding flow, trial-extension logic, messaging, plus retainer/milestone invoice templates and accounting-suite sync if not already in the product), estimated at roughly $150k–$220k fully loaded. | — |
| C053 | forecast | — | Under the illustrative baseline (ARPA $40/month, 3% monthly churn, 80% gross margin) lifetime gross profit per paid account is about $1,070, so the extra 11–22 accounts per monthly cohort are worth about $12k–$23k of lifetime gross profit per cohort (about $140k–$280k for a year of cohorts). Cumulative cash payback of the $150k–$220k cost takes about 23–43 months (about 27–33 months at the mid effect): Option B is a medium-term investment, not a quick win. | — |
| C054 | fact | C | QuickBooks Online prices tend to increase once a year, typically in the summer (NerdWallet price history). | S008 |

## Sources

| ID | Title | Where | Origin | Date |
|---|---|---|---|---|
| S001 | SaaS Free Trial Conversion Rate Benchmarks – First Page Sage | https://firstpagesage.com/seo-blog/saas-free-trial-conversion-rate-benchmarks/ | public | 2026-12-07 |
| S002 | SaaS Conversion Rate Benchmarks 2026: Free Trial + 6 Fixes | https://userpilot.com/blog/free-trial-conversion-rate/ | public | 2026-12-07 |
| S003 | The SaaS Conversion Report: A new look at free-to-paid conversion / ChartMogul | https://chartmogul.com/reports/saas-conversion-report/ | public | 2026-12-07 |
| S004 | Price Change 2026 - FreshBooks | https://www.freshbooks.com/faq-price-change | public | 2026-12-07 |
| S005 | https://support.freshbooks.com/hc/en-us/articles/360006873232-What-is-the-pricing | https://support.freshbooks.com/hc/en-us/articles/360006873232-What-is-the-pricing | public | 2026-12-07 |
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

## Расчёты (calcs)

- **unit_econ:** {"arpu": 40, "vc_share": 0.2, "cac": 300, "churn_month": 0.03, "note": "ARPA $40/month and churn 3%/month — illustrative baseline [C041]; variable cost share 20% and CAC $300 — EXAMPLE, replace with finance data [C046]"}
- **growth:** {"mau_start": 1000, "mau_growth_month": 0.0, "conv_order": 0.08, "orders_per_active": 1, "aov": 40, "take_rate": 1.0, "margin": 0.8, "note": "Mapped to trials: 1,000 trial starts/month, blended 8% conversion, $40 per paid account [C041]; margin 80% = 1 − variable cost share [C046]. EXAMPLE mapping of the generic growth model."}
- **cohort:** {"sizes": [80, 85, 91, 96, 102, 102], "retention": [1.0, 0.97, 0.941, 0.913, 0.885, 0.859, 0.833, 0.808, 0.784, 0.76, 0.737, 0.715], "note": "Monthly paid-account cohorts ramping from 80 to the forecast 102 per 1,000 trials [C042]; retention from 3% monthly churn [C041]"}
- **market:** {"pam": null, "tam_share": null, "sam_share": null, "som_share": null}
- **производные:** {"arpu": 40, "cm": 32.0, "life": 33.333333333333336, "ltv": 1066.6666666666667, "cac": 300, "cr_free_paid": null, "cac_paying": null, "cac_eff": 300, "ltv_cac": 3.555555555555556, "payback": 9.375}

## Варианты

### Option A: Keep as is (status quo)

**Essence.** Keep the 14-day no-card trial, current plans and generic "online invoicing" messaging. The base forecast is not "zero": conversion keeps drifting down as free tools and agency specialists squeeze the generic middle [C033].
**What would have to be true.** The decline is temporary or caused by a channel blip that fixes itself [C023]; competitors' price increases pull agencies back to us on their own [C022].
**Effect.** (forecast) Continued slow decline over two quarters [C033].
**Costs and revenue.** No new spend; revenue from new accounts keeps falling with conversion.
**Risks.** German e-invoicing sending obligations from 2027 [C018] give EU agencies a reason to switch to compliant tools.
### Objections
- "The committee asked for a decision; 'wait' without a diagnostic is not one."
- "Price increases by incumbents [C010] help only if prospects find us and see the difference — they currently don't."
**What would refute this option.** Gap 1 shows agency-segment conversion is flat and the whole decline comes from a one-off channel change.

### Option B: Agency billing-cycle trial and agency-job positioning

**Essence.** Keep pricing; redesign the trial around the agency's billing moment. The trial is extended from 14 to 30 days as soon as the user sends a first real client invoice (so value is not held hostage to the client's net-30 terms and an idle trial cannot run forever); onboarding asks "retainer, milestone or hourly?" and builds the first real invoice with the user; e-invoicing compliance is shown where relevant. Messaging moves from "online invoicing" to "get paid for retainers and milestones without chasing", with sync into the agency's accounting suite rather than competing with it [C028] [C031].
**For whom / which job.** Small creative agencies [C003]: turn retainers, milestones and hours into invoices and get paid [C031].
**What would have to be true.** Most agency trials don't reach a paid invoice inside 14 days [C024]; this friction became decisive this year because free tools and specialists changed around it, not because the trial changed [C038]; agencies value job-specific billing over free generic tools [C028]; our price is competitive with the specialists [C039].
**Effect.** (forecast) Agency-segment trial-to-paid up a relative 15–30% within two quarters [C048].
**Costs and revenue.** About 1.5 squad-quarters, $150k–$220k [C051] (onboarding + trial-length logic + messaging); no price change, no risk to existing customers [C004].
**Risks.** If the decline is mostly mix [C023], the agency-segment lift will not show in the blended rate.
### Objections
- "A longer trial delays revenue and can lower urgency — only 14% of products run 30-day trials and 62% run 14 days [C006]; the industry default is short."
- "You are building on hypothesis C024 with no internal data yet [C002] — and a 14-day trial existed last year too, so it cannot by itself explain a drop [C038]."
- "Our price against Productive, Bonsai and HoneyBook is unknown [C039]; 'keep pricing' is untested."
- "Positioning on the agency job puts us head-to-head with Bonsai and HoneyBook [C049]."
**What would refute this option.** Gap 2 shows most agency trials already send and get paid within 14 days but still don't convert. [C006]

### Option C: Reverse trial with a limited free tier

**Essence.** Every signup gets full features for 14 days, then falls back to a free tier (for example, up to 3 clients, no retainers, no team seats). Agencies upgrade when they need retainers or a second user; freelancers stay free. [C006]
**For whom / which job.** Both segments: freelancers get a free invoice tool [C032]; agencies get time to reach their billing moment [C027].
**What would have to be true.** The free tier is useful enough to retain non-converters but limited enough that agencies outgrow it [C027]; reverse-trial lifts reported elsewhere [C030] [C020] transfer to B2B invoicing.
**Effect.** (forecast) Paid conversion of the trial cohort from -10% to +25% relative, plus a free base that may upgrade later [C035].
**Costs and revenue.** Packaging work, billing changes, support load for free users; risk of downgrades from the cheapest paid plan to free.
**Risks.** Competes on the price axis where free tools are strongest [C021]; cannibalisation of entry-plan revenue.
### Objections
- "Evidence for reverse trials is anecdotal and from collaboration tools, not invoicing [C030]."
- "A free tier attracts even more freelancers and makes the blended conversion metric worse, even if revenue holds."
- "Existing customers on the entry plan will ask why they pay for what is now free [C004]."
**What would refute this option.** A test where paid accounts per 100 signups fall, or the free-to-paid upgrade rate after 90 days is negligible. [C026]

### Option D: Card-required (opt-out) trial

**Essence.** Require a card to start the trial; auto-convert at day 14 unless cancelled.
**What would have to be true.** Fewer but more committed trials produce at least as many paid accounts [C026].
**Effect.** (forecast) Trial-to-paid up roughly 3–5x, trial starts down by about two-thirds; paid accounts per visitor from -20% to +20% [C036].
**Costs and revenue.** Small build; potential refund and chargeback costs.
**Risks.** Improves the reported rate without fixing the cause; makes the funnel smaller and less informative.
### Objections
- "This games the metric the committee is watching instead of fixing why agencies don't see value [C026]."
- "Card-gated trials suit products with fast time-to-value; invoicing value appears only at the billing moment [C024]."
**What would refute this option.** A test shows paid accounts per visitor drop or early churn rises.

### Option E: Qualify acquisition (fix the mix)

**Essence.** Cut or re-target channels and keywords that bring freelancers and "free invoice" searchers; add a qualification question at signup (team size, billing model) and route freelancers to a lighter path.
**For whom / which job.** Protects the agency funnel [C003]; does not change the product.
**What would have to be true.** The decline is mainly a shift in signup mix [C023] [C032].
**Effect.** (forecast) Blended trial-to-paid recovers quickly if the cause is mix, with fewer trials; agency conversion does not grow [C040].
**Costs and revenue.** Marketing and analytics time; possible loss of some future agency customers who start as freelancers.
**Risks.** Improves the blended rate without adding paid accounts; leaves the competitive gap [C028] untouched.
### Objections
- "If agency-segment conversion fell too, this treats a symptom."
- "Fewer trials shrink the top of the funnel at a time when Harvest customers are shopping for alternatives [C029]."
**What would refute this option.** Gap 1 shows agency-segment conversion fell as much as the blended rate.

### Option F: Wind down the direction (shut down / hand off)

**Essence.** Stop investing in new-customer acquisition, keep serving existing customers, and negotiate a migration partnership with an accounting suite.
**What would have to be true.** The agency invoicing niche cannot be defended between free tools and suites [C021] [C028].
**Effect.** Frees engineering capacity; forfeits recurring revenue and the window from incumbent price increases [C037].
**Costs and revenue.** Revenue declines with churn; migration and partnership costs.
**Risks.** Exiting while competitors' price changes [C010] [C029] are pushing agencies to look for alternatives.
### Objections
- "We have not shown the product is the problem; exiting on a conversion dip with no internal diagnosis is premature [C002]."
**What would refute this option.** Any of the diagnostics shows a fixable cause (mix or activation).

### Comparison

Scores 1 (weak) to 5 (strong). Weights follow the brief's goal: restore conversion without lowering revenue per account or raising early churn, with one significant change per quarter [C001].

Scores are the team's expert judgement on the evidence above, not a calculation; they show the reasoning, not precision.

| Criterion (from the brief's goal) | Weight and why | A | B | C | D | E | F |
|---|---|---|---|---|---|---|---|
| Paid accounts per visitor (the real goal, not the rate) | 30% — the committee's outcome | 1 | 3 | 3 | 2 | 2 | 1 [C001] |
| Revenue per new account | 20% — brief constraint | 3 | 4 | 2 | 3 | 3 | 1 [C001] |
| Strength of evidence behind the option | 20% — decision in a month | 2 | 2 | 2 | 3 | 2 | 2 [C001] |
| Delivery within one quarter of capacity | 15% — brief constraint [C001] | 5 | 3 | 2 | 5 | 5 | 3 |
| Risk to existing customers | 15% — no breaking changes [C004] | 5 | 5 | 2 | 4 | 5 | 2 |
| **Weighted score** | | 2.8 | 3.3 | 2.3 | 3.1 | 3.1 | 1.6 |

### Red-team objections that changed the options

- B (strongest objection): a 14-day trial existed last year too, so it cannot alone explain a drop [C038]. B is now framed as fixing a friction that became decisive because the alternatives changed; the diagnostic gate must show what changed year on year before build money is committed.
- B: "trial until first client payment" depended on clients' net-30 terms; replaced with "extend to 30 days once the first real invoice is sent". [C048]
- B: our price against specialists is unknown [C039]; a price check against Productive, Bonsai and HoneyBook is added to the diagnostic gate.
- B's evidence score lowered from 3 to 2; scores are labelled as judgement, not calculation.
- New Option E (fix acquisition) added — it was a fallback, though mix [C023] is an equal candidate cause. Option F is the exit.
- Billing-layer positioning (sync into Xero/QuickBooks rather than compete) folded into B's messaging.
- B: added a diagnostic gate — the first two weeks run gaps 1–3 before build starts; if gap 1 shows the decline is mainly mix, the budget moves to acquisition qualification and B shrinks to messaging only.
- C: reframed from "fix the decline" to "follow-up test" — it optimises a different metric (free base) and has the weakest evidence [C030].
- D: kept as a testable alternative but marked as metric-gaming risk; the success metric for every option is paid accounts per visitor, not trial-to-paid rate [C026].
- A: base forecast made explicit (drift down) instead of "no change" [C033].

### Recommendation

Option B, with a two-week diagnostic gate that also decides between B and E, because it targets a leading candidate cause (agencies not reaching their billing moment [C024]) and the strongest positioning gap [C028], without touching prices for existing customers [C004], while incumbents' price increases [C022] keep our price competitive. Option C is the follow-up test for the freelancer segment.

The recommendation changes if: gap 1 shows agency-segment conversion held steady and the decline is mostly mix → Option E plus B's messaging only; gap 2 shows agencies already reach paid invoices within 14 days → test Option C or D instead; gap 3 shows we are not e-invoicing compliant → compliance becomes the first build item in EU markets. [C006]

## Продуктовая стратегия (выписка)

### Vision

- In three years we are the billing layer small creative agencies use to turn retainers, milestones and hours into paid invoices, synced into whatever accounting suite they keep [C028] [C031].
- What we believe: generic invoicing is free now [C021]; agencies pay for their specific billing job [C049]; compliance with e-invoicing mandates becomes a must-have in the EU [C017] [C018].

| Goal | Metric | Today | Target | Date | Basis |
|---|---|---|---|---|---|
| Restore conversion | Agency-segment trial-to-paid | 12% (illustrative) [C047] | 13.8–15.6% [C050] | 2027-07-01 | [C048] |
| Grow paid accounts, not just the rate | Paid accounts per 1,000 trials | 80 [C047] | 91–102 [C050] | 2027-07-01 | [C050] |

- Tenets:
  - We optimise paid accounts per visitor, not the trial-to-paid rate, even when a gated trial would make the rate look better — because the rate can be gamed [C026].
  - We sell the agency billing job, not "invoicing", even when "free invoice" keywords bring more signups — because generic invoicing is free elsewhere [C021].
  - We sync into accounting suites instead of competing with them [C028].
  - We do not change prices for existing customers [C004].

### Audience and its job

| Segment | Who | Size [C###] | Job (JTBD): "When …, I want …, so that …" | Entry barrier | Priority |
|---|---|---|---|---|---|
| Small creative agencies | Studios of about 2–25 people [C003] | 60% of trials (illustrative) [C047] | When a retainer month or project milestone closes, I want the right invoice out and paid without chasing, so that cash flow is predictable [C031] | Billing moment falls after the trial [C024] | First |
| EU agencies under mandates | Belgium now, Germany from 2027 [C017] [C018] | Not measured [C002] | When the mandate applies, I want compliant e-invoices without changing my stack, so that I avoid penalties [C025] | Proof of compliance | First, if gap 3 confirms |
| Solo freelancers | Independent creatives [C032] | 40% of trials (illustrative) [C047] | When I finish a job, I want a professional invoice for free [C032] | Free tools are enough [C021] | Not now (Option C test later) |

### Alternatives

| How they solve it today | Why they choose it | Weakness | Risk to us | Source |
|---|---|---|---|---|
| Free invoicing (Zoho Invoice, Square) | Free, capable for basics [C012] [C013] | No retainers, approvals or team time | Absorbs freelancers [C021] | S006 |
| Accounting suites (FreshBooks, QuickBooks, Xero) | Full books, accountant channel | Rising prices [C010] [C011] | Agencies see invoicing as "included" | S004, S008 |
| Agency specialists (Bonsai, HoneyBook, Productive, Harvest) | Job-specific billing [C049] | Short card-gated trials [C016]; Harvest pricing turmoil [C029] | Own our target positioning | S011, S012, S016 |
| Spreadsheets and bank transfer | Free, familiar | Manual chasing, no compliance | Default for the smallest studios | — |

### Value proposition

- For small creative agencies that bill retainers and milestones, our product is the agency billing layer that turns closed work into paid invoices and syncs them to the books; unlike free invoice tools, we handle retainers, milestones and team hours, and unlike accounting suites we are built around the agency billing cycle [C049] [C028] [C031].

| Stage | Today: action and pain | Loss [C###] | Tomorrow: what changes | Stage metric |
|---|---|---|---|---|
| Signup | Generic "invoicing" promise attracts freelancers | Low-intent mix [C023] | Signup asks billing model and team size | Agency share of trials |
| First session | Empty invoice editor | No path to the agency's real invoice [C024] | Guided setup of the first retainer or milestone invoice | First real invoice sent |
| Trial window | Trial ends before the billing moment | 14-day default [C006] | Trial extends to 30 days when the first real invoice is sent | Trials reaching a paid invoice |
| Decision | Compare with free tools | Price argument lost [C021] | Value shown: time saved, paid on time, compliance | Trial-to-paid, agency segment |

### Chosen direction

- The bet: keep pricing, redesign the trial around the agency billing moment and reposition on the agency job [C028] [C031]. The strongest red-team objection — a 14-day trial existed last year too, so it cannot alone explain the drop [C038] — is answered by the diagnostic gate: build money is committed only after we see what changed year on year.
- **Initiative 1 — Diagnostic gate (weeks 1–2):** split conversion by segment and channel for both years; measure share of trials reaching a paid invoice; audit e-invoicing compliance; check our price against Productive, Bonsai, HoneyBook [C039]. **Result by week 2:** B vs E decision recorded.
- **Initiative 2 — Agency onboarding (Q1 2027):** signup qualification; guided first retainer/milestone invoice; accounting-suite sync on the first screen. **Result by Q1:** share of agency trials sending a real invoice in week 1 up.
- **Initiative 3 — Billing-cycle trial (Q1 2027):** extend to 30 days on first real invoice; reminder at the client's due date. **Result by Q2:** agency trial-to-paid lift visible against control [C048].
- **Initiative 4 — Agency positioning and compliance message (Q1–Q2 2027):** new landing pages and messaging; e-invoicing compliance shown where it applies. **Result by Q2:** agency share of trials up.

| Initiative | Focus | User needs | Solutions (tactics) | Effect (range) | Owner |
|---|---|---|---|---|---|
| 1. Diagnostic gate | Evidence | — | Cohort split, activation funnel, compliance audit, price check | Decision quality | Head of Analytics |
| 2. Agency onboarding | Activation | Get the first real invoice out fast | Qualification, guided invoice, suite sync | Part of 15–30% lift [C048] | Product lead, Activation |
| 3. Billing-cycle trial | Trial model | Reach the billing moment | 30-day extension on first invoice | Part of 15–30% lift [C048] | Product lead, Growth |
| 4. Positioning | Acquisition mix | Understand fit | Agency landing pages, compliance message | Agency share of trials up [C040] | Head of Marketing |

### Roadmap

| Quarter | What we launch | Outcome | Checkpoint / decision |
|---|---|---|---|
| Jan 2027 (weeks 1–2) | Diagnostic gate | Cause split known (mix vs activation vs compliance) | B vs E decision |
| Q1 2027 | Agency onboarding + billing-cycle trial (A/B, 50/50) | More agency trials reach a paid invoice | Interim read at 6 weeks [C045] |
| Q2 2027 | Rollout of the winning variant + positioning | Agency trial-to-paid 13.8–15.6% [C050] | Committee review 2027-07-01 |
| H2 2027 | Option C test for freelancers (reverse trial) if B holds | Free base with upgrade path | Go/no-go on free tier |

### Required capabilities

| Capability | Have now | Need | Who / effort (person-months) | When | Bottleneck? |
|---|---|---|---|---|---|
| Cohort analytics by segment | Partly (assumed) [C002] | Segment field at signup | Analyst, 0.5 | Jan 2027 | Yes |
| Experimentation on trial length | Unknown | Feature flag on trial logic | Engineer, 1 | Q1 2027 | No |
| E-invoicing (Peppol/EN 16931) | Unknown — gap 3 | Compliance if missing | Engineering, to be sized | After gate | Possibly |

### Go-to-market

- Channels: agency-focused content and comparison pages (Harvest and Bonsai alternatives) [C029] [C016]; accountant and suite marketplaces for sync; fewer generic "free invoice" keywords [C040].
- Launch order: A/B test on new agency trials → full rollout after the 6-week read → EU compliance messaging where gap 3 confirms.
- Pricing and packaging unchanged in this phase [C004]; a price check against specialists runs inside the gate [C039].

### Conscious trade-offs

- We do not add a free tier now: it competes where free tools are strongest [C021] and has the weakest evidence [C030]; freelancers are deprioritised and may convert less.
- We do not require a card at trial start: it improves the rate, not paid accounts per visitor [C026] [C036].
- We do not change prices this half [C004], accepting that we leave possible price upside unexplored.
- We accept a longer trial for engaged agencies, which delays first payment by up to two weeks for that group.

### Economics

- Revenue formula: new MRR = trial starts × agency share × agency conversion × ARPA + freelancer starts × freelancer conversion × ARPA.
- Illustrative baseline: 1,000 trial starts per month, blended 8% now vs about 10% a year ago, ARPA $40 per month, churn 3% per month [C047].
- Effect (forecast): +11–22 paid accounts per 1,000 trials, +$440–$880 new MRR per monthly cohort [C050]; about $140k–$280k of lifetime gross profit per year of cohorts [C053].
- Cost: about $150k–$220k for about 1.5 squad-quarters, including retainer/milestone templates and accounting-suite sync if they are not already in the product [C051]. On gross margin, cumulative cash payback takes about 23–43 months (about 27–33 months at the mid effect) [C053]: a medium-term investment, which is why the diagnostic gate comes first and the leading metric is read at 6 weeks.
- Scenarios: base = 22% relative agency lift; conservative = 15% [C048]; adverse = no lift (mix was the cause) → switch to Option E [C040].

### Metrics

- North-star: paid agency accounts per 1,000 trial starts — it rewards both better mix and better activation and cannot be gamed by gating [C026].
- Tree: agency share of trials → share sending a real invoice in week 1 → share reaching a paid invoice in the trial → trial-to-paid (agency) → 90-day retention.
- Counter-metrics: 90-day logo churn of new accounts (alarm: higher than control); revenue per new account (alarm: lower than control); trial starts (alarm: falls more than the agency-share gain explains).

### Risks and mitigation

| Risk | Type | Probability | Impact | Mitigation | Early warning signal |
|---|---|---|---|---|---|
| Decline is mostly mix; B shows no blended lift [C023] | Diagnosis | Medium | High | Gate decides B vs E | Gap 1 result |
| Longer trial lowers urgency (untested; industry default is 14 days [C006]) | Product | Medium | Medium | Extension only after a real invoice | Lower conversion in variant |
| Specialists copy the message [C049] | Competitive | High | Medium | Back message with suite sync and compliance | Competitor landing pages change |
| We are not e-invoicing compliant [C025] | Regulatory | Unknown | High in EU | Compliance audit in gate | Support tickets on Peppol |

## Выбор руководителя

- Confirm brief as drafted (recommended) — QA autopilot
- B: Agency billing-cycle trial + positioning with a 2-week diagnostic gate deciding B vs E (recommended) — QA autopilot
- Approve as recorded (recommended) — QA autopilot

## Инициативы (Outcome-роадмап)


## KPI

## Решения

- **D001** — Trial-to-paid recovery: agency billing-cycle trial behind a diagnostic gate: Fund Option B: agency onboarding, 30-day extension after the first real invoice, agency-job positioning; a 2-week diagnostic gate first decides B vs E (acquisition qualification) and whether e-invoicing compliance goes first. Prices for existing customers unchanged. (отв. CPO); основания: C024, C028, C021, C022, C048, C050, C053, C045
