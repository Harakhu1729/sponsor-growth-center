# Pune Sponsor Growth Center: RISA Growth APM, Challenge B (Sponsorship Growth)

**Author:** Harshvardhan Khumkar (IIT Kharagpur)
**Tier-1 city:** Pune
**Product link:** https://sponsor-growth-center-ngrykusekkw3onnusk6bun.streamlit.app/
**Deck:** `RISA_PM_deck.pdf` (3 slides; the final version, and the reference for every figure here)

Figures come from `work/strategist/numbers.json` (129 tagged keys, written by `model.py`). The README was first generated from that file, then edited by hand to match the final deck. Derived arithmetic is shown with its formula and was run in Python.

**Tag legend (used everywhere)**

| Tag | Meaning |
|---|---|
| [S] | Sourced: fact from a published web source (URL in section 2), or from the sponsor dataset `inputs/sponsor_dataset.xlsx` (CampusFest 2025). **The dataset is fictional**; it is used for rates and patterns, not as real-world truth. |
| [SRC] | Fact from our own questionnaire, `inputs/questionnaire_answers.csv`. **n=2 respondents, both from COEP Technological University, Pune.** Anecdotal: read as a range, never as a finding. |
| [A] | Assumption, with the reason stated. |

---

## 1. Summary

**City: Pune.** Mumbai leads Pune on brand-HQ and agency density [S: exchange4media, URL in section 2]; this README does not claim otherwise. Pune is chosen because (a) it has the most documented, recent college-fest sponsorship material in our search (at least six 2025-26 Pune fests with public sponsor material, plus a published tier ladder with prices), (b) student scale (SPPU 64,822 engineering admissions, AY 2026-27 [S]), and (c) a strong office-leasing and hiring market where startups sit (highest nine-month leasing total since 2018 [S]). Confidence: medium on the fest-market evidence, low on brand-HQ density, because no city's HQ count was found. The "Tier-1" label comes from the assignment [A: not independently verified]. Bengaluru and Delhi NCR had too little sponsor evidence to rank.

**Targets (16-day sales window [A])**

| | Committed value | Signed deals | Prospects needed | Tag |
|---|---|---|---|---|
| CampusFest 2025 actual (baseline and floor) | ₹22.4L | 24 | 180 | [S] |
| **Base target** (2025 rates, no lift) | **₹23.1L** (+₹0.7L vs 2025) | 25 | 189 | [S] rates |
| **Stretch target** (same rates, more prospects) | **₹28.7L** (+₹5.6L vs base) | 31 (+6 vs base) | 237 | [A] |

Both targets are back-solved and rounded **up** (you cannot sign 0.2 of a deal). The base starts from the ₹22.4L floor [S] and the stretch from ₹28.0L (25% above the floor, owner-set [A]); 25 and 31 deals x median ₹92,500 give ₹23.1L and ₹28.7L.

**Ranked bets (slide 2): four live and one rejected.** (1) Warm intros from past sponsors and alumni, ICE 100, double down; (2) F&B and consumer brands, ICE 48, pilot; (3) Startup hiring drives (Kharadi, Baner, Hinjewadi, Wakad), ICE 40, pilot; (4) Web inbound packages, ICE 40, cap; (5) REJECT: cold email and LinkedIn blasts, ICE 4.

**Five signals (slide 3)** with green / amber / red thresholds: reply rate on day 5, full review on days 7 and 14. Amber or red opens a task with an owner and a date (section 6).

**Product:** a Streamlit app with a funnel dashboard, a campaign/deal/task manager, a Bets and Timeline page, and an AI analyst chatbot that answers only from the live database. Edits persist and change the dashboard and the chatbot's answers. Status at submission: live at https://sponsor-growth-center-ngrykusekkw3onnusk6bun.streamlit.app/ (Streamlit Community Cloud + Supabase Postgres); see section 7.

**Two things to know before reading further**
1. The dataset has **no cash or payment fields** [S: `data/SCHEMA.md`]. "Committed" means a reported commitment, not cash received. Cash figures in this README come from the questionnaire [SRC, n=2] or are modelled [A].
2. **Timing risk.** The 2025 median from first touch to signed is 16.1 days [S] against a 16-day window [A]: the median path is 0.1 days over the window, which leaves no slack for any prospect not touched in the first days. Section 10 explains what that forces.

---

## 2. Research and data sources

### 2.1 Internal data
| Source | What we used | Tag |
|---|---|---|
| `inputs/sponsor_dataset.xlsx` (CampusFest 2025, fictional). Cleaned by ANALYST: duplicate IDs removed (3 interactions, 1 qualification version, 2 opportunity versions), latest full-state version kept per brand/opportunity. Cleaned tables in `data/`; facts in `work/analyst/facts.md`, reproducible with `work/analyst/facts.py`. | Funnel counts, rates, deal sizes, cycle times, channel and category results | [S] |
| `inputs/questionnaire_answers.csv` (transcribed verbatim from `inputs/questionnaire_ans/` by `work/strategist/transcribe_survey.py`). Questions in `submission/questionnaire_final.md`. | Reply rate, proposal-to-signed, typical deal, advance asked, days to cash, never-paid share | [SRC] n=2 |
| `inputs/attendee_dataset.xlsx` | **Not used** (attendee funnel and spend; not sponsor-relevant) | none |

