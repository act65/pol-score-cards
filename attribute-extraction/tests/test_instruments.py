"""One file, one instrument (2026-12-10).

hansard_scores_v3.jsonl once held two prompt versions without anyone noticing:
the Focus/Veracity prompts changed on 2026-09-27, after 5,548 windows, and the
term extension shifted Focus and Civility by ~4 points. These tests pin the
reconstruction of the original instrument and the guard that stops a mix.
"""
import hashlib
import json
import os

import pytest

import extract
import extract_hansard as eh
import hansard_prep
import overnight_run as o

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REG = json.load(open(os.path.join(HERE, "instruments.json")))
MAIN6 = o.MAIN_ATTRS.split(",")


def _psha(attrs, pdir=None):
    if pdir:
        pdir = os.path.join(HERE, pdir)
    return hashlib.sha256(extract.build_combined_system(sorted(attrs), pdir).encode()).hexdigest()[:16]


def test_main_v30_is_reproduced_byte_for_byte():
    # Hashes measured from a checkout of f701d8f, the commit that ran the
    # first 5,548 main windows.
    assert _psha(MAIN6, o.MAIN_PROMPTS) == "74fd8b53e91d08fe"
    assert extract.schema_sha(MAIN6) == "a0ddc0aa273106c4"


def test_registry_matches_the_code():
    for name, inst in REG["instruments"].items():
        assert _psha(inst["attrs"], inst["prompts_dir"] if inst["prompts_dir"] != "prompts" else None) \
            == inst["prompt_sha"], name


def test_solo_calls_keep_the_full_schema():
    full = extract.MultiResult.model_json_schema()
    assert extract.schema_for(["calibration"]) == full
    assert extract.schema_for(["acuity"]) == full
    props = extract.schema_for(MAIN6)["$defs"]["_AttrScore"]["properties"]
    assert not {"responding_to", "claim_class", "confidence_markers"} & set(props)


def test_guard_refuses_unregistered_instrument(tmp_path):
    with pytest.raises(SystemExit, match="Unregistered"):
        eh.check_instrument(str(tmp_path / "x.jsonl"), "0" * 16, "0" * 16)


def test_guard_refuses_mixing(tmp_path):
    inst = REG["instruments"]["main-v3.0"]
    out = tmp_path / "x.jsonl"
    out.write_text(json.dumps({"window_id": "d#0", "instrument": "main-v3.1",
                               "prompt_sha": "e", "schema_sha": "e"}) + "\n")
    with pytest.raises(SystemExit, match="One file, one instrument"):
        eh.check_instrument(str(out), inst["prompt_sha"], inst["schema_sha"])


def test_guard_accepts_matching_and_legacy(tmp_path):
    inst = REG["instruments"]["calibration-v1"]
    out = tmp_path / "calibration_scores_v3.jsonl"           # a legacy_files name
    out.write_text(json.dumps({"window_id": "d#0"}) + "\n")  # unstamped row
    assert eh.check_instrument(str(out), inst["prompt_sha"], inst["schema_sha"]) == "calibration-v1"


class _R:
    def match(self, name):
        return {"DAN ROSEWARNE": "dan-rosewarne", "Chlöe Swarbrick": "swarbrick",
                "Hon WILLOW-JEAN PRIME": "willow-jean-prime"}.get(name)


def test_strict_segmenter_reads_every_label_form():
    raw = ("ASSISTANT SPEAKER (Teanau Tuiono) : This call is a split call.\n"
           "DAN ROSEWARNE (Labour) (21:50) : Thank you, Mr Speaker. Labour opposes this bill.\n"
           "Chlöe Swarbrick : Is he aware of that?\n"
           "Hon WILLOW-JEAN PRIME (Labour) (14:16) to the Minister for Social Development : Does she stand by it?\n"
           "Clause 3: not a speaker.\n")
    turns = hansard_prep.speaker_turns_strict(raw, _R())
    assert [m for m, _l, _t in turns] == ["__proc__", "dan-rosewarne", "swarbrick", "willow-jean-prime"]
    assert "Clause 3: not a speaker." in turns[-1][2]        # unresolved label stays inside the turn


def test_production_segmenter_still_has_the_known_defect():
    """prep_day is deliberately NOT fixed in v3 (it would re-cut every published
    window). If this starts failing, the segmenter changed: every window id is
    now different, and the v3 files cannot be resumed."""
    t = hansard_prep.segment_turns("ASSISTANT SPEAKER (X) : Next.\nDAN ROSEWARNE (Labour) (21:50) : Hello there.")
    assert [x["speaker"] for x in t] == ["ASSISTANT SPEAKER"]
