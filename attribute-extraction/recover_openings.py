"""Recover the member speech that hansard_prep.prep_day dropped (2026-12-10).

    python recover_openings.py run            # -> ../data/corpus/hansard_recovered_blocks.jsonl

`prep_day` misses the label `NAME (Party) (17:30) :` (two bracket groups), so a
speech that follows the presiding officer is swallowed by the procedural turn
and discarded: 16.7% of member speech overall, and over 20% for 36 MPs
(SEGMENTATION_COVERAGE.md). This writes exactly those turns, segmented by the
reference segmenter `hansard_prep.speaker_turns_strict`, as speaker blocks for
`extract_hansard.py --blocks_file ... --window_prefix r`.

A turn counts as dropped if the first 200 normalised characters of its text do
not appear in any prep_day block for that day: the same test as
attribution_check.coverage, so the two numbers agree.

What the recovered windows lack: the turn that came BEFORE each opening. That is
why Acuity, which scores engagement with the preceding turn, is not run on them.
"""
from __future__ import annotations

import collections
import json
import os
import sys

import fire

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "data"))

import build_v2_dataset as b                        # noqa: E402
import extract_hansard as eh                        # noqa: E402
import hansard_prep                                 # noqa: E402
from check_quotes import norm                       # noqa: E402

DEFAULT_OUT = os.path.join(HERE, "..", "data", "corpus", "hansard_recovered_blocks.jsonl")


def dropped_blocks(parts, R):
    """Member turns of one day that prep_day never sends to the model."""
    raw = "\n".join(p.get("content", "") for p in parts)
    kept = norm("\n".join(x["text"] for x in hansard_prep.prep_day(parts)))
    date = parts[0].get("date") if parts else None
    out = []
    for mid, label, text in hansard_prep.speaker_turns_strict(raw, R):
        if mid == "__proc__":
            continue
        n = norm(text)
        if len(n) < 80 or n[:200] in kept:
            continue
        body = hansard_prep._strip_proc_lines(text).strip()
        if len(body) > 80:
            out.append({"speaker": label, "date": date, "text": body, "mp_id": mid})
    return out


def run(corpus="../data/corpus/hansard_v2.json", out=DEFAULT_OUT, since="2023-10-06"):
    R = b.Roster()
    by_day = eh._load_by_day(corpus, since)
    n = 0
    per_mp = collections.Counter()
    with open(out, "w", encoding="utf-8") as f:
        for date, parts in by_day.items():
            for blk in dropped_blocks(parts, R):
                f.write(json.dumps(blk, ensure_ascii=False) + "\n")
                n += 1
                per_mp[blk["mp_id"]] += 1
    print(f"{n} recovered turns from {len(per_mp)} MPs -> {out}")


if __name__ == "__main__":
    fire.Fire({"run": run})