### 2.2 City choice (Pune vs Mumbai, Bengaluru, Delhi NCR)
Full table with URLs: `research/city.md`. Key evidence for the README:
- **Mumbai leads on brand-HQ density**: https://www.exchange4media.com/advertising-news/is-the-mumbai-centric-agency-model-finally-breaking-158057.html and https://www.exchange4media.com/advertising-news/where-did-creativity-go-how-indian-advertising-became-a-two-city-industry-158106.html [S]. No city's brand-HQ count was found.
- **Pune fest sponsor material 2025-26**: Ignisense '25, SIIB (title ₹4,00,000; co-sponsor ₹2,50,000; base ₹90,000) https://siib.ac.in/wp-content/uploads/2025/01/Official-Sponsorship-Proposal-Ignisense-2025.pdf [S, official, Feb 2025]; Persona '25, MIT ADT https://www.mitpersonafest.mituniversity.ac.in/wp-content/uploads/2025/02/PERSONA_2025_Sponsorship_deck-4.pdf ; MindSpark '26, COEP (Wipro PARI, Autodesk, Forbes Marshall) https://www.punekarnews.in/?p=246897 ; Transcend '25, SIBM (Acer title) https://sibm.edu/transcend25 ; Symbhav '25 https://www.punekarnews.in/?p=202156 [S]. Footfall figures are organiser-reported and unaudited.
- **Case against Pune (stated, not hidden):** Pune fest prices look small next to, for example, Amity UNIFEST '25 (title ₹50 lakh; https://www.amity.edu/unifest/sponsorship.asp, Amity is not a Pune fest), and named Pune sponsors are mostly industrial or regional. A Pune base could still pitch Mumbai-HQ brands remotely [A, untested].

### 2.3 Pune market claims used on slides 1 and 2 (SCOUT verification, `research/pune_targets.md`, 10 of 10 located)
Wording follows SCOUT's corrections.

| Claim (as worded here) | Source | Date | Conf. |
|---|---|---|---|
| Pune leased 8.8 mn sq ft in 9M 2026, the **highest nine-month total since 2018** (not described as a record) | Knight Frank via Punekar News: https://www.punekarnews.in/?p=247175 | 12 Oct 2026 | H |
| GCCs took 35% of Pune office transactions (secondary report of Knight Frank data) | same article | 12 Oct 2026 | M |
| Flex took 54.8% of Pune's Q1 2026 leasing volume (a share of Pune, not of India) | JLL India Q1 2026: https://www.jll.com/en-in/newsroom/india-s-office-market-defies-global-headwinds-with-record-breaking | ~Apr 2026 | H |
| Redbrick Offices, 0.4 mn sq ft lease at AP4 Tech Park, reported at Wagholi (one version says Kharadi Annexe; company-supplied figures) | https://www.tribuneindia.com/news/business/redbrick-offices-signs-0-4-million-sq-ft-lease-at-ap4-tech-park-marks-one-of-punes-largest-office-deals/ | 9 Mar 2026 | M |
| Accenture, 3.45 lakh sq ft, Phoenix Millennium Towers, **Wakad** | https://addressadvisors.com/news/accenture-pune-office-phoenix-millennium-towers ; https://trak.in/stories/accenture-spends-rs-355-cr-to-lease-3-45-lkh-sq-feet-office-space-in-pune/ | Jul 2026 | M |
| Accenture, over 6 lakh sq ft, reported at **Baner**, same building name as the Wakad item. **These may be one deal reported twice; not resolved, so the two are not added together.** | https://www.peoplematters.in/news/business/accenture-signs-indian-rupee325-crore-pune-office-deal-to-set-up-global-capability-centre-49508 | 1 May 2026 | M |
| IndiQube: 1,140-seat lease to a GCC client; **₹54 cr is IndiQube's expected five-year revenue, not a deal value** | https://www.outlookbusiness.com/corporate/indiqube-spaces-leases-1140-desks-in-pune-to-gcc-client-expects-54-cr-revenue-in-5-yrs | 19-20 Mar 2026 | M |
| UrbanVault: 2,500 new seats (Baner Central ~1,300; Viman Nagar ~1,200). **Dated Nov 2025.** | https://www.dailyexcelsior.com/?p=2100155 ; https://www.constructionworld.in/policy-updates-and-economic-news/urbanvault-expands-pune-presence-with-2500-new-seats/81675 | 10 Nov 2025 | M |
| Smartworks: 164,000 sq ft addition; **₹25 cr is capital expenditure** for fit-outs and technology (single outlet) | https://www.sahi.com/news/smartworks-secures-164-000-sq-ft-in-pune-with-25-crore-strategic-investment-3785504-PE1_ | 8 Jul 2026 | M |
| SPPU: 64,822 engineering admissions, AY 2026-27 (one outlet; a second gives 53,973 at an earlier counselling stage; no official CET table found) | https://www.freepressjournal.in/pune/pune-leads-maharashtra-in-engineering-admissions-for-ay-2026-27-sppu-records-64822-admissions | 17 Sep 2026 | M |

These are large occupiers and operators. **They are not a census of startups**; the startup count is not estimated here [A].

