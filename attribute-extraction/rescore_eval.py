"""Blind re-scoring: how much of a published score survives a second reading?  (Eval check 1.)

    python rescore_eval.py sample                      # -> rescore_sample.jsonl (fixed seed)
    python rescore_eval.py run --model claude-opus-5   --limit_per_attr 2    # pilot
    python rescore_eval.py run --model claude-fable-5-2 --limit_per_attr 2
    python rescore_eval.py run --model claude-opus-5        # full
    python rescore_eval.py run --model claude-fable-5-2
    python rescore_eval.py report --out RESCORE_EVAL.md

DESIGN (each choice is there to make the number interpretable):

* Same protocol for every model. A re-scorer sees the attribute's own production
  rubric (prompts/<attr>.txt), the exact 3k-token window the statement was
  extracted from, the credited speaker and the statement. It is NOT shown the
  original score or explanation (blind).
* A test-retest baseline. Opus 5 produced the published scores; Opus 5 re-scoring
  under this protocol measures how much a score moves when the same model reads
  the same statement again in a different task framing. Fable-vs-original is only
  meaningful against that number: if Fable agrees with the original as well as
  Opus agrees with itself, the instrument is not model-specific.
* Selection, not just scoring. Each re-scorer also says whether the statement is
  ELIGIBLE for the attribute under the rubric. Extraction chooses what to score;
  a high score correlation over statements a second reader would not have
  scored at all would hide a validity problem.
* Stratified sample: per published attribute, equal thirds across the score
  range (so tails are represented), at most 2 statements per MP, fixed seed,
  written to disk so every model reads the identical items.

What this cannot tell you: whether either model is RIGHT. Two models can share a
blind spot. Only human labels close that gap.
"""
from __future__ import annotations

import collections
import json
import math
import os
import random
import statistics as st
import sys
import threading
from concurrent.futures import ThreadPoolExecutor

import fire

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "data"))

import build_v2_dataset as b                         # noqa: E402
import claude_cli                                     # noqa: E402
import extract_hansard as eh                          # noqa: E402
import hansard_prep                                   # noqa: E402

PUBLISHED = ("focus", "civility", "rigor", "specificity", "acuity", "calibration")
FILES = {"acuity": "acuity_scores_v3.jsonl", "calibration": "calibration_scores_v3.jsonl"}
MAIN = "hansard_scores_v3.jsonl"
SAMPLE = os.path.join(HERE, "rescore_sample.jsonl")
CORPUS = os.path.join(HERE, "..", "data", "corpus", "hansard_v2.json")
WINDOW_TOKENS = 3000

SCHEMA = {
    "type": "object",
    "properties": {
        "eligible": {"type": "boolean",
                     "description": "Would the rubric score THIS statement on this attribute at all?"},
        "score": {"type": "number", "minimum": 0, "maximum": 1},
        "explanation": {"type": "string"},
    },
    "required": ["eligible", "score", "explanation"],
}

INSTRUCTION = """

=== YOUR TASK (re-scoring one statement) ===
Above is the rubric for ONE attribute. Below is a Hansard excerpt and ONE statement
from it, with the MP it is credited to. Do not search the excerpt for other
statements.
1. eligible: would this rubric score this statement at all? (false if the rubric
   says statements like this are out of scope or ineligible)
2. score: score the statement 0.0-1.0 under the rubric, as if it were eligible.
   Use the full range the rubric describes; read the excerpt for context.
3. explanation: at most two sentences.
Return only the structured object."""


def _published_rows(attr):
    path = FILES.get(attr, MAIN)
    for line in open(os.path.join(HERE, path), encoding="utf-8"):
        rec = json.loads(line)
        for e in (rec.get("examples_by_attribute") or {}).get(attr, []):
            if isinstance(e.get("score"), (int, float)) and e.get("statement"):
                yield rec["window_id"], e


def sample(per_attr: int = 150, max_per_mp: int = 2, seed: int = 20261210):
    R = b.Roster()
    rng = random.Random(seed)
    out = []
    for attr in PUBLISHED:
        bands = collections.defaultdict(list)
        for wid, e in _published_rows(attr):
            mid = R.match(e.get("politician") or "")
            if not mid:
                continue
            s = e["score"]
            band = 0 if s < 1 / 3 else (1 if s < 2 / 3 else 2)
            bands[band].append((wid, mid, e))
        chosen, per_mp = [], collections.Counter()
        for band in (0, 1, 2):
            pool = bands[band][:]
            rng.shuffle(pool)
            want = per_attr // 3 + (1 if band < per_attr % 3 else 0)
            got = 0
            for wid, mid, e in pool:
                if got >= want:
                    break
                if per_mp[mid] >= max_per_mp:
                    continue
                per_mp[mid] += 1
                got += 1
                chosen.append({"id": f"{attr}:{len(chosen)}", "attribute": attr,
                               "window_id": wid, "politician_id": mid,
                               "politician": e["politician"], "statement": e["statement"],
                               "original_score": e["score"], "band": band})
        out += chosen
        print(f"{attr:12s} {len(chosen)} items "
              f"(bands {collections.Counter(c['band'] for c in chosen)})")
    with open(SAMPLE, "w", encoding="utf-8") as f:
        for r in out:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"-> {SAMPLE}")


def _window_texts(wids):
    days = sorted({w.split("#")[0] for w in wids})
    by_day = eh._load_by_day(CORPUS, days[0], days[-1])
    out = {}
    for d in days:
        if d not in by_day:
            continue
        for i, text in enumerate(eh._windows(hansard_prep.prep_day(by_day[d]), WINDOW_TOKENS)):
            w = f"{d}#{i}"
            if w in wids:
                out[w] = text
    return out


