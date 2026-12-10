# V4 ideas — working doc

Written 2026-12-10 as an outside review of the whole project, after the term
extension landed (7,117 windows per pass, 147,760 published examples, 132 MPs,
through 2026-09-23). Not public. The public companion is
`site/notes/what-we-tried.md` (draft).

**How to read the numbers.** A number with a file next to it is quoted from
that file. A number marked **[new]** was computed for this doc from files on
disk — nothing was extracted, resolved or sent to a model — and the method is
in the appendix. The [new] numbers have had one pair of eyes on them. Re-derive
any that a decision rests on.

Dollar figures are list-price equivalents from `usage_v3.jsonl`. The work ran on
the subscription, so the real constraint is throughput under the cap.

---

## 0. Six things I found that change the plan

These are where the project's own record looks weak or wrong to me. Each one
feeds a section below.

1. **"$3.72 a verdict" is a unit error; it is $1.24.** `resolve.py` sends three
   claims per call (`per_call=3`). The usage log for the veracity run
   (2026-10-05, 06, 10) shows 127 calls, $468, 381 verdicts: **$3.69 a call,
   $1.23 a verdict** [new]. `attribute-extraction/ATTRIBUTES.md` already says
   $1.24. The $4,400 is right, but it is the cost of finishing the 30-per-MP
   stratified sample (3,526 claims outstanding on 2026-10-06, per
   `overnight_run.py`), not of the 25,747 queue. Clearing the whole queue would
   be about $32k. The wrong figure is in root `ATTRIBUTES.md` (twice),
   `attributes.py` and the published Veracity note, whose sentence
   "the remaining queue is 25,747 claims — at $3.72 a verdict, about $4,400" does
   not multiply out. The decision it supported still stands. The note needs a
   correction.

2. **The independence gate is checked at the wrong level.** `max pairwise
   r < 0.65` is computed on co-scored *statements*. Cards are built from per-MP
   *means*. At the MP level on the final data [new]:

   | pair | MP-level r (n ≥ 5) | among MPs with n ≥ 50 on both |
   |---|---:|---:|
   | Rigor / Specificity | **0.68** | 0.68 |
   | Calibration / Rigor | 0.62–0.64 | **0.71** |
   | Focus / Rigor | 0.61–0.63 | **0.67** |
   | Calibration / Civility | 0.52–0.55 | **0.74** |
   | Civility / Focus | 0.49–0.53 | **0.67** |

   Rigor is still a hub. Among the 100 MPs with at least 20 statements on all
   six, the first principal component carries **50%** of the variance and the
   first three carry 86%. Six numbers, about three independent readings. The
   overall score is a geometric mean of the six, so it mostly ranks MPs on that
   one factor. Calibration was released on "max r 0.47 (Rigor)"; at the level
   that matters it is 0.62–0.71.

3. **The main file now holds two instruments.** `focus.txt` and `veracity.txt`
   were changed on 2026-09-27 (commit `1a75afe`), three days after the 5,548
   windows finished. Those windows were never re-scored. The 1,569 extension
   windows were scored under the new prompts [new]:

   | per window | first 5,548 | last 1,569 |
   |---|---:|---:|
   | veracity | 4.64 | 2.72 |
   | focus | 2.63 | 3.41 |
   | rigor | 2.39 | 3.44 |
   | specificity | 3.25 | 4.21 |
   | civility | 1.64 | 2.04 |
   | Focus mean | 0.70 | 0.75 |

   The period differs too (the election run-up plus seven marathon days), so this
   is not a clean before/after. But it is the crowding effect `pilot_abstain`
   measured, and it means the last four months of every card were scored by a
   different instrument from the first thirty. `pilot_v1/README.md` says of the
   same situation "must never be merged". The commit reports the median MP moved
   one point, so the damage is small. The rule was still broken, silently, and
   no row records which prompt scored it.

4. **Finishing Veracity as planned would probably have failed the shrink gate.**
   One verdict has sd 32.3 points. The between-MP sd, estimated from the 657
   verdicts, is about 6–8 points, and that estimate is very noisy [new]. At 30
   verdicts per MP that gives shrink of roughly 0.5–0.65. The $4,400 would have
   bought a card that is a third to a half House average. Section b has a
   design that halves the number needed.

5. **The model bake-off's bar cannot be met by the reference model.**
   `MODEL_COMPARISON.md` asks for statement overlap ≥ 0.6. `AB_PROMPT.md`
   measures the same-prompt, same-model floor at **0.38**. Opus 5 fails the bar
   against itself. Sonnet's 0.33 is at the floor, on three windows and sixteen
   shared statements. That experiment rules nothing in or out. Section c says
   what it should have measured.

