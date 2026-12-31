# Situation map: Trial-to-paid decline in invoicing SaaS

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
