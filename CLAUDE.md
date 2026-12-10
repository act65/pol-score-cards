# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

NZ Politician Scorecards — a data-driven platform that scores New Zealand politicians on D&D-style attributes. **Six are published** (Focus, Civility, Rigor, Specificity, Acuity, **Calibration**); Veracity, Divination and Forthrightness are withheld, Strength and Authenticity deferred to v4, Charisma retired — see `attributes.py`, which is the source of truth. **Every published attribute is scored from the text at extraction time**: the `search` tier is entirely withheld as of 2026-10-18, so no card shows a `prior_score`. See `README.md` for the attribute definitions and `design-decisions.md` for the rationale (e.g. all attributes are oriented so "higher = better").

## Architecture

The repo is **four loosely-coupled subprojects** that communicate via JSON/JSONL files on disk, not via imports. There is no top-level package, no shared dependency file (root `requirements.txt` is empty), and each piece is run independently from inside its own directory.

The intended data pipeline flows left-to-right, but stages are run manually and partially stubbed:

```
data/  ──scrape──▶  raw articles (JSON)  ──▶  attribute-extraction/  ──LLM──▶  scores/examples (JSONL)  ──▶  site/  (Flask display)
                                                                                                            game/  (Flask card game, currently fed by fake data)
```

### `data/` — scrapers
- `scrapers/` holds one module per source (`greens.py`, `national.py`, `rnz.py`, `hansard.py`, `parliament.py`, `labour.py`). Each is a standalone script run as `python scrapers/X.py <output_dir> <N>`.
- `scrapers/utils.py` and `pol_data_utils/utils.py` are two near-duplicate sets of scraping helpers (`get_soup`/`make_request`, text normalization). Be aware both exist.
- `scripts/scrape.py` is a (currently stubbed — `subprocess.Popen` commented out) orchestrator that runs the scrapers listed in its `scrapers` array.
- **Votes, bills & promises** (the evidence base for Strength/Authenticity — all deterministic, no LLM): `parse_divisions.py` recovers 984 party votes from the already-scraped Hansard corpus; `scrapers/bills.py` pulls bills, ballot bills and Amendment Papers from the public `bills.parliament.nz` JSON API; `strength_ledger.py` joins those three into one row per MP; `scrapers/manifestos.py` captures coalition agreements and party platforms (live + Wayback). See **`data/VOTES.md`** — it documents the party-vote caveat (NZ votes are cast per-party, so the signal is mostly party-level), why the Strength ledger writes no score, and the Hansard short-paragraph defect that corrupted early vote data.
- `pol_data_utils` is installable via `data/setup.py`, but the scrapers mostly use `scrapers/utils.py` directly.
- `data/README.md` tracks which sources are implemented (checkboxes).

### `attribute-extraction/` — LLM scoring
- `extract.py` (python-fire CLI) takes raw scraped articles and an attribute, sends each through Claude with the matching prompt, and writes JSONL results. **Uses the Anthropic SDK (`anthropic`, default model `claude-opus-4-8`) with structured outputs** — `messages.parse` against a Pydantic schema, so parsing is reliable. Importable functions: `extract_examples` (find+score statements in an article) and `score_statement` (score one isolated statement; used by the eval harness).
- `prompts/<attribute>.txt` — one prompt per attribute; the `attribute` arg must match a filename here. All nine prompts share one format: attribute definition + 0..1 scoring rubric (higher = better). The per-prompt output JSON is *not* specified there — the structured-output schema (`politician`, `statement`, `score`, `explanation`) handles format uniformly.
- `evaluate.py` — held-out eval harness; scores testset statements with Claude and reports MAE/RMSE/Pearson/binary-accuracy vs gold. Pure metric functions are unit-tested offline in `test_evaluate.py`. See `EVALUATION.md`.
- `testsets/*.jsonl` — evaluation sets. Scoring testsets (`civility_testset`, `veracity_testset`) are wired into `evaluate.py`; detection testsets (`evasion`, `integrity`) are a separate binary task, not yet wired.
- `extract_all.py` is a batch runner over (article file × attribute) pairs.
- The scoring metric convention is `S = 100 * positive / (positive + negative)`. `attribute-extraction/README.md` documents how trustworthy LLM scoring is per attribute (some need human verification).