6. **Reliability is established. Validity is not.** Split-half reliability of
   the per-MP scores (odd against even sitting days) is 0.88–0.94 on all six,
   and first half of the term against second half is 0.87–0.92 [new]. So the
   instrument measures *something stable about each MP*. Whether a person would
   call that thing "rigor" is unmeasured: `label_testset.py status` still reports
   0 of 120. Three pre-registered checks were also never run or never closed:
   the resolver's negation bias probe (no test exists), the Veracity/Rigor
   correlation (declared unmeasurable), and Specificity's firing rate (40%
   against a target of under 30%).

**Three files appeared in this directory while I was writing** and are not
mine: `ATTRIBUTION_AUDIT.md`, `SEGMENTATION_COVERAGE.md` and `rescore_eval.py`.
I read only their headers. Two of their numbers belong in this plan.
`SEGMENTATION_COVERAGE.md` reports that `prep_day` never sends **16.7% of member
speech** to the model, and that the share runs above 50% for some MPs. That is
a third silent Hansard loss after the two in `VOTES.md`, it is uneven across
MPs, and it should be understood before any stopping rule (c1) is built on top
of it. `ATTRIBUTION_AUDIT.md` reports 99.61% of quotes credited to the right
speaker overall but 6.4% wrong for one MP. And `rescore_eval.py` is a blind
re-scoring check with a same-model baseline, which is the right design for the
model question in c3 and a useful complement to, not a substitute for, the
human labels in d.

Smaller housekeeping: `site/static/dataset_stats.json` says 147,760 statements
but `windows_scored: 5548` and a date range ending 2026-05-28, and its resolver
block still describes 878 verdicts. `PROJECT_STATUS.md` and the root `README.md`
both still list Veracity and Divination as published.

---

## a. New attributes worth trying

A warning first. Finding 2 says the text tier is nearly saturated: three
dimensions are already spread over six numbers. A seventh text attribute scored
by the same model reading the same windows will most likely load on the same
first factor. So the bar for a new one should be higher than the four gates:

> **Gate 5 (proposed).** Regress the candidate's per-MP means on the six
> published ones. If R² exceeds 0.5, it is not a new reading.

and gate 4 should move to the MP level. With that, three candidates, in the
order I would try them.

### a1. Originality — is this the member's own speech, or the party's line?

**No LLM.** For each speech, measure how much of it recurs in same-party
colleagues' speeches in the same debate and week, and in the party's press
releases (2,976 already scraped). Score the share that is the member's own.
Direction matters: the member who said a line *first* originated it, so score
only repetition of text that already existed.

*Why it might pass.* Every MP speaks, so coverage is both benches by
construction. Every speech is an observation, so n is in the hundreds and shrink
will be high. It is computed from n-grams, so it cannot inherit the scoring
model's halo, which is the thing driving finding 2. It is the only candidate
here that is structurally independent of the other six.

*How it fails.* It measures role. Ministers read officials' text; government
backbenchers are handed lines; spokespeople write the lines others repeat. If
the bench × role table looks like Acuity's (government backbench 37, everyone
else 57–59, per `pilot_acuity/README.md`) then it is the same finding again and
probably correlates with Acuity above 0.65. It also fails if Hansard's editing
has already smoothed repeated phrasing.

*Cheapest kill.* One afternoon, $0. Compute it on `hansard_v2.json`, run the
five gates and the bench × role table. Note that exact repetition at the
statement level is rare: 1,449 of 147,760 published examples are exact
duplicates within an attribute (1.0%) [new]. So the signal, if there is one, is
at the phrase level, and a first pass should check whether phrase-level reuse
has any spread across MPs before anything else.

### a2. Trade-offs — does the member name a cost of their own position?

Text tier. Eligible: a statement advocating for or against a measure. Score
whether it acknowledges any cost, loser, risk or limit of the speaker's own
side. Not hedging (that is Calibration) and not engaging the opponent (that is
Acuity). A member can be flatly certain and still say "this will cost $2
billion and some regions lose out".

*Why it might pass.* Advocacy is most of what the House does, so density should
be closer to Calibration's (7.75 per window) than to Acuity's (1.75). Both
benches advocate. It is the closest text-tier proxy for the honesty the
withheld attributes were after, at text-tier cost.

*How it fails.* Two ways. It may be nearly constant: if 95% of advocacy names no
cost, the attribute is a rare-event count with Divination's variance problem.
Or it may be Calibration again, since naming a cost reads as tempering a claim.
Calibration already correlates 0.62–0.71 with Rigor at the MP level; a third
member of that cluster adds nothing.

*Cheapest kill.* The standard pilot: 260 windows of 2025-10, alone, own file.
About $80–115 on the pilot costs of Acuity and Calibration. Before running it,
do the arithmetic the Divination note says we should have done: from the first
50 windows, read off the per-window yield and the per-statement sd, and stop if
the implied per-MP n cannot reach shrink 0.5.

