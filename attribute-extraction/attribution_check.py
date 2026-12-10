"""Is each scored quote credited to the MP who actually said it?  (Eval check 3.)

Deterministic, no LLM. For every example in the window score files, find the
speaker turn(s) on that sitting day whose text contains the quote (same
normalisation as check_quotes.py), resolve those speakers to roster ids, and
compare with the MP the extractor credited.

    python attribution_check.py run --out ATTRIBUTION_AUDIT.md

Outcomes per example:
  match       the quote occurs in a turn by the credited MP
  mismatch    it occurs only in turns by OTHER MPs  -> the card is wrong
  ambiguous   it occurs in turns by several speakers including the credited one
  unlocated   not found in any member turn (procedural/chair text, or a quote
              that crosses a turn boundary) -- reported, not judged
  unresolved  the credited name does not resolve to a roster MP

Ground truth is NOT hansard_prep.prep_day. Its tag regex misses plain
mixed-case labels ("Chlöe Swarbrick : ..."), which Hansard uses for many
non-ministers, so it folds those lines into the previous speaker's turn -- the
first version of this check trusted it and reported an 18% "mismatch" that was
the parser's, not the model's. `speaker_turns` below re-segments the RAW day
text, accepting any label line whose name resolves to a roster MP (or is a
presiding officer), so the check no longer shares the parser's blind spot.

`coverage` measures the other consequence of that parser defect: member
speech that prep_day drops because it lands inside a procedural turn.
"""
from __future__ import annotations

import collections
import json
import os
import random
import sys

import re

import fire

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "data"))

import attributes                                   # noqa: E402
import build_v2_dataset as b                        # noqa: E402
import extract_hansard as eh                        # noqa: E402
import hansard_prep                                 # noqa: E402
from check_quotes import norm                       # noqa: E402

FILES = ("hansard_scores_v3.jsonl", "acuity_scores_v3.jsonl",
         "calibration_scores_v3.jsonl")
PUBLISHED = {a.lower() for a in attributes.PUBLISHED_IDS} if hasattr(
    attributes, "PUBLISHED_IDS") else None


from hansard_prep import speaker_turns_strict as speaker_turns  # noqa: E402  (the reference segmenter)


def _published():
    ids = getattr(attributes, "PUBLISHED_IDS", None)
    if ids:
        return {str(x).lower() for x in ids}
    return {str(getattr(a, "id", a)).lower() for a in attributes.PUBLISHED}