### `site/` — public Flask website
- `app.py` serves politician cards, per-attribute detail/example pages, a `/party` page (one aggregated scorecard per party) and a `/data` dataset-overview page (size, per-party, per-politician, per-source stats + download placeholders).
- **`/party`** aggregates over the same featured MPs the grid shows. Each attribute is the plain mean of the party's MPs on it; the party's **overall** is the geometric mean of the six numbers printed on its own card (not the average of members' overalls), so the card can be checked against itself. The colour block is a dot plot — one dot per MP at that MP's own overall — which is what the per-party ridgeline on `/data` used to show. A party needs `MIN_PARTY_MPS` (3) featured MPs or it is named under the table instead of ranked: a one-MP "party" is one MP's card with a party name on it. Unverified and thin-coverage marks propagate to the aggregate — averaging a `prior_score` over a caucus does not resolve it.
- The **overall score** (the geometric mean the cards are ranked by) is printed as a badge in each card's banner. The card's outer border is a **fixed neutral** and carries no meaning: it encoded a five-tier rarity, then an overall-score colour ramp, and both duplicated a number the card already prints at the cost of the only other colour on a deliberately monochrome design. Nothing in `site/` should reintroduce a `rarity` concept.
- One data-access backend: `data_access_jsonl.py`, which loads all four JSONL files at import and indexes them by id and by (politician, attribute). A `data_access_sqlite.py` stub existed and was never finished; it was removed once the site went static, which moots it.
- **The site is published as static HTML**, not run as a server. `site/freeze.py` walks every route with Flask's test client and writes `site/_site/` (933 pages, ~240 MB, ~4s); `.github/workflows/pages.yml` builds that in CI and deploys it to GitHub Pages as an artifact, so **nothing generated is committed**. A route that 500s fails the build. Run it locally with `cd site && python freeze.py`, or `SITE_BASE=/pol-score-cards python freeze.py` to reproduce CI exactly. See `DEPLOY.md`.
  - Why: the Flask process holds the 54 MB example set in RAM — **187 MB RSS per worker**, two workers, against Render's 512 MB free tier, and it grows with every extraction pass.
  - Consequence for templates: a project page is served from `/<repo>/`, so **link with `url_for`, never a literal `href="/…"`** — the prefix arrives via `SCRIPT_NAME` and a literal link 404s.
  - `templates/_head.html` is the one `<head>` (title, description, canonical, Open Graph, favicon); a page sets `page_title` and `page_desc` before including it. `templates/_header.html` is the one nav.
  - The `.jsonl` files under `static/` are **build inputs** that no page fetches, so `freeze.py` keeps them out of the published tree; the copies offered on `/data` are published under `/download/`. `site/make_og.py` regenerates the share image and favicon.
- Display data lives in `static/`: `politicians.jsonl`, `attributes.jsonl`, `scores.jsonl`, `examples.jsonl`. The `/data` page reads a precomputed `static/dataset_stats.json` (regenerate with `python gen_data_stats.py`).
- MP portraits: `data/scrape_portraits.py` fetches Commons-licensed Wikipedia infobox photos into `static/img/portraits/orig/<id>.jpg`, then `data/stylize_portraits.py` face-frames (whole face centred, no chin clipped), cuts the background with rembg (U²-Net) to clean white, and renders a **pure-greyscale** stylization to `static/img/portraits/<id>.jpg` (the served image; originals kept so you can re-stylize without re-scraping; masks cached in `masks/`). `app.py` resolves portraits by convention (no `image` field needed in the dataset); cards fall back to an initials monogram.
  - Current default style **`lineart`** — an ML pencil-style line drawing (Informative Drawings, via `controlnet_aux` LineartDetector) that preserves likeness far better than tonal filters. Other styles: `lineart_coarse` (fewer/bolder ML lines), and the classical `posterize|vector|posterline|sketch|woodcut|wireframe|pencil|notan|ink`. Switch with `--style <name>`. `lineart` runs the model per-image (~2 min for 133 on CPU); the classical styles are ~15s.
  - The stylize pipeline runs in an **isolated venv** `data/.venv-portraits` (gitignored) — rembg/torch/controlnet_aux need numpy≥2 etc. which conflict with the repo's other tools, so they're kept out of the global env. Recreate with `python -m venv data/.venv-portraits && data/.venv-portraits/bin/pip install -r data/requirements-portraits.txt`, then run `data/.venv-portraits/bin/python stylize_portraits.py --style <style>`. Model weights (rembg u2net, lineart) download to `~/.u2net` / the HF cache on first run.
- Card design is the shared 5:7 minimal trading card in `shared/card.css` (fixed neutral outer border, pure-greyscale sketch portrait, no party tint); edit there and run `python shared/sync.py` to copy into `site/` and `game/`. The `--grade` custom property is still exposed for the game, which sets a per-card colour; the site leaves it alone.

### `game/` — Flask card game
- A 1-player (human vs AI) browser card game. `game_logic.py` is the pure, dependency-light engine; `app.py` is the Flask layer exposing `/api/start_game` and `/api/submit_round_actions`, with the UI in `templates/index.html` + `static/script.js`.
- `game_logic.py` is the core to read: dataclasses `GameConfig`, `Attributes`, `PoliticianCard`, `PlayerState`, `GameState`, and the `GameEngine`. Each attribute maps to a combat mechanic (e.g. Strength → HP & base damage, Rigor → attack multiplier, Veracity → defense multiplier, Divination → turn order). The full mapping is in `game/rules.md`.
- `politicians.jsonl` is the card deck; `generate_fake_data.py` produces fake cards for it. The game does not yet consume real scores from `site/`.
- **The engine implements the RETIRED v2.0 attribute set** (`strength`, `charisma`, `authenticity`) — charisma was cut at r=0.96 with Civility, the other two are deferred to v4. So the repo holds two different games: `site/templates/rules.html` (`/rules`) describes the published six and is canonical; `game/` is a frozen prototype. Do not rename the engine's fields in isolation — the port is engine + `rules.md` + a deck that is still fake data. See `game/README.md`.

## Common commands

Each app uses **relative paths** and must be run from its own directory.

```bash
# Public site (reads site/static/*.jsonl)
cd site && python app.py            # dev server, http://127.0.0.1:5000/

# ...but the site is PUBLISHED as static files, built by CI. Reproduce that:
cd site && python freeze.py                              # -> site/_site/ (933 pages, ~4s)
cd site && SITE_BASE=/pol-score-cards python freeze.py   # exactly as CI builds it
cd site/_site && python -m http.server 8000              # check the built output
cd site && python make_og.py        # regenerate the share image + favicon

# Card game
cd game && python app.py            # http://127.0.0.1:5000/

# Game tests (`pytest` from the root runs every suite — see pytest.ini)
cd game && pytest test_logic.py
cd game && pytest test_logic.py::test_name        # single test
cd game && python generate_fake_data.py           # regenerate the card deck

# LLM attribute extraction (run from attribute-extraction/ — prompts/testsets read relatively)
#
# BACKENDS — these are not interchangeable, and one of them costs money:
#   --backend claude_cli  runs `claude -p` against the user's SUBSCRIPTION. No
#                         API credits. This is the default for every real run.
#                         Throughput is the constraint: keep --workers at 1-2,
#                         because past ~2 concurrent CLI sessions the calls
#                         queue behind each other and a batch appears to hang.
#   --backend anthropic   uses the paid Anthropic API. Real dollars — the
#                         full-term dry run estimates ~$295. Do not use it
#                         without the user explicitly asking.
cd attribute-extraction
pip install -r requirements.txt && export ANTHROPIC_API_KEY=...
python extract.py extract_file ../data/data/<articles>.json specificity out.jsonl
python extract_all.py "../data/data/*.json" all ./out      # batch
python evaluate.py run all                                  # eval (writes eval_report.json)
python -m pytest test_evaluate.py                           # offline metric tests (no key)

# Label the evaluation pool (see attribute-extraction/label_testset.py)
# Only 5 columns are asked for: subject, civility, rigor, specificity, focus.
# The other four are scored from records or by search, so a by-eye label there
# would not evaluate how they actually work.
cd attribute-extraction && python label_testset.py guide                # rubrics
cd attribute-extraction && python label_testset.py export --split dev   # -> testsets/pool_v3.csv + _GUIDE.md
cd attribute-extraction && python label_testset.py import_csv --by <name>
cd attribute-extraction && python label_testset.py status

# Instrument audits — deterministic, no key; gate every prompt change on these
cd attribute-extraction && python attribute_overlap.py run --out ATTRIBUTE_OVERLAP.md
cd attribute-extraction && python check_quotes.py run --n 2000 --out QUOTE_AUDIT.md

# v3.0 extraction (spends quota). ALWAYS --dry_run first; ALWAYS pilot before full.
cd attribute-extraction
python extract_hansard.py --dry_run --since 2025-10-01 --until 2025-10   #  51 windows
python extract_hansard.py --dry_run                                      # 1127 windows (full term)
python overnight_run.py run --hours 10 --stage pilot      # 2025-10 only — start here
python overnight_run.py run --hours 10 --stage windows    # full term
python overnight_run.py run --hours 6  --stage questions  # Forthrightness over Q/A pairs
python overnight_run.py run --hours 10 --stage acuity      # Acuity, alone, own file
python overnight_run.py run --hours 10 --stage calibration # Calibration, alone, own file
python overnight_run.py status                            # progress, spends nothing

# `acuity` and `calibration` are each extracted ALONE and into their OWN file
# (acuity_scores_v3.jsonl, calibration_scores_v3.jsonl), and both facts are
# load-bearing. Resume reads window ids from --out, and
# hansard_scores_v3.jsonl already holds all 5,548 of them, so pointing an
# acuity run at the main scores file finds every window "already done" and
# extracts nothing while reporting success. Alone, because per-attribute yield
# falls 26-58% as the system prompt grows (fixed example budget per window,
# divided), so a bundled run measures a different instrument from the one the
# pilot validated. See pilot_acuity/README.md.

# The scheduler runs under systemd so a crash or reboot cannot silently lose a
# night (two were lost that way on 2026-09-04). Unit kept in the repo at
# attribute-extraction/nz-scorecards-nightly.service.
systemctl --user status nz-scorecards-nightly             # is tonight armed?
systemctl --user disable --now nz-scorecards-nightly      # stop scheduling

# nz-scorecards-away.service is the UNATTENDED variant (added 2026-10-02): the
# same rotation run continuously rather than 23:00-06:00, enabled so it comes
# back after a reboot, and Restart=on-failure so a fault does not end a
# multi-day run. Only one of away/nightly should be enabled at a time. Restore
# the normal schedule with:
#   systemctl --user disable --now nz-scorecards-away
#   systemctl --user enable  --now nz-scorecards-nightly
# Supervision is systemd's, deliberately: a shell watcher that polls
# `pgrep -f "extract_hansard.py ..."` matches its own command line and never
# exits, and systemd's cgroup also reaps the child `claude -p` workers that a
# hand-killed nohup run leaves spending quota under pid 1.

# A ceiling we put on OURSELVES so the night cannot take the whole rolling
# window — the real cap is readable from nowhere and is shared with daytime
# interactive sessions. Edit the dollars in quota_budget.json.
python quota_budget.py status        # spend per window vs cap; spends nothing
python quota_budget.py calibrate     # the real ceiling, measured from history

# Forthrightness is scored over question/answer PAIRS, not speech windows
python extract_questions.py run --dry_run --source oral      #   924 calls
python extract_questions.py run --dry_run --source written   # 7,097 calls — opt-in only

# Both v3.0 experiments, overnight, sequential, resumable (subscription only)
nohup python run_experiments.py run --hours 14 > experiments.log 2>&1 &
python run_experiments.py status          # progress; spends nothing

# Model bake-off — Opus 5 is the reference; can a cheaper model reproduce it?
python compare_models.py run --windows 3 --repeats 2 --workers 2 --backend claude_cli
python compare_models.py report --out MODEL_COMPARISON.md

# Resolver — searches for evidence to score veracity/divination (needs the CLI,
# which has WebSearch; the API backend has no browser). Also answers "is
# searching worth it?" by comparing against the model's unaided prior_score.
python resolve.py run --scores hansard_scores_v3.jsonl --limit 40
python resolve.py compare --out GUESS_VS_SEARCH.md

# Dataset stats / coverage (run from data/, no key needed)
cd data && python dataset_stats.py --out=DATASET_STATS.md       # per-source summary
cd data && python corpus_report.py --out=CORPUS_REPORT.md       # per-politician coverage (uses mps_roster.json)

# Votes, bills, promises (all deterministic, no LLM/API key — see data/VOTES.md)
cd data && python parse_divisions.py run              # Hansard corpus -> corpus/divisions.jsonl
cd data && python parse_divisions.py stats            # summary only, writes nothing
cd data/scrapers && python bills.py fetch             # -> ../corpus/bills.jsonl (~10 min)
cd data/scrapers && python bills.py fetch_proposed    # -> ../corpus/proposed_bills.jsonl (ballot bills)
cd data/scrapers && python bills.py fetch_amendments  # -> ../corpus/amendment_papers.jsonl
cd data && python strength_ledger.py run              # joins the 3 -> corpus/strength_ledger.jsonl
cd data && python parse_questions.py run              # oral Q/A pairs -> corpus/oral_questions.jsonl
cd data && python build_propositions.py run           # -> corpus/propositions.jsonl (Authenticity join key)
cd data/scrapers && python written_questions.py fetch # -> ../corpus/written_questions.jsonl (Forthrightness)
cd data/scrapers && python manifestos.py fetch        # -> ../corpus/manifestos.jsonl (promise side)
# Re-scrape Hansard with the fixed short-paragraph parser (~3-5 h, resumable):
cd data/scrapers && python rescrape_hansard_days.py run --out ../corpus/hansard_v2.json
# Tests: one command from the repo root covers every suite (see pytest.ini)
pytest                                 # data/tests + attribute-extraction/tests + site/tests + game
cd data && pytest tests                # or per subproject
cd attribute-extraction && pytest tests

# Scraping — unified driver (run from data/scrapers/); --since for the term window
cd data/scrapers && python sources.py scrape --source tpm --since 2023-10-06 --out ../data/tpm.json
# sources: greens national act top tpm labour nzfirst rnz newsroom spinoff parliament
#          (browser-path, need Playwright: labour nzfirst rnz parliament; Hansard via hansard.py)

# Full term backfill + publish (run on a VM with Playwright — see data/CLOUD_SCRAPING.md)
cd data && python scripts/backfill.py --out corpus              # all in-scope sources, 2023-10-06 → 2026-11-07
cd data && python publish_corpus.py --corpus corpus --repo you/nz-pol-statements --push   # → HuggingFace Dataset
```

CLI tools (`extract.py`, `extract_all.py`, `evaluate.py`, `dataset_stats.py`, `scripts/scrape.py`) use [python-fire](https://github.com/google/python-fire) or simple argv, so args map to function parameters. Note `extract.py`/`evaluate.py` expose subcommands (`extract_file`, `run`) — name the subcommand first.

## Notes
- **Repo layout**: tests live in `data/tests/`, `attribute-extraction/tests/` and `site/tests/`, each with a `conftest.py` that puts the sibling modules on the path (site's also sets `SCORECARD_DATA` to an absolute path, since `app.py` reads its dataset at import time) (the pipelines are run as scripts from their own directories, so they import each other by bare name). `pytest.ini` at the root runs everything.
- **`data/leadership.json` is hand-written**, not derived — a dated, sourced snapshot of who held a senior role (party leaders and deputies, the presiding officers, and every ministerial warrant on the 7 April 2026 list). It is a display facet only: `build_v2_dataset.py` joins it into `politicians.jsonl` as `leadership` (`leader`/`minister`), `role` and `portfolio`, and the site's "Role" filter reads those. An MP missing from it is a backbencher, not an error. It is a **snapshot**: roles that changed earlier in the term are recorded in `_changes_in_term` but NOT in `roles`, so a 2023 Labour minister counts as a backbencher. Update `_as_at` and the entries together; `data/tests/test_leadership.py` checks every id against the roster and that no minister sits outside the coalition.
- **`data/names.py` is the single implementation** of politician-name cleaning and roster lookup — honorifics, "Surname, Given" order, "on behalf of" delegation, accent/case folding, and a unique-only fuzzy match for Hansard's misspellings. Six modules used to carry near-copies and the differences between them were bugs. Import `RosterIndex`, `clean`, `norm` from it rather than writing another.
- No CI, linter config, or top-level pinned dependencies (each tool has its own needs). Dependencies by area: extraction — `anthropic`, `pydantic`, `fire` (`attribute-extraction/requirements.txt`); scrapers — `requests`, `beautifulsoup4`, `fire`; apps — `flask`; tests — `pytest`.
- Generated analysis docs: `attribute-extraction/EVALUATION.md` (eval methodology/results, including the open subject-attribution defect in Strength/Authenticity), `attribute-extraction/ATTRIBUTE_OVERLAP.md` + `QUOTE_AUDIT.md` (instrument audits, regenerate with `attribute_overlap.py` / `check_quotes.py`), `data/VOTES.md` (votes/bills evidence base and its caveats), `data/DATASET_STATS.md` (per-source dataset stats, regenerate with `dataset_stats.py`), `game/GAME_REVIEW.md` (rules/balance review).
- **v3.0 planning**: `ATTRIBUTES.md` is the **attribute contract** — one failure mode per attribute, the ownership ledger for moves that currently double-count, eligibility gates, and the decisions log. Where a prompt in `attribute-extraction/prompts/` disagrees with it, the prompt is a bug. `V3_PLAN.md` is the why, `V3_TODO.md` the ordered backlog.
- **`attribute-extraction/attributes.py` is the single source of truth** for the attribute set, its three tiers and its card-facing definitions. The extractor, `build_v2_dataset.py` and the icon map all read it — never re-list attributes by globbing `prompts/*.txt` (that is how Charisma survived in the site copy after it was cut). `tests/test_registry_consistency.py` fails if a copy drifts.
- **v3.0 attribute changes, implemented 2026-08-07:** **Charisma cut** (r=0.96 with Civility), replaced by **Focus** (is the statement about the policy, or the other team?). **Civility re-anchored** — 1.0 is the expected standard, 0.5 a genuine failure, so hard criticism of a *policy* now scores near 1.0; **every v2.0 civility score is therefore incomparable with v3.0**. **Veracity and Divination no longer score at extraction** — they emit a claim plus a `falsification_criterion`, `score=None`, and `prior_score` (the model's unaided guess). `resolve.py` searches for evidence and assigns the real score. A `None` score is a pending row, never a zero.
- **`prior_score` vs `score`** — the guess lives in a separate field on purpose. It exists so `resolve.py compare` can measure whether searching beats guessing, and keeping it out of `score` makes it structurally impossible for a guess to be published as a resolved answer. The resolver is never shown it.
- **`uncheckable` / `not_yet_due` produce no score, ever.** Absence of evidence is not evidence of falsity; mapping them to 0.0 would mark every hard-to-check claim as a lie.
- **Subject attribution applies to some attributes only.** Civility/Rigor/Specificity/Focus measure how the *speaker* is behaving, so an insult aimed at someone else is still the speaker's own — `attributes.normalise_subject()` forces `speaker` for those. Only Strength/Authenticity (and narrowly Veracity/Divination, when relaying) can be `other`.
- **Three tiers** (`attributes.py`): `text` (Civility, Rigor, Specificity, Focus, Acuity, Calibration — scored in speech windows), `record` (Forthrightness over Q/A pairs; Strength and Authenticity joined to `corpus/` records), `search` (Veracity, Divination — **both withheld**, so the tier publishes nothing). **Only the `text` tier is scored by the window extractor** — `extract_hansard.py` covers the 5 text + 2 search attributes, `extract_questions.py` covers Forthrightness. Acuity and Calibration are extracted by the same script but each in a run of its own, into `acuity_scores_v3.jsonl` and `calibration_scores_v3.jsonl`.
- **The published set is six** (`attributes.PUBLISHED`): Focus, Civility, Rigor, Specificity, Acuity, **Calibration**. **Veracity was WITHHELD on 2026-10-18 and Calibration released in its place**: Calibration passes all four gates on the full term (5,548 windows, 43,285 examples) — 137 MPs at a median 251 examples, shrink **0.92** (it *rose* from the pilot's 0.60 as n grew), spread 58, max pairwise r **0.47** (Rigor), bench gap −3.1. It correlates only **+0.13** with Specificity, which is the check that matters: a confidently-stated bogus figure still scores low. Veracity went because its card number was never measured — `prior_score`, the model's unaided guess, on 133 of 133 cards with **2.6% of claims resolved**, and ~$4,400 to finish. The 657 resolved claims are published as a House-level finding instead (64.5% true, **24.0% materially overstated**, 8.4% false) in `site/notes/veracity-what-657-checks-found.md`; that 24% is the argument for the swap, since overstatement is Calibration's subject. **The cards therefore no longer claim anything about an individual MP's truthfulness** — a deliberate narrowing. Calibration's scores live in `calibration_scores_v3.jsonl`, so `build_v2_dataset.py` takes THREE window files: `--scores hansard_scores_v3.jsonl,acuity_scores_v3.jsonl,calibration_scores_v3.jsonl` (and `--use_prior` is no longer passed — nothing published emits a guess). **Divination was WITHHELD on 2026-10-05 and Acuity released in its place**: with the whole queue resolved (1,884 verdicts, 100%) Divination's empirical-Bayes shrink is 0.03 — true between-MP sd 2.6 against sampling noise 13.5 — so it can measure the House (72.1% of checkable predictions came true) but not the MP. Acuity passes all four gates on the full term: 131 of 133 MPs, shrink 0.94, spread 61 pts, max pairwise r 0.33, true sd 13.9 against noise 3.4. Acuity's scores live in `acuity_scores_v3.jsonl` (one of the three files named above). **Forthrightness is WITHHELD** as of 2026-09-25 — still extracted, not on a card. Only the executive answers oral questions, so of the 31 MPs with a usable sample all 31 are government, and it reads as a government bonus on a 133-card grid. That is structural and survives fixing the Q/A pairing bug (see V3_TODO.md Phase D0). Divination took its place in September on 95% coverage and a bench gap of −1, and held it until the resolved data showed it could not rank MPs.
- **The whole `search` tier is withheld, so three code paths are now unreachable and were kept on purpose** (both attributes return in the next version, per the user's instruction on 2026-10-18): the resolver join in `build_v2_dataset._ingest`, the evidence/pending rendering in `site/templates/attribute_detail.html`, and the two site test modules `test_evidence_sources.py` / `test_pending_predictions.py`, which skip while the dataset has no search-tier rows. `attribute-extraction/tests/test_resolver_join.py` republishes veracity into `PUBLISHED_IDS` for its own duration so the stale-index regression stays covered, and `site/tests/test_published_set.py` asserts *why* the skips happen — a skip must never quietly mean the feature broke. **Do not delete any of it.**
- **`extract.py` enforces a hard quote gate**: any example whose statement is not verbatim in the source window, is ellipsis-spliced, or does not begin and end on a sentence boundary is dropped before it reaches disk. Run-level rejection stats print at the end of every run.
- v3.0 output goes to **new files** (`hansard_scores_v3.jsonl`, `forthrightness_scores_v3.jsonl`) — never append to the v2.0 scores, which used a different Civility scale and a retired attribute. `overnight_run.py` deliberately **does not publish**; the site is refreshed only after the evaluation pass.
- `voted.nz` is **not** a usable vote source: personal (conscience) votes only, no party votes, no API. Party votes come from Hansard (already scraped) — see `data/VOTES.md`.
- **`attribute-extraction/archive/`** holds superseded one-off scripts (the v1 bundler, the pre-systemd scheduler, the v2.0 publisher, two applied one-off repairs). Nothing imports them and no test covers them; they are kept because they document how the published output was produced. See its README before resurrecting one — two of them rebuild **retired v2.0 scores**, which are not comparable with what the site serves.
- **`data/pol_data_utils/utils.py` is the legacy scraping-helper pair** (`get_soup`, `format_raw`), imported by three scrapers (`rnz`, `national`, `parliament`). `data/scrapers/utils.py` is the current one (`make_request`, `format_text`, plus date helpers) and is where new code goes. They are NOT interchangeable — the text normalisers differ, so swapping one for the other changes scraped bytes. Consolidating them means re-scraping, so it is a deliberate job, not a tidy-up.
- **The dataset is HOSTED, not committed** (2026-10-18). `site/static/*.jsonl` and the `attribute-extraction/*_scores_v3.jsonl` files are gitignored build artifacts; they live in a public HuggingFace Dataset. `site/data_manifest.json` **is** committed and carries a sha256 per file, so `site/fetch_data.py` verifies what it downloads and CI fails rather than building a site from the wrong numbers. Get them with `cd site && python fetch_data.py`; publish a new set with `cd attribute-extraction && python publish_scores.py package --push`, **then commit the regenerated `data_manifest.json`** — that commit is what makes the new data live, because CI keys its cache on it. Why: across history `hansard_scores_v3.jsonl` was ~1,088 MB and `examples.jsonl` ~601 MB in a 624 MB `.git`, and `examples.jsonl` had hit 92 MB against GitHub's 100 MB hard push limit. See `DEPLOY.md`.
- `TODOs` (root) is the live backlog across all four subprojects.
- **The dataset covers the whole 54th Parliament** (extended 2026-11/12): Hansard to the House's last sitting day, **2026-09-23**, plus 7 earlier marathon days (Budget/urgency) that had silently failed to scrape. 213 days, **7,117 windows** in each of the three window files, 147,760 published examples. All six attributes still pass the gates on it (shrink 0.87–0.96; statement-level max r 0.63; most MPs moved ≤1 pt, median rank move 3). The extra sittings were scraped with `rescrape_hansard_days.py run --source <url list>` into `data/corpus/hansard_tail.jsonl`, then appended to `hansard_v2.json` (backup `hansard_v2.pre_tail_20261119.json.bak`). Weekday gaps are recesses, and a missing Wed/Thu after a huge Tuesday is urgency — Hansard files the whole extended sitting under its start date. `overnight_run.MAIN_ATTRS` pins the main pass to its original six attributes; without it a resume inherits Acuity and Calibration from the registry.
- The two Flask apps both default to port 5000 — run only one at a time, or change the port.
