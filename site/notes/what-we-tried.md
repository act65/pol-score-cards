---
title: Everything we tried to put on the card
date: 2026-12-10
summary: Six attributes are on the card. Fourteen other attempts were replaced, withheld, deferred, cut or never built. One table of all twenty, the number that decided each, and what the failures have in common.
tags: attributes, retrospective, withheld, statistics
draft: true
---

The 54th Parliament is over and the dataset is complete: **147,760 scored statements**
from **132 MPs**, every sitting day from 5 December 2023 to 23 September 2026. Six
attributes are on the card.

That is the survivor count. This note is the full list — every attribute we built,
piloted, argued about or only sketched — with the number that decided each one. Most of
them did not make it, and the reasons repeat.

## How an attribute gets on a card

Since September every candidate has had to pass four gates, written down before its pilot
ran:

- **Both benches.** It must cover government and opposition MPs.
- **Shrink above 0.5.** The cards blend each MP's own average with the House average.
  `shrink` is the share that is the MP. Below a half, the card is mostly everyone else.
- **Spread above 20 points** between the lowest and highest MP.
- **No correlation above 0.65** with an attribute already on the card. A second copy of
  Civility is not a second reading.

The older attributes predate the gates and were held to them afterwards.

## The table

"Text" means the model scores the words directly. "Record" means the model extracts
something and a record we hold — votes, bills, question-and-answer pairs — decides the
score. "Search" means the model writes down what would settle the claim, and a separate
resolver goes and looks.

| Attribute | The question | Scored from | Status | Deciding numbers | Why |
|---|---|---|---|---|---|
| **Focus** | Is this about the policy, or about the other team? | Text | **Published** | shrink 0.89; spread 61 pts; r = 0.63 with Civility against a 0.65 limit | Passes. The Civility correlation is the closest any published pair sits to the line. |
| **Civility** | Is the attack on the argument, or on the person? | Text | **Published** | shrink 0.84; spread 51 pts | Passes. Re-anchored in August, so no earlier Civility score is comparable. |
| **Rigor** | Does the conclusion follow from the premises? | Text | **Published** | shrink 0.87; spread 34 pts | Passes now. In the first version it correlated above 0.65 with six of the other eight. |
| **Specificity** | Is there checkable content in the statement? | Text | **Published** | shrink 0.88; spread 35 pts; fires on 40% of statements against a target of under 30% | Passes the gates. Misses its own firing-rate target, and still does. |
| **Acuity** | Does this speech engage with what was just said? | Text, extracted alone | **Published** | shrink 0.94; real differences 13.9 pts against noise of 3.4; max r 0.33 | Passes. Forthrightness's virtue, in an act every MP performs. |
| **Calibration** | Is the speaker as certain as this kind of claim allows? | Text, extracted alone | **Published** | shrink 0.92; median 251 statements per MP; max r 0.47; r = 0.13 with Specificity | Passes. A confident bogus figure still scores low. |
| Veracity, first version | Is the claim accurate? | Text | Replaced | r = 0.83 with Rigor; fired on 41% of statements | It scored how well-evidenced a claim *looked*. That is Rigor. |
| Veracity, resolved | Are the factual premises accurate? | Search | **Withheld** | 657 of 25,747 claims checked (2.6%); median 4 per MP; about $4,400 to check even 30 per MP | Too few checks per MP to rank anyone. The card showed the model's guess, so it came off. |
| Divination, first version | Is the prediction plausible? | Text | Replaced | every MP between 43 and 54; r = 0.72 with Rigor | Measured nothing, and what it did measure was Rigor. |
| Divination, resolved | Did the prediction come true? | Search | **Withheld** | every claim on file resolved (1,884 verdicts); shrink 0.03; real differences 2.6 pts against noise of 13.5 | A median of nine predictions per MP. The card would be 97% House average. |
| Forthrightness | Did the answer address the question? | Record: 11,016 oral Q/A pairs | **Withheld** | 31 of 133 MPs with a usable sample; all 31 in government | Only ministers answer questions. |
| Forthrightness, written questions | The same, over written answers | Record | Scraped, never scored | 180,939 questions from 62 MPs, all opposition | The answers are still ministers'. More data, same 31 people. |
| Scoring the question instead | Is this a real question? | — | Idea only | 120 MPs ask, median 67 questions | A government patsy and an opposition attack are different acts on one scale. |
| Charisma | Does the speaker build consensus? | Text | **Cut** | r = 0.96 with Civility | A second copy of Civility. |
| Strength, first version | Does the politician deliver? | Text | Replaced | 20 of 276 low scores described *someone else's* failure; opposition MPs hit 4.7% of the time, government 0.6% | Penalised MPs for pointing out a broken promise. |
| Strength, from the record | Did stated commitments become law? | Record: bills, ballot, amendment papers | **Deferred** | 64 of 121 scored MPs had no resolved bill; delivery rate took 4 distinct values across 29 ministers | An activity count wearing a delivery label. The promise side was never built. |
| Authenticity, first version | Do words match deeds? | Text | Replaced | 28 of 75 low scores (37%) were about someone else; opposition 9.8%, government 2.4% | Same defect as Strength, worse. |
| Authenticity, from the record | Does the stated position match the recorded vote? | Record: 4,122 party votes | **Deferred** | 88 of 212 propositions carry any individual MP's vote; party alone predicts a vote about 97% of the time | New Zealand votes by party. It would print the party's consistency on a member's card. |
| Charity | Does the speaker engage the strongest version of the other argument? | Text | **Rejected unpiloted** | $0 spent; a pilot was costed at about $83 | Strawmanning already belongs to Rigor, and engagement to Acuity. A third claimant is double-counting. |
| Election promises | Did the party do what it campaigned on? | Would be search, per party | **Not built** | 14 documents captured; three of the 2023 platforms came back under 4,000 characters | The original pitch. Needs manifestos and coalition agreements, not Hansard, and belongs to a party, not an MP. |