def _out_path(model):
    return os.path.join(HERE, f"rescore_{model}.jsonl")


def run(model: str, limit_per_attr: int = 0, workers: int = 2, timeout: int = 600):
    items = [json.loads(l) for l in open(SAMPLE, encoding="utf-8")]
    if limit_per_attr:
        seen = collections.Counter(); keep = []
        for it in items:
            if seen[it["attribute"]] < limit_per_attr:
                seen[it["attribute"]] += 1; keep.append(it)
        items = keep
    out = _out_path(model)
    done = set()
    if os.path.exists(out):
        done = {json.loads(l)["id"] for l in open(out, encoding="utf-8") if l.strip()}
    todo = [it for it in items if it["id"] not in done]
    print(f"{model}: {len(todo)} to do ({len(done)} done)", flush=True)
    if not todo:
        return
    texts = _window_texts({it["window_id"] for it in todo})
    rubrics = {a: open(os.path.join(HERE, "prompts", f"{a}.txt"), encoding="utf-8").read()
               for a in PUBLISHED}
    lock = threading.Lock()
    counts = collections.Counter()

    def work(it):
        ctx = texts.get(it["window_id"])
        if ctx is None:
            counts["no_window"] += 1
            return
        user = (f"=== HANSARD EXCERPT ({it['window_id']}) ===\n{ctx}\n\n"
                f"=== STATEMENT credited to {it['politician']} ===\n{it['statement']}")
        try:
            res = claude_cli.call_structured(rubrics[it["attribute"]], user, SCHEMA,
                                             model=model, instruction=INSTRUCTION,
                                             timeout=timeout, label=f"rescore-{model}")
        except Exception as exc:                       # noqa: BLE001 — keep the batch alive
            counts["error"] += 1
            print(f"  error {it['id']}: {exc}", flush=True)
            return
        row = {**it, "model": model, "eligible": res.get("eligible"),
               "score": res.get("score"), "explanation": res.get("explanation")}
        with lock:
            with open(out, "a", encoding="utf-8") as f:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
            counts["ok"] += 1
            if counts["ok"] % 25 == 0:
                print(f"  {counts['ok']}/{len(todo)}", flush=True)

    with ThreadPoolExecutor(max_workers=workers) as ex:
        list(ex.map(work, todo))
    print(f"{model}: {dict(counts)} -> {out}", flush=True)


def _pearson(x, y):
    if len(x) < 3:
        return float("nan")
    mx, my = st.mean(x), st.mean(y)
    den = math.sqrt(sum((a - mx) ** 2 for a in x) * sum((c - my) ** 2 for c in y))
    return sum((a - mx) * (c - my) for a, c in zip(x, y)) / den if den else float("nan")


def _spearman(x, y):
    def rk(v):
        o = sorted(range(len(v)), key=lambda i: v[i]); r = [0.0] * len(v); i = 0
        while i < len(o):
            j = i
            while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]:
                j += 1
            for k in range(i, j + 1):
                r[o[k]] = (i + j) / 2
            i = j + 1
        return r
    return _pearson(rk(x), rk(y))


def _boot_ci(x, y, fn, n=2000, seed=0):
    rng = random.Random(seed); idx = range(len(x)); vals = []
    for _ in range(n):
        s = [rng.choice(idx) for _ in idx]
        v = fn([x[i] for i in s], [y[i] for i in s])
        if not math.isnan(v):
            vals.append(v)
    if len(vals) < 20:
        return float("nan"), float("nan")
    vals.sort()
    return vals[int(0.025 * len(vals))], vals[int(0.975 * len(vals))]


def report(models: str = "claude-opus-5,claude-fable-5-2", out: str = "RESCORE_EVAL.md"):
    models = models.split(",") if isinstance(models, str) else list(models)
    rows = {m: {json.loads(l)["id"]: json.loads(l) for l in open(_out_path(m), encoding="utf-8")}
            for m in models if os.path.exists(_out_path(m))}
    L = ["# Blind re-scoring of published examples", "",
         "Protocol and caveats: see the docstring of `rescore_eval.py`. Scores 0-1; "
         "r with a 95% bootstrap CI. `orig` = the published (Opus 5 extraction) score.", ""]
    pairs = [(m, "orig") for m in rows] + (
        [(models[1], models[0])] if len(rows) >= 2 else [])
    L += ["| attribute | pair | n | Pearson r [95% CI] | Spearman | mean diff | MAE | eligible |",
          "|---|---|---|---|---|---|---|---|"]
    for attr in PUBLISHED:
        for a, c in pairs:
            ids = [i for i, r in rows[a].items() if r["attribute"] == attr
                   and (c == "orig" or i in rows[c])]
            if not ids:
                continue
            x = [rows[a][i]["score"] for i in ids]
            y = [rows[a][i]["original_score"] if c == "orig" else rows[c][i]["score"] for i in ids]
            r = _pearson(x, y); lo, hi = _boot_ci(x, y, _pearson)
            el = sum(1 for i in ids if rows[a][i]["eligible"]) / len(ids)
            L.append(f"| {attr} | {a} vs {c} | {len(ids)} | {r:.2f} [{lo:.2f}, {hi:.2f}] | "
                     f"{_spearman(x, y):.2f} | {st.mean(x) - st.mean(y):+.3f} | "
                     f"{st.mean(abs(p - q) for p, q in zip(x, y)):.3f} | {100 * el:.0f}% |")
    with open(os.path.join(HERE, out), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    fire.Fire({"sample": sample, "run": run, "report": report})