### 2.4 Named Pune targets (`research/pune_targets.md`, Part 2)
SCOUT found 12 named companies with a URL, mostly established firms, not startups. **Localities were confirmed for very few; this README does not claim a locality for any company marked NOT FOUND.** Companies with locality NOT FOUND: Orange Health Labs (hiring City Sales Head, Aug 2026; https://jobs.generalcatalyst.com/companies/orange-health-labs/jobs/89388478-city-sales-head), Litmos (new office, Aug 2026; https://www.litmos.com/blog/articles/litmos-strengthens-global-technology-strategy-with-new-office-in-pune/), OpenGov (new office, Sep 2024; https://theprint.in/ani-press-releases/opengov-strengthens-its-india-presence-with-a-new-modern-office-in-pune/2256009), Tredence (delivery hub, Jul 2025; https://cxotoday.com/media-coverage/tredence-fuels-global-ai-innovation-with-new-delivery-hub-in-pune/), Beghou Consulting (office, Nov 2026; https://www.uniindia.com/prnewswire/beghou-expands-pune-office-strengthening-data-analytics-and-ai-capabilities-302935318/241585), NudgeBee (seed round, date NOT FOUND; https://startuptalky.com/news/nudgebee-raises-3-million-seed-round-led-by-kalaari-capital-to-transform-enterprise-cloud-operations-with-ai-agents/). Locality confirmed: NoBroker Interiors, Kharadi showroom, Oct 2026 (a showroom and a weak fit; https://www.outlookbusiness.com/spotlight/news-wire/nobroker-interiors-opens-second-pune-experience-centre-in-kharadi-plans-2-more-in-2027); Urban Vault, Baner (an operator, not a startup; https://www.constructionworld.in/latest-construction-news/real-estate-news/urban-vault-enters-pune-with-35000-sq.-ft.-flex-space-in-baner/71253). Several sector-by-area cells (for example SaaS in Hinjewadi, fintech in Hinjewadi, F&B offices) returned NOT FOUND. Confidence on all rows is M or L (L for Unbox Robotics, AffEx, Finastra, NudgeBee, Little Italy).

### 2.5 Sponsorship practice benchmarks (`research/benchmarks.md`, `research/plays.md`)
Advance payment is the norm at Amity UNIFEST '25 (https://www.amity.edu/unifest/sponsorship.asp [S]); a separate in-kind lane exists at SABRANG '25 (https://sabrang.jklu.edu.in/why-sponsor-us). Cold-outreach reply rates in public sources were undated vendor blogs and failed our 2024-26 rule, so they are not used as numbers. No public source gave payment timing, advance share or never-paid share; those come only from the questionnaire [SRC, n=2].

---

## 3. Assumptions table (fact vs assumption)

| # | Item | Value | Tag | Why / source |
|---|---|---|---|---|
| 1 | 2025 funnel | 180 prospects, 102 conversations, 46 proposals, 24 signed | [S] | Dataset, fictional |
| 2 | Stage rates | prospect to conversation 56.7%; conversation to proposal 45.1%; proposal to signed 52.2%; prospect to signed 13.3% | [S] | Dataset. Stages mix populations (brands vs opportunities); see section 10 |
| 3 | Median signed deal | ₹92,500 (mean ₹93,333; min ₹35,000; max ₹2,00,000) | [S] | Max is one personal-care brand (Beardo), an illustrative outlier |
| 4 | Median days | touch to conversation 1 days; conversation to proposal 11.1 days; proposal to signed 5 days; first touch to signed 16.1 days | [S] | Dataset |
| 5 | Floor target | ₹22,40,000 | [S] | 2025 committed total; a floor, not a cap |
| 6 | Stretch planning number | ₹28,00,000 | [A] | Owner-set, 25% above floor; rounded-up funnel gives the ₹28.7L stretch target |
| 7 | Sales window | 16 days | [A] | Owner-set |
| 8 | Funnel rates hold at 2025 levels | no uplift assumed in base or stretch | [A] | Keeps the base honest; the bets are what must move volume |
| 9 | Channel results | email 0 of 21 signed; LinkedIn 0 of 12; introductions 17 of 18; web inbound 7 of 7 | [S] | Dataset. Small counts; opportunity-level |
| 10 | F&B | median deal ₹97,500; 6 of 6 proposals signed; 75.7% of prospects reached a conversation | [S] | Dataset. 6 deals only |
| 11 | Survey reply rate | 20% to 30% (median 25%) | [SRC] | n=2 |
| 12 | Survey proposal to signed | 27.5% to 30% (median 28.75%) | [SRC] | Q12 / Q11, n=2 |
| 13 | Survey typical deal | ₹50,000 to ₹85,000 (median ₹67,500); biggest ₹3,00,000 to ₹6,00,000 | [SRC] | n=2 |
| 14 | Survey pitch to signed | 20 to 21 days | [SRC] | n=2 |
| 15 | Survey advance asked at signing | 25% to 50% (median 37.5%) | [SRC] | n=2 |
| 16 | Survey signed to cash | 30 to 40 days | [SRC] | n=2. **The dataset has no such field** |
| 17 | Survey never paid | 5% to 10% | [SRC] | n=2 |
| 18 | Survey share received before fest | 50% to 70% | [SRC] | n=2 |
| 19 | Survey qualitative | most demanded asset: stalls; top rejection reason: budget; best closers: seniors; best lead sources: alumni, past sponsors | [SRC] | n=2, both respondents |
| 20 | Advance is paid at signing | cash-in-window arithmetic in section 4.5 | [A] | Survey says what was *asked*, not what was *received* |
| 21 | Survey-rate gap | 466 prospects, 34 deals (2.59x 2025 volume) | [A] | Survey deal size and proposal-to-signed with 2025 upstream rates |
| 22 | Startup count in Pune | not estimated | [A] | Leasing is occupier demand, not a startup census |
| 23 | Bet test sizes and day marks | see section 6 | [A] | Chosen to fit the window |
| 24 | Signal thresholds | see section 6 | [A] | Anchored to [S] and [SRC] values shown beside each |
| 25 | Pune is Tier-1 | per assignment | [A] | Not independently verified |
| 26 | Bet ICE scores and deal split | section 5 | [A] | Judgement; deals sum to 25 (base) and 31 (stretch) |

---

## 4. Detailed calculations (reproducible from `model.py`)

Run `/opt/anaconda3/bin/python3 work/strategist/model.py` to regenerate `work/strategist/numbers.json` and `work/strategist/deck_diff.md` (deck figures checked against the model, 0 mismatches). The script also checks that the bet deal split sums to 25 and 31.

### 4.1 Method
Back-solve from the target to prospects, rounding **up at every stage**:

```
signed       = ceil(target / median deal)
proposals    = ceil(signed / proposal-to-signed rate)
conversations= ceil(proposals / conversation-to-proposal rate)
prospects    = ceil(conversations / prospect-to-conversation rate)
```
Rates are the unrounded 2025 ratios [S]: 102/180, 46/102, 24/46. Median deal is ₹92,500 [S].

### 4.2 Base case: back-solved from the ₹22,40,000 floor [S], target ₹23.1L
| Step | Calculation | Exact | Rounded up |
|---|---|---|---|
| Signed | ₹22,40,000 / ₹92,500 | 24.22 | 25 |
| Proposals | 25 / 52.2% | 47.92 | 48 |
| Conversations | 48 / 45.1% | 106.43 | 107 |
| Prospects | 107 / 56.7% | 188.82 | 189 |
| Committed | 25 x ₹92,500 | | ₹23,12,500 (₹23.1L) |

Tag: [S] rates and deal size, so the base case assumes **no improvement** over 2025 [A: that the same rates repeat].

### 4.3 Stretch case: back-solved from ₹28,00,000 [A], target ₹28.7L
| Step | Calculation | Exact | Rounded up |
|---|---|---|---|
| Signed | ₹28,00,000 / ₹92,500 | 30.27 | 31 |
| Proposals | 31 / 52.2% | 59.42 | 60 |
| Conversations | 60 / 45.1% | 133.04 | 134 |
| Prospects | 134 / 56.7% | 236.47 | 237 |
| Committed | 31 x ₹92,500 | | ₹28,67,500 (₹28.7L) |

Stretch needs 6 more signed deals than base, at the same rates. The planned split [A] is hiring +2, F&B +2, warm intros +1, web inbound +1 (section 5).

### 4.4 Survey-rate gap check [A]
Using the survey's median typical deal (₹67,500 [SRC]) and median proposal-to-signed (28.75% [SRC]) with the 2025 upstream rates [S], the same ₹22.4L floor needs:

| Step | Calculation | Exact | Rounded up |
|---|---|---|---|
| Signed | ₹22,40,000 / ₹67,500 | 33.19 | 34 |
| Proposals | 34 / 28.75% | 118.26 | 119 |
| Conversations | 119 / 45.1% | 263.87 | 264 |
| Prospects | 264 / 56.7% | 465.88 | 466 |

At the survey values, 34 deals x ₹67,500 = ₹22,95,000 (₹22.95L). That needs **466 prospects, about 2.59x the 2025 prospect volume of 180**. The gap is flagged, not hidden: if real Pune fest teams close smaller deals at lower rates than the (fictional) dataset shows, the same floor needs far more outreach. The survey is two respondents from one college, so this is a stress test, not a forecast.

### 4.5 Cash inside the 16-day window [A]
Cash in window = committed value x share paid in advance at signing. Survey advance asked: 25% / 37.5% / 50% (low / median / high) [SRC]. **Assumption: the advance is actually paid at signing.**

| Case | Low advance | Median advance | High advance |
|---|---|---|---|
| Floor ₹22.4L | ₹5,60,000 | ₹8,40,000 | ₹11,20,000 |
| Stretch ₹28.0L | ₹7,00,000 | ₹10,50,000 | ₹14,00,000 |

The stretch cash row, here and on slide 1, uses the ₹28.0L planning number, not the rounded-up ₹28.7L.

Full cash inside the window needs a 100% advance. Balance is expected 30 to 40 days after signing [SRC], i.e. after the window. Eventual cash on the floor after non-payment of 5% to 10% [SRC]: ₹20,16,000 to ₹21,28,000 [A]. **These are modelled, not observed; the dataset holds no cash data.** The 16 days can lock deals and advances, not full collection.

### 4.6 Timeline arithmetic [A, from [S] medians]
Median conversation to proposal (11.1 days) plus proposal to signed (5 days) = 16.1 days, so a conversation opened on day 0 is the latest that signs inside the window at median pace. Proposals must be out by day 11. Bet 3's 8-day pitching period means the last pitches sign around day 24.1 at the 2025 median (derived: 8 + 16.1), past day 16.

---

## 5. Prioritization framework and why the bets rank as they do

**Framework: ICE = Impact (₹ share) x Confidence (2025 evidence) x Ease (cost, fit in 16 days)**, each 1 to 5, maximum 125. The scores are judgement [A]. Hiring and web tie at 40; the tie goes to stretch ₹, meaning the base-to-stretch increase: hiring adds ₹1.85L, web adds ₹0.93L.

| Rank | Bet | I x C x E = ICE | Deals base to stretch | Committed base to stretch | Budget, owner, timeline | Verdict |
|---|---|---|---|---|---|---|
| 1 | Warm intros: past sponsors and alumni | 5x5x4 = 100 | 14 to 15 | ₹12.95L to ₹13.88L | Low: owner time; seniors; asks from day 0 | Double down |
| 2 | F&B and consumer brands: student sampling and stalls | 4x4x3 = 48 | 4 to 6 | ₹3.70L to ₹5.55L | Medium: stall packages; category lead; pitch from day 0 | Pilot |
| 3 | Startup hiring drives (Kharadi, Baner, Hinjewadi, Wakad) | 5x2x4 = 40 | 2 to 4 | ₹1.85L to ₹3.70L | Low cost; startup lead; 8 pitch days | Pilot |
| 4 | Web inbound packages: self-serve tiers on a landing page | 2x4x5 = 40 | 5 to 6 | ₹4.63L to ₹5.55L | Low: landing page; web volunteer; live by day 2 | Cap |
| 5 | REJECT: cold email and LinkedIn mass outreach | 1x1x4 = 4 | 0 | ₹0 | Would absorb budget and team hours; no owner | Reject |
| | **Total, 4 live bets** | | **25 to 31** | **₹23.1L to ₹28.7L** | each deal counted once | |

Contribution = deals x ₹92,500 median [S]; the deal split is a plan [A], not a forecast. Warm intros carry 56% of base deals, web inbound 20%, F&B 16%, hiring 8%.

**Why each rank**
1. **Warm intros:** introductions signed 17 of 18 [S]; alumni and past sponsors are the top survey lead source [SRC]. Owner hours go here first.
2. **F&B:** 75.7% reached a conversation, 6 of 6 proposals signed, median ₹97,500 [S]; stalls are the most demanded asset [SRC]. Only 6 deals, so a small sample.
3. **Hiring drives:** market evidence only [S] (Redbrick 0.4 mn sq ft, Wagholi; Accenture 3.45 lakh sq ft, Wakad; see the caveats in section 2.3). **The 2025 dataset has no SaaS, AI or fintech category**, hence confidence 2 of 5. Stays a pilot until proposals appear.
4. **Web inbound:** signed 7 of 7 [S], but volume is small. A landing page, no paid spend until enquiries arrive.
5. **Cold blasts (rejected):** email and LinkedIn signed 0 of 33 opportunities [S]; survey reply rate 20% to 30% [SRC]. This is opportunity-level and may reflect how the dataset was built, so it is evidence against blasts, not proof.

An F&B brand may arrive through an introduction; the deal is counted once.

**Sponsor selection (slide 1).** Criteria: student-reach motive, 2025 conversion proof, can sign inside 16 days.

| Segment | Motive | 2025 proof | Call |
|---|---|---|---|
| Past sponsors | renew reach | introductions 17 of 18 signed | Tier 1 |
| F&B brands | sampling | 6 of 6 proposals signed | Tier 1 |
| Hiring startups | interns | office news only | Tier 2 |
| Cold-list brands | no link | 0 of 33 cold signed | Reject |

---

## 6. Experiments and thresholds

### 6.1 Bet tests and kill switches [A: sizes and days chosen to fit the window]
| Bet | Risk | Test | Keep | Kill |
|---|---|---|---|---|
| 1 Warm intros | past sponsors slow to reply or decline renewal | 8 intros by day 6; reply rate at or above 30% | reply at or above 30% | under 8 intros by day 6, or reply under 20%: shift hours to F&B and web |
| 2 F&B | price pressure: survey typical deal ₹50k to ₹85k [SRC] | 3 F&B pitches; median deal at or above ₹90,000 (2025 F&B median ₹97,500 [S]) | median at or above ₹90k | median under ₹90k after 3 pitches: reprice stall packs |
| 3 Hiring drives | demand inferred from office news, no sponsor record | 5 intro meetings to 3 proposals by day 10; scale if close at or above 50% | close at or above 50% | under 3 proposals from 5 meetings by day 10: stop pitching |
| 4 Web inbound | low traffic; landing page goes unseen | 20 visits to 3 enquiries; no paid spend before that | 3 or more enquiries | under 3 enquiries from 20 visits: keep page, add no spend |
| 5 Cold blasts | rejected | not a primary channel | none | stop at day 14 if no signed deal; zero budget |

**Guardrails.** No proposals after day 11 (later ones go post-fest). No signing without an advance, because 5% to 10% of signed deals never pay [SRC]; cash before banners.

### 6.2 Five signals (read weekly; thresholds [A], anchors shown)
Intervals are **half-open** so no value falls in two bands (for example 30% reply rate is green, 21 days is red, exactly 30 days to cash is green, exactly 40 is red). The deck text has overlapping edges; the app uses these definitions.

| # | Signal | Metric | Green | Amber | Red | Anchor | Action when red |
|---|---|---|---|---|---|---|---|
| 1 | Reply rate | replies / brands pitched, by day 5 | >= 0.30 | 0.20 <= x < 0.30 | < 0.20 | SRC 20-30% | Drop the channel; move to introductions |
| 2 | Proposal->signed | signed / proposals | >= 0.50 | 0.30 <= x < 0.50 | < 0.30 | S 52.2%; SRC 27.5-30% | Reprice packages; tighten pitch |
| 3 | Cycle time | median days first pitch -> signed | <= 16 | 16 < x < 21 | >= 21 | S 16.1; SRC max 21 | Pull the sales window forward; escalate to seniors |
| 4 | Advance at signing | advance / deal value | >= 0.50 | 0.25 <= x < 0.50 | < 0.25 | SRC 25-50% | No signing without advance; cash before banners |
| 5 | Cash and non-payment | median days signed -> cash; % signed never paid | days <= 30 and never_paid <= 0.05 | otherwise (30 < days < 40 or 0.05 < never_paid <= 0.10) | days >= 40 or never_paid > 0.10 | SRC 30-40 days, 5-10% | Hold deliverables until advance lands |

Anchor tags: "S" = dataset, "SRC" = questionnaire (n=2). Signal 1 is checked on day 5. **Rule:** green = scale or keep going; amber = change the pitch, price or channel this week; red = stop or reprice. Amber or red opens a task with an owner and a due date (in the app, one click on the dashboard).

Signals 4 and 5 have **no 2025 data**. The app shows the survey range beside them and reads "no data yet" until cash is entered in the Payments tab.

### 6.3 Timeline (day 0 to 16)
- Days 0-2: first-touch all 189 base prospects, introductions and web inbound first.
- Day 5: reply-rate check by channel; drop red channels.
- Day 6: Bet 1 test, 8 warm introductions received.
- Day 7: weekly signal review 1; move hours to green.
- Days 8-10: Bet 3 pitching closes day 8; test 3 proposals from 5 meetings by day 10.
- Day 11: latest day for proposals to go out.
- Day 14: review 2; cold-outreach stop check.
- Day 16: close 25 (base) / 31 (stretch); invoice advances; balance due in 30 to 40 days [SRC].

---

## 7. Product

**Live link: https://sponsor-growth-center-ngrykusekkw3onnusk6bun.streamlit.app/** (Streamlit Community Cloud, data in Supabase Postgres, chatbot on the free Gemini API). It also runs locally (section 8). Free Streamlit hosting sleeps when idle; **the first visit can take 30 to 60 seconds to wake**, so open the link before presenting.

### 7.1 Features (Streamlit app in `app/`)
| Page | What it does |
|---|---|
| **Home (dashboard)** | Funnel (prospects, conversations, proposals, signed) with stage rates; median deal and median days; committed value against the 2025 floor (₹22.4L), base target (₹23.1L) and stretch target (₹28.7L), with the gap to base in median-size deals; breakdown by channel and by sector with best/worst called out; campaigns table; the five signals with green/amber/red status and an "Open task" button on amber/red. Cash shows "no data yet" until payments are entered. |
| **Campaigns and Tasks** | Create and edit campaigns; add, edit and delete tasks; edit an opportunity's stage and value; record advance/balance payments (received or never paid). All changes are written to the database and recomputed on the next view. |
| **Bets and Timeline** (page 3, added after QA bug B12) | (a) The **ranked bets** (four live, one rejected) with ICE score, base and stretch contribution, owner, KPI test, keep and kill rules and linked campaign status. (b) The **day 0 to 16 timeline** from `timeline.milestones`, with tiles for the sales window, latest proposal day (11) and latest day to open a conversation (0). (c) The **survey-rate gap card**: 466 prospects, 34 deals, ₹22.95L, 2.59x 2025 volume [A], against the live funnel. Figures are read from `numbers.json`. The bets are seeded as campaigns SC07 to SC11 (SC11, the rejected one, is closed), editable on Campaigns and Tasks. |
| **AI Analyst** | Chat with tool-grounded answers (below). Tasks proposed by the bot are created only after the user presses Confirm. |

**Data model note.** `sponsors` is a **live view** over `opportunity_latest` (brand facts sit in `sponsors_base`; deal columns such as `signed` and `confirmed_value_inr` are recomputed on every read). Deal facts therefore live in one place, so an edit changes both the dashboard and any chatbot query that touches `sponsors` (this fixed QA bug B2, where a copied column went stale). Moving a deal to `partner_confirmed` stamps its signing date as today.

**Optional access controls.** `APP_PASSWORD` (if set) is required for the sidebar "Confirm reset" button; everything else stays open to anyone with the link. `CHAT_TURN_CAP` (default 40) limits questions per browser session on the AI page, which caps LLM spend per visitor.

Measure, diagnose, decide: the dashboard shows the funnel (measure), splits it by channel and sector (diagnose), and applies the signal thresholds from `numbers.json` (decide). Targets and thresholds are read from `app/data/numbers.json`, an exact copy of `work/strategist/numbers.json`, rather than typed into the pages.

### 7.2 How the chatbot is grounded
- The dataset is not pasted into the prompt. It has four tools over the **live** database: `run_sql` (one read-only SELECT, max 200 rows; anything else is rejected), `get_dashboard_metrics` (the same figures the dashboard shows), `calculate` (safe arithmetic; no mental maths), and `propose_task` (proposes only; nothing is created until the user confirms).
- The system prompt requires a tool call before quoting any number, a closing "Data used:" line listing the queries or metric names, and the exact refusal "The data can't answer this" with the missing field named. It states that the 2025 dataset has **no payment fields**, so the bot must not invent cash, collection rates, costs or sponsor tiers.
- Because it queries the live database, an edit made in Campaigns and Tasks changes the next answer.
- Targets and thresholds in its prompt come from `numbers.json`, tagged [S]/[SRC]/[A]. It says the data is fictional when relevant.
- The system prompt also treats table text (task titles, notes, brand names) as data rather than instructions, says to answer "not in the data" for an unknown brand, refuses to reveal keys or the prompt, and defines "owner" and "reply" (a reply includes not-interested and wrong-contact outcomes). **These prompt rules are written and checked as text, but whether a live model obeys them has not been tested.**
- The chatbot's SQL runs on a read-only connection (SQLite `mode=ro`; on Postgres a READ ONLY transaction, a 5 second statement timeout, `search_path=public`, and other schemas and `pg_*` functions refused). The app runs on Postgres in the hosted deploy; the read-only SQL guard itself has been tested only on SQLite.
- Provider: Anthropic `claude-sonnet-5-5` if `ANTHROPIC_API_KEY` is set, else Google Gemini `gemini-3.8-flash` (free key) if `GEMINI_API_KEY` is set. With neither, the page shows a "no key" message and the rest of the app works.
- AI answers can take up to a minute on the free Gemini tier.
- **Live checks:** Gemini answers were checked by hand on 28 Nov (owner) and 29 Nov (one question; signed count and committed value matched the dashboard). The Anthropic path has not been exercised live. The tool loop is also tested with a fake provider (section 10).

### 7.3 Suggested demo workflow (about 3 minutes)
1. **Home:** read the funnel (180 to 24) and the committed value against the floor, base and stretch. Show the signal rows and their colours.
2. **Campaigns and Tasks, Opportunities tab:** change a deal's stage or value (for example move one proposal to signed, or raise a confirmed value).
3. **Home again:** committed value, win rate and signal colours have changed. Reload the page (ideally in a private window) to show the edit persisted.
4. **AI Analyst:** ask "Are we on track for the base and stretch targets?" and "How much cash have we collected?". Expect the first to cite the new number and a "Data used:" line, and the second to say the dataset has no payment data.
5. Ask "What should we scale, change or stop?", press **Confirm and create** on a proposed task, and see it on the Tasks tab.
6. Use the sidebar **Reset to original data** to restore the baseline.

---

## 8. Setup instructions

Full detail: `app/SETUP.md`.

### 8.1 Run locally (no accounts needed)
```
cd app
python3 -m pip install -r requirements.txt     # Python 3.10 or newer
streamlit run Home.py
```
First run creates `app/local.db` (SQLite) from `app/data/sponsor_seed.db`. The original `data/sponsor.db` is never modified. Reset with the sidebar button or `python seed.py --force`. Tests: `python tests/test_flow.py` (40 checks).

### 8.2 Environment variables (environment or Streamlit secrets; never commit)
| Name | Purpose |
|---|---|
| `DATABASE_URL` | Supabase Postgres connection (use the pooler URI). Unset means local SQLite |
| `ANTHROPIC_API_KEY` | Chatbot, model `claude-sonnet-5-5` (override with `ANTHROPIC_MODEL`) |
| `GEMINI_API_KEY` | Free fallback, model `gemini-3.8-flash` (override with `GEMINI_MODEL`) |
| `APP_PASSWORD` | Optional. If set, the sidebar "Confirm reset" button needs this password. Everything else stays open |
| `CHAT_TURN_CAP` | Optional, default 40. Maximum questions per browser session on the AI page |

Anthropic wins if both keys are set. `.gitignore` excludes `local.db`, `.env` and `.streamlit/secrets.toml`. No key is stored in the repository.

### 8.3 Deploy (owner steps)
1. Supabase: create a free project, copy the Session pooler connection string as `DATABASE_URL`.
2. GitHub: create a repository (this project's is `Harakhu1729/sponsor-growth-center`, public) and push the contents of `app/` as the repository root. Never commit keys.
3. share.streamlit.io: New app, pick the repository, main file `Home.py`, then add the secrets above (`APP_PASSWORD` is recommended so a visitor cannot reset the data).
4. First load seeds Postgres (about 20 seconds). Edit a deal, reload in a private window, confirm it persisted. Do not use local SQLite on Streamlit Cloud: it loses edits on restart.

### 8.4 Rebuild the numbers
```
/opt/anaconda3/bin/python3 work/strategist/model.py      # numbers.json + deck_diff.md
cp work/strategist/numbers.json app/data/numbers.json    # keep the app in sync
# README: edited by hand after the final deck; build_readme.py refuses to run without --overwrite
```

---

## 9. Tools and plans used

| Tool | Use |
|---|---|
| **Claude Code, multi-agent squad** | Eight role agents (CHIEF, ANALYST, SCOUT, STRATEGIST, BUILDER, DESIGNER, QA, WRITER) run as separate Claude Code sessions with file handoff cards. CHIEF's plan names Opus for STRATEGIST and DESIGNER; this README was written by WRITER on Sonnet. Per-agent model assignments beyond those are not recorded in the repository. The Claude plan tier was not recorded. A later pass that matched this README and the app to the final deck ran in Claude Code on Opus and Sonnet. |
| **Claude API (`claude-sonnet-5-5`)** | Optional runtime of the in-app analyst if `ANTHROPIC_API_KEY` is supplied. Not exercised live; the hosted app uses Gemini |
| **Google AI Studio (Gemini `gemini-3.8-flash`)** | Free fallback provider for the chatbot |
| **Streamlit, SQLAlchemy, pandas, Plotly, requests, psycopg2-binary** | App framework, database access, tables, charts, plain-HTTPS LLM calls (no SDK), Postgres driver |
| **SQLite (local) / Supabase Postgres (hosted)** | Persistence |
| **Streamlit Community Cloud** | Hosting for the live app |
| **Web search and fetch (SCOUT)** | Research in `research/`, 2024-26 sources only, no paywalls, no scraping |
| **Python (`work/analyst/facts.py`, `work/strategist/model.py`, `work/writer/build_readme.py`)** | All arithmetic; no hand calculations |

**Reused:** an earlier deck v1 as the content base; SCOUT's 27 Nov benchmark file folded into `research/benchmarks.md`; the sponsor dataset as cleaned by ANALYST. The final deck PDF was exported through headless Chrome (PDF metadata).
**Modified:** deck numbers made reproducible (`model.py`); SCOUT's wording fixes applied in this README; signal bands made half-open; bet order, scores and contributions updated to the final deck.
**Verified:** ANALYST wrote hand-check recipes for five key dataset figures (`work/analyst/CHECK_ME.md`; whether the owner ran them is not recorded); deck against `numbers.json` (`work/strategist/deck_diff.md`); app tests (section 10); every web claim located by SCOUT with a URL (confidence M or L for several, section 2). QA (a separate agent) ran 84 checks, found 15 bugs, and re-ran the suites after BUILDER's fixes (section 10.1). Checked by hand afterwards: the hosted deploy, Postgres persistence and live Gemini answers. Not verified: the Anthropic path, a full live red-team, primary Knight Frank / JLL / Accenture filings.

---

## 10. Testing and known limitations

### 10.1 Testing
- **QA pass (`work/qa/report.md`, `work/qa/bugs.md`, 28 Nov).** First pass: **84 automated checks, 71 pass and 13 fail, 0 number mismatches** between the deck, the app, this README and `numbers.json`. QA logged **15 bugs** (2 High, 5 Medium, 8 Low); **QA's re-test (work/qa/retest.md) found 12 fixed, 3 partial (B4 prompt rules unverified without a live LLM; B10 reply-rate definition; B13 Postgres hardening untested), 0 not fixed**. Examples: a failed chatbot SQL no longer leaves the database read-only (B1); `sponsors` is now a live view (B2); LLM timeouts show a plain message (B3); the calculator is size-capped (B5); signing date is stamped (B6); the page for bets, timeline and survey gap was added (B12); `APP_PASSWORD` and `CHAT_TURN_CAP` were added (B14).
- **Latest run (29 Nov, after matching the app to the final deck):** `app/tests/test_flow.py` **40 pass**; `app/tests/test_db_fallback.py` **26 pass, 0 fail**; `work/qa/test_qa.py` **53 pass, 0 fail**; `work/qa/test_bot.py` **31 pass, 0 fail**. The QA scripts use throwaway database copies.
- What the checks cover: dashboard figures against ANALYST's facts and an independent recompute from `inputs/sponsor_dataset.xlsx` (17 of 17 matched at first pass); editing a deal changes the KPIs, the five signals and the chatbot's SQL results; persistence across an engine restart; reset; the read-only SQL guard; `propose_task` writes nothing until Confirm; the tool loop with a fake provider; all pages render without exceptions (Streamlit AppTest); no key patterns in any repository file.
- `work/strategist/deck_diff.md`: funnel, rate, cash and channel figures match `model.py` with 0 mismatches. `app/data/numbers.json` is byte-identical to `work/strategist/numbers.json`.
- **NOT tested (stated plainly):**
  1. **A full live chatbot red-team.** Only hand spot checks were done; the planned 25-question set (unfamiliar questions, follow-ups, invented brand, cash wording, prompt injection) has **not been run**.
  2. **Postgres hardening.** Persistence was checked on the live app, but the Postgres READ ONLY transaction, timeout and schema restrictions are not separately tested, and Reset on the hosted database was not verified by the test pass.
  3. **The B4 prompt rules** (injection, unknown brand, owner and reply definitions) need a live LLM to confirm they work; they are checked here only as text in the prompt.
  4. Cold-start behaviour of the free hosting.

### 10.2 Known limitations (read these)
1. **Timing risk.** Median first touch to signed is 16.1 days [S], longer than the 16-day window [A]. At 2025 pace only conversations opened on day 0 sign by day 16, and proposals must be out by day 11. The base case therefore needs **front-loading** (touch all 189 prospects in the first days) or faster cycles than 2025; neither is evidenced. Bet 3's 8-day pitching period sits uneasily with this (last pitches sign near day 24.1 at median pace). The survey's 20 to 21 days pitch-to-signed range [SRC] is slower still.
2. **The dataset is fictional** (CampusFest 2025). Rates, deal sizes and channel results show patterns, not real market truth. One outlier (Beardo, ₹2,00,000) is labelled illustrative in the dataset.
3. **No cash data.** "Committed" is a reported commitment. Cash collected, collection rate, days to cash and never-paid share cannot be computed from the dataset. All cash figures here are survey ranges [SRC, n=2] or modelled [A], and the advance-paid-at-signing assumption is untested.
4. **Survey is n=2, one college (COEP Pune).** Ranges only; no significance claimed. Respondent numbers differ from the dataset (for example typical deal ₹67,500 vs ₹92,500), which drives the 2.59x gap in section 4.4.
5. **Leasing is not a startup census.** Pune office leasing shows occupier demand, not the number or budgets of startups. No startup count is claimed [A]. Most named companies are established firms; localities are NOT FOUND for most; Redbrick's location and the Accenture Wakad/Baner pair are unresolved; the SPPU admissions figure comes from one outlet with a conflicting earlier figure.
6. **Bet contributions and ICE scores are judgement [A].** Hiring drives rest on market data, not a 2025 conversion fact. The base split gives web inbound 5 deals and warm intros 14, against 7 and 17 signed in 2025. Whether the bets deliver the split is untested, which is what the section 6 tests measure.
7. **Funnel stages mix populations** (brands for prospects and conversations, opportunities for proposals and signed); 46 / 102 is therefore an approximate stage rate. Small cells (F&B 6 deals, web inbound 7 opportunities) carry wide uncertainty.
8. **Tax is not modelled.** TDS on sponsorship is commonly treated as an advertising contract (s.194C) and in-kind benefit under s.194R, but the sources found conflict on thresholds and section numbers, and the new Income-tax Act may have renumbered them; GST on sponsorship received is also unverified (`research/benchmarks.md`, confidence L to M). **TDS needs a CA check before anyone relies on it.**
9. **Product status.** Deployed (link above). Live LLM answers and Postgres persistence were checked by hand on 28 Nov; the free Gemini tier can be slow or briefly overloaded, so the app retries and switches between several Gemini models before showing a "busy, ask again" message. The app has no user login: anyone with the link can edit data and use the chatbot. Two light guards exist: `CHAT_TURN_CAP` (default 40 questions per browser session) limits API spend per visitor, and an optional `APP_PASSWORD` protects the reset button only. Share the link narrowly. Free hosting sleeps when idle (30 to 60 second wake).
10. **Mumbai leads on brand-HQ density**, and Pune's Tier-1 label is taken from the assignment, not verified. Pune fest sponsor prices found are modest, so large national-brand deals may be better pitched from or to Mumbai [A, untested].
11. **Reply-rate tile definition.** The app shows an overall reply rate of **43.3%** (61 of 141 unique brands pitched, computed live from the dataset [S]). A "reply" is any replied event, so it **includes not-interested and wrong-contact replies**, not only positive interest. QA's first pass quoted 39.7% under a different matching rule; both are green against the signal 1 band, so no status changes, but the figure depends on that definition.
12. **Cycle-time signal can drift.** When a deal is moved to `partner_confirmed` in the app, its signing date is stamped as today, but cycle days run from the brand's **2025 first touch**. Deals signed in the app therefore show long cycle times, and signal 3 (median days touch to signed) can drift upward as app-signed deals are added. Read signal 3 with that in mind until the baseline is reset.