Every number above is in the repository: the decisions log in `ATTRIBUTES.md`, the pilot
write-ups under `attribute-extraction/`, `data/VOTES.md`, and the three earlier notes on
[Divination](divination-nine-predictions), [Forthrightness](forthrightness-only-measures-ministers)
and [Veracity](veracity-what-657-checks-found). Two caveats on dates. The shrink and spread
figures for Focus, Civility, Rigor and Specificity are from September, on the 5,548
windows scored by then, of 7,117 now. The Veracity and Divination counts are from October;
extending the term has since added about 4,300 unchecked claims and 630 unresolved
predictions to the queue.

## What the failures have in common

**The evidence belonged to something other than an MP.** This is the commonest cause and
it is not an instrument failure. Forthrightness works, and measures an office: ministers
of the last Labour government averaged 66, ministers of this one 67. Authenticity works,
and measures a party, because that is who casts the vote. Divination works, and measures
the House: 72.1% of checkable predictions came true, and that figure barely moved as the
sample nearly tripled. Each of these found something real. None of them found it about the
person whose name is on the card.

**Too few observations per MP, each one too noisy.** A prediction is right, wrong or half
right, so a single verdict has a standard deviation of 41 points. Nine of them cannot
separate two MPs who really differ by three. The first estimate was that we
would need 56 each for the error merely to equal the signal, and the complete data made
that worse. Veracity has the same shape with a median of four. The
attributes that survived are the ones where nearly every speech is evidence: Calibration
has 251 statements for the median MP.

**Anything that needed the world, scored from the text, turned into Rigor.** First-version
Veracity correlated 0.83 with Rigor, Divination 0.72, Forthrightness 0.73. Asked whether a
claim is true with nothing to check it against, the model scores how the argument reads.
Those were three copies of one judgement.

**Leaving the text is expensive.** A searched verdict cost about $1.24. A text-scored
statement cost about $0.15. That factor of eight is why Veracity's queue was never going
to clear.[^cost]

Put together, these select for a particular kind of attribute. All six on the card
measure **how** an MP speaks. None measures whether what they say is true, whether what
they predict happens, or whether they do what they said. Those were the questions the
project started with. We have House-level answers to two of them and no per-MP answer to
any.

## What we got wrong that was not about attributes

- **The first test sets were invented.** The Civility set was fourteen statements by
  fictional American politicians — "Senator Armstrong", "Governor Miller". The headline agreement of r = 0.88
  said nothing about New Zealand parliamentary speech.
- **The replacement is still unlabelled.** A pool of 120 real statements was drawn in
  August. It has 0 human labels. So there is still no measured accuracy for any number on
  the site. We can say the six are consistent, independent and well-sampled. We cannot yet
  say a person would agree with them.
- **The scraper silently dropped 37% of Hansard**, including short tally lines, which
  flipped the recorded result of some votes. The first full extraction ran on that corpus.
- **6% of quotes in the first version were not in the transcript.** A hard verbatim gate
  fixed it; the last three audits are 100%.
- **Veracity sat on 133 cards as a guess** for its whole time there.
- **The last four months were scored under slightly different prompts.** Focus and
  Veracity were tightened on 27 September. The 5,548 windows before that were not
  re-scored; the 1,569 added since were scored with the new wording. In those, Veracity
  proposes 2.7 claims a window instead of 4.6 and the other four propose more, though
  those months differ in other ways too. The median MP moved one point, but it is two instruments in one file, which is a thing we
  forbid ourselves elsewhere.

One more, found while writing this. The gate says no pair may correlate above 0.65, and we
check it statement by statement. But a card is built from per-MP averages. Recounted at
that level on the final data, Rigor and Specificity correlate 0.68, and among the 100 MPs
with at least 20 statements on every attribute, one underlying factor carries half the
variation across all six. The cards show six numbers. They are closer to three independent
readings.

## What we would do differently

**Do the arithmetic before the build.** For any candidate: how many observations will one
MP produce in a term, and how noisy is one? Divination's answer was nine, and 41 points.
A one-month pilot gives both numbers. We resolved 1,884 predictions to learn what a
division sum would have told us.

**Pick the unit first.** Ask who the evidence belongs to — an MP, a minister, a party, the
House — and build the page for that. A Cabinet scorecard for Forthrightness and a party
ledger for promises are better designs than a seventh number on a backbencher's card.

**Label before extracting.** A few hundred human-scored statements would have cost days,
not weeks, and would now underwrite every claim here. We kept choosing the next
extraction run instead.

**Pilot one attribute, alone, against gates fixed in advance.** This is the part that
worked. Acuity and Calibration each went from idea to card in under two weeks, and
Charity was rejected for nothing. Check the gates at the level the card is built from.

**Freeze the instrument for a term.** Improve prompts on a pilot month; do not change
them mid-run and keep the rows.

**Publish the House-level findings as findings.** Seven in ten predictions come true. A
quarter of checked claims are true but overstated. Ministers of both governments dodge at
the same rate. Those are the three most interesting things this project has learned, and
none of them is a score.

There are three years until the next election. The first things on the list for them are
the ones that never needed an LLM: the labels, the manifestos, and the unit.

[^cost]: Our [Veracity note](veracity-what-657-checks-found) says "$3.72 a verdict". That
    figure is the cost of one resolver *call*, and a call checks three claims, so a
    verdict is about $1.24. The $4,400 in that note is right, but it is the cost of
    finishing a sample capped at 30 claims per MP, not of clearing all 25,747. All dollar
    figures here are list-price equivalents; the work ran on a subscription.