def run(corpus="../data/corpus/hansard_v2.json", out="ATTRIBUTION_AUDIT.md",
        since="2023-10-06", examples_per_bucket=8, seed=0):
    pub = _published()
    R = b.Roster()
    by_day = eh._load_by_day(corpus, since)
    turns = {}                                       # date -> [(mp_id, label, normtext)]
    for date, parts in by_day.items():
        raw = "\n".join(p.get("content", "") for p in parts)
        turns[date] = [(mid, label, norm(t)) for mid, label, t in speaker_turns(raw, R)
                       if mid != "__proc__"]

    counts = collections.defaultdict(collections.Counter)   # attr -> outcome -> n
    per_mp = collections.defaultdict(collections.Counter)   # credited mp -> outcome
    samples = collections.defaultdict(list)
    seen = set()
    for fname in FILES:
        for line in open(os.path.join(HERE, fname), encoding="utf-8"):
            rec = json.loads(line)
            date = rec.get("date") or rec["window_id"].split("#")[0]
            day = turns.get(date)
            for attr, exs in (rec.get("examples_by_attribute") or {}).items():
                if attr not in pub:
                    continue
                for e in exs:
                    if not isinstance(e.get("score"), (int, float)):
                        continue
                    stmt = (e.get("statement") or "").strip()
                    key = (attr, date, stmt, e.get("politician"))
                    if not stmt or key in seen:
                        continue
                    seen.add(key)
                    credited = R.match(e.get("politician") or "")
                    if credited is None:
                        outcome, who = "unresolved", []
                    elif not day:
                        outcome, who = "unlocated", []
                    else:
                        n = norm(stmt)
                        who = [(mid, raw) for mid, raw, txt in day if n in txt]
                        ids = {mid for mid, _ in who}
                        if not who:
                            outcome = "unlocated"
                        elif ids == {credited}:
                            outcome = "match"
                        elif credited in ids:
                            outcome = "ambiguous"
                        else:
                            outcome = "mismatch"
                    counts[attr][outcome] += 1
                    if credited:
                        per_mp[credited][outcome] += 1
                    if outcome in ("mismatch", "unlocated", "ambiguous"):
                        samples[outcome].append((attr, date, e.get("politician"),
                                                 sorted({r for _, r in who}), stmt))

    rng = random.Random(seed)
    order = ["match", "mismatch", "ambiguous", "unlocated", "unresolved"]
    lines = ["# Attribution audit — is each quote credited to whoever said it?", "",
             "Deterministic check over every published example in the three window "
             "files (no LLM). See `attribution_check.py` for definitions and the "
             "one limitation (shared speaker segmentation).", "",
             "| attribute | n | " + " | ".join(order) + " |",
             "|---|---|" + "---|" * len(order)]
    tot = collections.Counter()
    for attr in sorted(counts):
        c = counts[attr]; n = sum(c.values()); tot.update(c)
        lines.append(f"| {attr} | {n:,} | " + " | ".join(
            f"{100 * c[o] / n:.2f}%" for o in order) + " |")
    n = sum(tot.values())
    lines.append(f"| **all** | **{n:,}** | " + " | ".join(
        f"**{100 * tot[o] / n:.2f}%**" for o in order) + " |")

    lines += ["", "## MPs with the most mismatched quotes", "",
              "| credited MP | examples | mismatch | rate |", "|---|---|---|---|"]
    worst = sorted(per_mp.items(), key=lambda kv: -kv[1]["mismatch"])[:15]
    for mid, c in worst:
        m = sum(c.values())
        if c["mismatch"]:
            lines.append(f"| {mid} | {m} | {c['mismatch']} | {100 * c['mismatch'] / m:.1f}% |")

    for o in ("mismatch", "ambiguous", "unlocated"):
        pool = samples[o]
        if not pool:
            continue
        lines += ["", f"## Sample: {o} ({len(pool):,} total)", ""]
        for attr, date, pol, who, stmt in rng.sample(pool, min(examples_per_bucket, len(pool))):
            lines.append(f"- **{attr}**, {date}, credited to *{pol}*; found in turns by "
                         f"{', '.join(who) or '—'}: \"{stmt[:220]}\"")
    with open(os.path.join(HERE, out), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines[:16]))
    print(f"\nwrote {out}")


def coverage(corpus="../data/corpus/hansard_v2.json", since="2023-10-06",
             out="SEGMENTATION_COVERAGE.md"):
    """How much of each MP's speech never reaches the extractor?

    Ground-truth turns from `speaker_turns`; a turn counts as covered if its
    text (normalised) appears inside some prep_day block. Uncovered member
    speech was dropped by prep_day, almost always because a mixed-case label
    was missed and the text was swallowed by a procedural turn."""
    R = b.Roster()
    by_day = eh._load_by_day(corpus, since)
    tot = collections.Counter(); lost = collections.Counter()
    for date, parts in by_day.items():
        raw = "\n".join(p.get("content", "") for p in parts)
        blocks = norm("\n".join(x["text"] for x in hansard_prep.prep_day(parts)))
        for mid, _label, t in speaker_turns(raw, R):
            if mid == "__proc__":
                continue
            n = norm(t)
            if len(n) < 80:
                continue
            probe = n[: min(len(n), 200)]
            tot[mid] += len(n)
            if probe not in blocks:
                lost[mid] += len(n)
    T, L = sum(tot.values()), sum(lost.values())
    rows = sorted(tot, key=lambda m: -lost[m] / tot[m])
    lines = ["# Segmentation coverage — member speech prep_day never sends to the model", "",
             f"Overall: {100 * L / T:.1f}% of member speech characters dropped "
             f"({L:,} of {T:,}) across {len(by_day)} sitting days.", "",
             "| MP | speech chars | dropped | share dropped |", "|---|---|---|---|"]
    for m in rows[:25]:
        lines.append(f"| {m} | {tot[m]:,} | {lost[m]:,} | {100 * lost[m] / tot[m]:.1f}% |")
    shares = sorted(100 * lost[m] / tot[m] for m in tot)
    lines += ["", f"Per-MP share dropped: median {shares[len(shares) // 2]:.1f}%, "
              f"MPs over 20%: {sum(1 for x in shares if x > 20)} of {len(shares)}"]
    with open(os.path.join(HERE, out), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines[:12])); print(lines[-1])


if __name__ == "__main__":
    fire.Fire({"run": run, "coverage": coverage})