### a3. Sourcing — when the member makes a contested empirical claim, do they say where it comes from?

Reuses rows we already paid for. Calibration has classified 19,711
`contested_empirical` and 11,522 `forecast` statements (`attributes.py`). For
each, a yes/no: is a source named in the statement?

*Why it might pass.* The eligible set is already extracted, on both benches, at
hundreds per MP. It is a fixed-item classification, which is the one kind of
task where a cheaper model is not ruled out (section c). And it makes Veracity
cheaper later: a claim with a named source can be resolved against that source.

*How it fails.* Base rate. Of 276 resolved veracity claims, 18 named a source
(root `ATTRIBUTES.md`, 2026-10-02). At 6.5% the attribute is a rare-event rate,
and it will take a large n per MP to separate anyone. Also "named source" is
already one of Specificity's anchors.

*Cheapest kill.* A regex over the 31k rows for attribution phrases ("according
to", "Treasury", "Stats NZ", "the report"), $0. If the per-MP rate has no
spread beyond binomial noise, stop. If it has, validate the regex on 300 rows
with a model before believing it.

### Considered and not recommended

- **Scoring questions.** Already rejected in the Forthrightness note, correctly.
- **Charity.** Rejected on the ledger, correctly. The stated route back
  (take strawman out of Rigor, re-pilot Rigor) is worth doing for a different
  reason: Rigor is the hub in finding 2, and narrowing it is the most direct
  way to pull the cluster apart.
- **More text attributes generally.** See the warning above. The better use of
  the next pilot budget is narrowing Rigor, not adding a seventh.

---

## b. Bringing back the dropped ones

The failures share one cause more than any other: **the evidence belonged to a
different unit from the card.** So the main design move in v4 is not a better
instrument. It is three kinds of card.

| Card | Unit | What goes on it |
|---|---|---|
| MP card (exists) | the member | the text tier |
| **Cabinet card** | the office-holder | Forthrightness; portfolio delivery |
| **Party card** (page exists) | the party | promises kept; words against votes; veracity; predictions |

Everything below places an attribute on the card whose unit it matches.

### b1. Veracity

**Why it failed.** Not resolution quality: 97% of resolved claims returned a
usable verdict. It failed on cost times volume. 30,008 claims are now on disk
[new] (25,747 before the extension), a verdict costs $1.24, and ranking 132
people needs far more verdicts each than the median of four we have.

**How many are needed** [new]. One verdict has sd 32.3. If the true between-MP
sd is τ:

| | τ = 6 | τ = 8 |
|---|---:|---:|
| verdicts per MP for shrink 0.5 | 29 | 16 |
| for shrink 0.8 | 116 | 65 |
| same, using the guess as a control variate | 15 / 60 | 9 / 34 |

**Design 1: use the guess as a control variate, not as a score.** The prior
correlates 0.69 with the verdict on the 637 scored veracity claims [new]. That
was read as "not good enough to publish", which is right. But it is good enough
to cut variance. For each MP, estimate

    mean(prior over all their claims) + mean(verdict − prior over the checked sample)

The first term is free: every claim on disk already has a `prior_score`. The
second term corrects its bias using real checks. The variance per check falls
to 52% of the raw figure [new], so the same precision needs about half the
verdicts. This is prediction-powered inference, and it answers the objection in
the Veracity note directly: the guess's inability to tell true from unknowable
is a bias, and the checked sample measures and removes it. The published number
is then a measurement, with the guess doing no more than reducing noise.

At 60 per MP that is about 7,900 verdicts, 7,300 more than we have, roughly
$9,000 at today's cost. Too much. So combine it with:

**Design 2: test a cheaper resolver on the 657 fixed items.** The resolver's
input is a fixed claim plus a pre-registered criterion. There is no selection
step, so the overlap problem in the model bake-off does not arise. Re-resolve
150 of the 657 with a cheaper model and compare verdicts. The reference
(`resolve.py` defaults to `claude-opus-4-8`) costs $3.69 a call at 257 seconds
and 11,457 output tokens [new]. Cost of the test: about $60 if the cheaper
model is a third of the price. If verdict agreement is above 90%, the $9,000
becomes $3,000.

**Design 3: cap the resolver's work.** 11k output tokens per three claims is a
lot of reasoning. Many claims cite a Stats NZ or Treasury series. Give the
resolver a local evidence pack of the two dozen most-cited official series and
Budget tables, and let it search only when the pack does not settle the claim.
Unmeasured; measure the share of the 657 whose cited source is one of about 20
domains before building anything.

**Design 4: publish at party level now.** 617 scored verdicts map to a party
[new]. That is enough for the two large parties already (standard errors of
2.1–2.4 points) and not for the small ones (3–8). The existing sample is not
clean: the first 276 came from one month of seven, before `stratify()`. And the
raw party means differ by more than their errors [new], which is exactly the
kind of result that must not be published off a biased sample. So: draw a
party-stratified sample (even stride through the term, 250 per party), resolve
the roughly 1,000 missing, about $1,250, and publish Veracity on the party card
with its interval.

**Recommended:** 4 first, with 1 built in from the start. Run 2 alongside. Only
then decide whether the MP-level card is worth $3,000.

**Do not skip the negation probe.** `ATTRIBUTES.md` says "this should be a
test, not an intention". It is still an intention. Fifty negated claims, about
$60.

### b2. Divination (predictions)

**Why it failed.** n per MP, and nothing else. All 1,881 claims were resolved
and shrink went *down* (0.09 to 0.03). One verdict has sd 40–41 and the true
between-MP sd is 2.6, so shrink 0.5 needs about 235 scorable predictions per
MP. An MP produces about nine a term.

**What does not fix it.** Pooling terms: two terms doubles nine to eighteen.
Restricting to prolific MPs: the 40 best-covered reach shrink 0.38. A better
resolver: it was never the resolver.

**What the data can support** [new]:

| | n scored | mean | 1 se |
|---|---:|---:|---:|
| government | 689 | 72.4 | 1.5 |
| opposition | 479 | 71.7 | 1.8 |
| National | 540 | 70.3 | 1.8 |
| Labour | 347 | 69.7 | 2.2 |
| Green | 102 | 76.0 | 3.7 |
| ACT | 75 | 82.0 | 3.9 |
| NZ First | 74 | 77.7 | 4.0 |
| Te Pāti Māori | 30 | 80.0 | 6.2 |

Party level is *measurable* for the large parties. It also shows very little:
the two benches are 0.7 points apart and the two large parties 0.6. That is a
finding in the same family as "Labour ministers 66, National ministers 67", and
worth a line in a note. It is not a ranking, and a party card that shows six
numbers within noise of each other is not worth a slot.

**Recommended design: stop trying to rank anyone; make it a ledger and a House
series.**

1. **Re-resolve the 667 `not_yet_due` predictions on a schedule** (mid-2027,
   mid-2028). About $400 each pass at the $0.61 a verdict the divination runs
   averaged [new]. This is the cheapest new evidence in the project and it
   accrues by waiting.
2. **Resolve the 627 predictions the extension added** [new], about $380.
3. **Join Divination to Calibration.** Calibration has scored the confidence of
   11,522 forecasts. Divination knows which forecasts came true. The question
   "are the House's confident forecasts right more often than its hedged ones?"
   is a real calibration curve, it is House-level so n is not a problem, and it
   would validate Calibration against the world rather than against a rubric.
   Needs a text join between two files; $0 to find out how many rows match.
4. **Publish the ledger per MP as evidence** (already done) and never as a
   number.

### b3. Election promises

**Why it never happened.** It was the original pitch, it needs a different
dataset, and Hansard extraction absorbed every night of the term.

**The unit is the party, and for delivery, the government.** An opposition
party cannot deliver its manifesto. Score "kept" only where a lever existed:
coalition-agreement commitments for the governing parties. For everyone else,
record the promise and score nothing. That is the `not_applicable, never zero`
rule Strength already has.

**The dataset.**

- *Have:* both 2023 coalition agreements, cleanly (28k and 31k characters,
  roughly 110 bulleted commitments each [new, counted crudely]), plus
  National's plans incorporated by reference.
- *Have, thin:* 2023 platforms for National (3.6k chars), ACT (3.3k) and NZ
  First (650). The Green 2023 snapshot is stale by 637 days. Only Te Pāti Māori
  (185k) is usable. `VOTES.md` names the fix: add the manifesto PDF URLs to
  `REGISTRY`.
- ***Time-critical:* the 2026 manifestos and whatever agreement forms the next
  government.** Party sites are rewritten after an election and the Wayback
  nearest-snapshot can be years off, which is how the Green 2023 capture was
  lost. Capture every party's 2026 policy pages and PDFs this month, by hand if
  the scraper struggles. This is the one item in this document that gets worse
  with each week of delay.

**The pipeline.** Reuse the resolver contract, which is the best-designed thing
in the project.

1. Extract each commitment once: `{party, text, lever, criterion, resolve_by}`.
   `lever` is `legislate | fund | administer | target`. A few hundred items,
   under $50.
2. Resolve `legislate` commitments deterministically against `bills.jsonl`
   first. No LLM.
3. Resolve the rest by search, at fixed checkpoints (12, 24, 36 months), each
   with sources. `not_yet_due` is first-class, as now.
4. A human adjudicates every `partly` verdict. "Watered down" is a judgement,
   it is a few dozen items, and this is where a wrong call does most damage.

**The pilot that would kill it: do the 54th retrospectively.** The term is
complete and both agreements are on disk. Resolve roughly 220–300 commitments
for $300–400. If two people cannot agree on kept / partly / broken for a
sample of 50, the attribute needs a narrower definition before the 55th starts.
If they can, the output is a publishable note ("what the coalition agreements
promised and what happened") and a tested pipeline, three years early.

### b4. Strength

**Why it failed.** The ledger counted activity. 64 of 121 scored MPs had no
resolved bill; `delivery_rate` took four values across 29 ministers; delivery
alone scores government 0.91 against opposition 0.28. The half that would make
it a delivery measure, promises, was never built.

**Design.** Strength becomes a view of b3, not a separate instrument. Each
coalition commitment has a portfolio; each portfolio has had a minister at each
date. Strength for a minister is the share of their portfolio's due commitments
that were kept, with the denominator shown. It goes on the Cabinet card.

Two requirements. `data/leadership.json` is a snapshot as at April 2026 and
says so; this needs warrant start and end dates, or a mid-term reshuffle
credits the wrong person. And a portfolio with fewer than about five due
commitments shows the ledger and no number.

**Accept the consequence.** There is no Strength for a backbencher. Member's
bills are drawn by ballot: 53 in the 54th, 6 enacted. That is luck with a name
on it. The current ledger's ballot and amendment-paper counts can be shown as
plain facts on an MP's page. They should not be scored.

### b5. Authenticity

**Why it failed.** New Zealand votes by party. 88 of 212 propositions carry any
individual record, party alone predicts about 97% of votes, and the per-MP
signal lives in three named dissenters.

**Design 1, party card: words against votes across a change of government.**
Within one term the comparison is nearly trivial, because governing parties
vote for their own bills. The informative cases are the ones where a party's
incentive flipped: what it said about urgency, about a given tax, about a given
entitlement when it was in opposition, against how it votes in government, and
the reverse. That needs positions from the 53rd Parliament, which is one more
reason to scrape it. The join key (212 propositions) and the `positions`
extraction path already exist. Report against the 97% baseline, as `VOTES.md`
insists.

**Design 2, MP card: said-then against said-now.** Drop the vote. For each MP,
extract `{proposition, stance}` with dates and count reversals on the same
proposition that the member does not acknowledge. The unit is right. The risk
is Divination's: how many propositions does one MP address at two different
times? Count that from a 260-window `--attrs positions` pilot before anything
else. If the median is under about 20 pairs, it is dead for the same reason.

**My honest expectation:** Design 2 dies on n. Authenticity is a party-card
attribute in this country, and the cards should say so rather than keep trying.

### b6. Forthrightness (not asked for, but it is the cheapest win)

It already works and is already scored on 11,016 pairs. It needs the Q/A
pairing bug fixed (still open: neither `parse_questions.py` nor
`extract_questions.py` has a commit after 2026-09-17, a week before the bug was
found), the affected pairs re-scored (the whole stage cost $141), and a
page. The Cabinet card is mostly a site task.

---

## c. Efficiency

Where the money went, from `usage_v3.jsonl` since logging began on 2026-08-20
[new]:

| stage | calls | list cost | per call | mean seconds |
|---|---:|---:|---:|---:|
| window passes (main, Acuity, Calibration) | 21,369 | $8,502 | $0.40 | 74 |
| resolver | 778 | $1,727 | $2.22 | 257 |
| Forthrightness | 689 | $141 | $0.21 | 35 |
| **total** | | **$10,370** | | |

One term of the published instrument is roughly $8–9k: main pass $3–4k, Acuity
about $2.1k, Calibration about $2.7k at the measured per-call rates.

### c1. Stop when the MP is measured (biggest saving, about a third)

The window passes score every window. Most of that evidence is surplus for
prolific MPs: Calibration's median MP has 354 statements [new] where about 150
would do.

Per-statement sd and between-MP sd give the n needed for shrink 0.9 [new]:

| attribute | statement sd | true MP sd | n for shrink 0.9 | median n now |
|---|---:|---:|---:|---:|
| Acuity | 24.7 | 14.8 | 25 | 97 |
| Civility | 22.4 | 10.4 | 42 | 62 |
| Focus | 31.1 | 13.1 | 51 | 114 |
| Rigor | 18.2 | 7.2 | 58 | 109 |
| Specificity | 27.0 | 9.9 | 67 | 145 |
| Calibration | 27.4 | 6.8 | 146 | 354 |

Simulated on the real files: visit windows in random order, and skip a window
once every MP who would yield in it has reached the cap [new].

| pass | cap per MP | windows needed |
|---|---:|---:|
| Calibration | 150 | **51%** |
| Calibration | 100 | 37% |
| Acuity | 40 | **59%** |
| Acuity | 60 | 70% |
| main (any of its attributes) | 60 | 78% |
| main | 100 | 91% |

So roughly $1.3k off Calibration, $0.9k off Acuity and $0.7k off the main pass:
about a third of a term, for shrink 0.90 instead of 0.93–0.96.

Three conditions:

- **Random order.** The passes run in date order, which is why a paused file is
  "a period bias, not a sample" (`pilot_calibration/README.md`). A fixed-seed
  shuffle stratified by month, as `resolve.stratify()` already does, fixes that
  and makes every prefix publishable. Resume by `window_id` still works.
- **Decide from who speaks, not who yielded.** The simulation cheats: it knows
  which MPs each window yielded. The real rule must use the speakers present in
  the window, which `hansard_prep.py` knows before any call. That will save
  somewhat less than the table says.
- **It is safe because MPs are stable.** First half of the term against second
  half correlates 0.77–0.85 raw per attribute [new]. A random half of the
  windows gives nearly the same card.

The saving is small for the main pass because its binding constraint is the
quiet MP, and no stopping rule helps with them. For those, build windows around
their speeches first.

### c2. Stop re-typing the quote (output is the cost)

Commit `657ed68` established that the rubric is cached and the cost is output.
What the output consists of, in characters per example [new]:

| pass | verbatim quote | explanation | other fields |
|---|---:|---:|---:|
| main | 236 (41%) | 187 | 149 |
| Acuity | 316 (32%) | 452 | 235 |
| Calibration | 187 (26%) | 390 | 153 |

Two changes:

- **Number the sentences in the window and have the model return sentence
  ranges.** The quote is then verbatim by construction, the quote gate cannot
  fail, and a quarter to two-fifths of output disappears. It also removes the
  failure the gate exists to catch, instead of catching it.
- **Cap the explanation.** Calibration's averages 390 characters, more than
  twice the main pass's. A 200-character cap takes another quarter off.

Both change what the model emits, so both need the A/B harness (`ab_prompt.py`,
10 windows, same-prompt floor 0.38) before adoption. About $10 a test. Latency
tracks output too, and latency is what the subscription cap actually meters.

### c3. Two-stage designs: what the 33% does and does not rule out

It rules out nothing (finding 5). The useful distinction is between *selection*
and *fixed-item* work.

- **Selection** (which statements to score) is noisy even for Opus against
  itself: Jaccard 0.38. Scores on shared statements agree at r = 0.96. So the
  per-MP mean is a mean over a random sample of an MP's statements, and what
  matters is whether a cheaper model's *per-MP means* match. Nobody has
  measured that. The right bake-off: one attribute, the 260 pilot windows,
  Sonnet against Opus, compared at the MP level, with an Opus-against-Opus
  repeat as the ceiling. About $100 for the Opus repeat plus the Sonnet run.
  Pre-register MP-level r ≥ 0.9 of the ceiling. Note that through the CLI
  Sonnet took 372 seconds a window against Opus 5's 149
  (`MODEL_COMPARISON.md`), so on the subscription it may be cheaper in dollars
  and worse in the thing that binds.
- **Fixed-item** work has no selection step, so a cheaper model can be tested
  directly against existing Opus output: resolver verdicts (b1), Sourcing (a3),
  subject attribution, promise-lever classification (b3).
- **Triage** is the third option and the easiest. 26% of Acuity windows yield
  nothing [new], and Acuity's first gate is structural: no preceding
  substantive turn by another member. Most of those windows can be skipped by a
  rule over speaker turns, with no model at all. Calibration and the main pass
  have almost no empty windows (1% and 0%), so triage does nothing for them.

### c4. Things that will not help

- **Bigger windows.** Settled: 14k halves recall and reads from the front.
- **Deduplicating talking points.** 1.0% of published examples are exact
  repeats [new]. Near-duplicates are unmeasured, but there is no large saving
  here. (Clustering *veracity claims* by the statistic they cite is a separate
  question and worth a look: the same Stats NZ figure is asserted many times.)
- **Bundling Acuity and Calibration into one pass.** Yield falls 26–58%
  (`pilot_abstain`). There is now surplus to spend, so this is less absurd than
  it was, but it changes selection, and c1 gets the same saving without touching
  the instrument.

### c5. Veracity specifically

In order of expected saving: the control variate (half the verdicts, b1 design
1); a cheaper resolver validated on the 657 (b1 design 2); party-level targets
(about 1,000 verdicts instead of 7,000); an evidence pack. Raising `per_call`
above three is free to try and should be measured against verdict agreement on
the same items.

---

## d. What to do differently next term

### Is the missing gold set the biggest gap?

Yes, but the 120-item pool would not close it. Split across five label columns
it gives a few dozen items per attribute, and a correlation on 30 items has a
confidence interval about ±0.3 wide. Three things would close it, cheapest
first:

1. **Convergent validity, about two hours of other people's time.** Ask five
   people who watch the House to name, blind, the ten most and ten least civil
   MPs, and the same for "engages with the argument". Compare with the cards.
   If the cards put a consensus bottom-ten MP in the top half, we learn more
   than from any statement-level r.
2. **300 statements, stratified by the model's own score decile** so the
   extremes are represented, labelled on the four older text attributes plus
   Acuity and Calibration. Two annotators on 60. That is perhaps 12–15 hours of
   your time and a few of someone else's. It needs a human; an agent labelling
   it is the model marking its own work.
3. **The 53rd Parliament as a bias check** (`V3_TODO.md` B2). A Labour
   government and a National opposition, same instrument. This needs no labels
   and is the only test of political neutrality available. A 1,500-window
   random sample, main pass only, is about $700 and enough to compare benches.

The honest position until then: reliability 0.88–0.94, validity unknown.

### Process

- **Power arithmetic before any build.** Per-observation sd and observations
  per MP per term, from the first 50 pilot windows. Divination's answer was
  available in August.
- **Freeze the instrument per term, and stamp every row.** Add a `prompt_sha`
  to each window record so a file that mixes instruments (finding 3) is
  detectable by a test rather than by a reviewer. Decide now whether to
  re-score the 5,548 older windows for Focus or to record the mix in the
  methodology. I would record it: the effect is one point at the median.
- **Gates at the MP level, for every attribute, with the bench × role table.**
  The new attributes were gated on "bench gap small" (−1, −3.1). The old four
  were never held to it. On the final data government MPs sit **16.5 points
  below** opposition MPs on Focus and **12.4 below** on Specificity [new]. That
  may be a finding, as Acuity's backbench gap was. It is the opposite sign from
  the structural bias `ATTRIBUTES.md` predicted for Specificity, and nobody has
  decomposed it.
- **Narrow Rigor.** It is the hub again at the MP level. Taking strawman out,
  as the Charity decision suggested, is the first thing to try.
- **Reconsider the overall score.** A geometric mean over six numbers with one
  dominant factor ranks MPs on that factor. Either say so on `/about` or weight
  by independent contribution.
- **Close or delete pre-registered targets.** Specificity under 30%, the
  negation probe, Veracity/Rigor. An unmet target that stays in the contract
  teaches everyone to ignore the contract.
- **Regenerate docs from data.** `dataset_stats.json`, `PROJECT_STATUS.md` and
  the README disagree with the registry today.
- **Do not depend on a wedged process noticing itself.** Four days were lost in
  October and two nights in September. systemd fixed the second. A daily
  "rows written in the last 24 h" check would have caught the first.

### Data

- **Q/A pairing bug:** still open. It is a parsing fix and a $141 re-score. It
  blocks the Cabinet card.
- **Hansard short-paragraph and 8-section defects:** fixed, but both were found
  by accident, the first when a declared vote total disagreed with a parsed one.
  Make that class of check routine: characters per sitting day against a
  rolling median, sections per day, declared totals against parsed. The first
  full extraction ran on a corpus missing 37% of the text and nothing flagged
  it.
- **Scrape as the term goes, monthly.** Seven marathon days failed to render
  and were recovered only in December. A monthly top-up finds those while the
  page still exists and spreads extraction across 36 months of quota instead of
  four.
- **Roster.** Still a term-open Wikipedia snapshot with churn patched by hand.
  Give every membership a start and end date; the ministerial warrants in b4
  need the same.

### The order things were built in

What happened: site, then extraction, then more attributes, then audits, then
(not yet) evaluation. Each audit, when it finally ran, invalidated published
numbers.

What I would do for the 55th:

1. Decide the unit and the card for each candidate.
2. Power arithmetic on a pilot month.
3. Human labels and the convergent check.
4. Gates, at the MP level.
5. Only then a full run, in random window order, monthly.
6. The site last. It is the cheapest part to change.

---

## e. Ranked shortlist

| # | What | Why first | Rough cost |
|---|---|---|---|
| **1** | **Capture the 2026 manifestos and the new government's agreement, now. Then build the promise ledger and resolve the 54th's coalition agreements as the pilot.** | The capture is the only time-critical item here. The retrospective is the original pitch, on a complete term, with the best-designed component we have. | Capture: a day, $0. Extraction under $50. Resolving 220–300 commitments: $300–400. Human adjudication of the `partly` verdicts: a day. |
| **2** | **Validity: the blind press-gallery ranking, 300 labelled statements, and a 1,500-window sample of the 53rd as a bias check.** | Every claim the site makes rests on this and none of it exists. It also decides whether the next three items are worth doing. | 12–15 h of your labelling time plus a second annotator on 60. 53rd scrape 12–18 h wall clock; sample extraction about $700. |
| **3** | **Fix the instrument's known faults before the 55th is scored:** MP-level gates plus gate 5, narrow Rigor, `prompt_sha` on every row, random window order with per-MP stopping, sentence-range quoting. | Each is cheap now and expensive after a term is scored under the old design. The stopping rule alone is about a third of a term's cost. | Mostly engineering. Rigor re-pilot about $100; two A/B tests about $10 each; correct the $3.72 in two files and one note. |
| **4** | **Party and Cabinet cards.** Fix the Q/A pairing bug and ship Forthrightness for ministers. Put Veracity on the party card from a party-stratified sample with the control-variate estimator. Test a cheaper resolver on the 657. Build the negation probe. | Brings two withheld attributes back on the unit where they work, for about a quarter of what finishing MP-level Veracity was going to cost. | Forthrightness re-score about $150. About 1,000 verdicts, $1,250. Resolver model test $60. Negation probe $60. |
| **5** | **Cheap pilots, in this order: Originality ($0), the Divination × Calibration join ($0), Sourcing by regex ($0), Trade-offs ($80–115). Re-resolve `not_yet_due` predictions in mid-2027.** | Three of the four cost nothing and each could be killed in an afternoon. The Divination join is the only route to validating Calibration against the world. | $80–115 for the one LLM pilot. About $400 per re-resolve pass, plus $380 for the extension's 627 predictions. |

Total LLM spend for all five, at list price: roughly **$3,500–4,000**, against
$10,370 logged between 20 August and 10 December.

What is deliberately not on the list: per-MP Veracity (decide after 4), per-MP
Divination (dead on n), per-MP Authenticity (probably dead on n; check with a
count), any seventh text attribute before Rigor is narrowed, and the game.

---

## Appendix — how the [new] numbers were computed

All from files on disk on 2026-12-10, with short throwaway scripts that were
not saved. None called a model.

- **Per-MP gates, MP-level correlations, PCA, split-half reliability, bench
  gaps, statement sd.** `site_data_v3_term/examples.jsonl` (147,760 rows),
  grouped by `politician_id` and `attribute`, with `bias_adjust.adjust_scores`
  for the shrunk means and `_attr_prior` for the between-MP variance.
  Correlations are Pearson on per-MP means, raw and shrunk, at minimum n of 5,
  20 and 50. PCA on the correlation matrix of raw means for the 100 MPs with
  n ≥ 20 on all six. Split-half by sitting-day parity and by date, MPs with
  n ≥ 10 in each half, Spearman-Brown corrected. Government is National, ACT
  and NZ First, from `politicians.jsonl`. The gates recomputed this way differ
  a little from the documented ones (Calibration spread 41 here against 58
  documented), because of the minimum-n rule and the larger dataset. I have
  quoted the documented figures in the public note.
- **Costs.** `usage_v3.jsonl`, summed by `label` and by day. Veracity cost per
  verdict: resolver calls on 2026-10-05, 06 and 10 (127 calls, $468), against
  381 veracity verdicts resolved after the 276 that existed on 2026-10-02.
  Divination cost per verdict: the rest of the resolver log over the rest of
  the logged verdicts, so it includes the 276 early veracity claims and is
  approximate.
- **Prompt mix.** `hansard_scores_v3.jsonl`, first 5,548 lines against the last
  1,569, examples per window by attribute. Prompt dates from `git log` on
  `prompts/focus.txt` and `prompts/veracity.txt`.
- **Veracity and Divination variance, prior correlation, party means.**
  `resolved_v3.jsonl`, rows with a `resolved_score`. Between-MP variance by the
  same method of moments as `bias_adjust`, at minimum n of 3, 5 and 8; the
  estimates range from 5.9 to 8.0 for Veracity and 3.4 to 6.1 for Divination,
  which is the honest width. Party from `data/mps_roster.json` by name; 20
  veracity and 7 divination verdicts did not map.
- **Stopping-rule simulation.** Each score file's window records, shuffled with
  a fixed seed. A window is "needed" if it is empty or if any MP with an
  example in it is under the cap. Optimistic, as c1 says.
- **Output composition.** Mean character length of `statement`, `explanation`
  and all other fields per example, per score file. Characters, not tokens, and
  excluding JSON structure.
- **Coalition commitments.** A count of bullet characters in the two agreement
  texts in `data/corpus/manifestos.jsonl` (111 and 112). Crude.
