from copy import deepcopy
from datetime import timedelta

import pytest
from test_company_discovery import discovery as discovery
from test_company_profiles import dossier as dossier
from test_event_reader import AT, document

from engine import compact_event_reader as compact
from engine import event_reader, source_facts, source_structure
from engine.company_profiles import ProfileBundle
from engine.local_analyst import request_budget
from engine.normalized_assessment import assess


def row(**changes):
    return {"p": "p0", "s": [{"n": "Fjord", "r": "A"}], "v": "reports", "o": "revenue",
            "g": "results", "t": "R", "n": False, **changes}


def compile_row(source, value):
    return compact.compile_facts(source, {"facts": [value]}, AT, passage_ids=["p0"])


def test_compact_wire_preserves_same_v3_facts_citations_and_engine(discovery):
    _, data, at = discovery
    source = document("Fjord and Cedar will report revenue.", at)
    raw = {"facts": [row(s=[{"n": "Fjord", "r": "A"}, {"n": "Cedar", "r": "A"}], v="report", t="P")]}
    fs = compact.compile_facts(source, raw, at, passage_ids=["p0"])
    baseline = event_reader.compile_facts(source, fs["extraction"], at, passage_ids=["p0"])
    assert fs["facts"] == baseline["facts"] and len(fs["facts"]) == 2
    ids = [f["id"] for f in fs["facts"]]
    assert source_facts.citations(ids, fs, source, at) == source_facts.citations(ids, baseline, source, at)
    bundles = {"example": ProfileBundle.model_validate(data)}
    a, b = assess(fs, source, bundles, at), assess(baseline, source, bundles, at)
    assert a.pop("fact_set_sha256") != b.pop("fact_set_sha256")
    for x, y in zip(a["decisions"], b["decisions"], strict=True):
        assert x.pop("id") != y.pop("id")  # Wire provenance changes the decision seal, not its meaning.
    assert a == b and a["decisions"][0]["selected"] and not a["decisions"][0]["priority"]


def test_packet_compression_preserves_all_body_text_and_ids():
    source = document("Fjord reports revenue. Cedar ships processors.\n\nAbout Cedar\n\nCedar makes chips.")
    a, b = compact.packets(source, AT, size=1), source_structure.packets(source, AT, size=1)
    assert len(a) == len(b) == 2
    for small, old in zip(a, b, strict=True):
        assert small["passages"] == [{"id": p["id"], "text": p["text"]} for p in old["passages"]]
        assert small["source_key"] == old["source_key"]


@pytest.mark.parametrize("phase,expected", list(compact.PHASES.items()))
def test_phase_mapping_never_invents_completion(phase, expected):
    fs = compile_row(document("Fjord reports revenue."), row(t=phase))
    assert fs["facts"][0]["phase"] == expected
    assert not fs["facts"][0]["phase_review"]["completion_verified"]


@pytest.mark.parametrize("role", ["R", "C", "S", "O"])
def test_counterpart_role_never_becomes_actor(role):
    fs = compile_row(document("Fjord reports revenue to Cedar."), row(s=[{"n": "Fjord", "r": "A"}, {"n": "Cedar", "r": role}]))
    assert len(fs["facts"]) == 1 and fs["facts"][0]["actor"]["text"] == "Fjord"
    assert fs["facts"][0]["participants"][1]["role"] == compact.ROLES[role]


@pytest.mark.parametrize("selection,accepted", [("Fjord", False), ({"q": "Fjord", "i": 1}, True),
    ({"q": "Fjord", "i": 2}, False), ({"q": "Fjord", "i": -1}, False), ({"q": "Fjord", "i": True}, False)])
def test_repeated_names_require_source_occurrence(selection, accepted):
    source = document("Fjord said Fjord reports revenue.")
    fs = compile_row(source, row(s=[{"n": selection, "r": "A"}]))
    assert bool(fs["facts"]) == accepted
    if accepted:
        assert fs["facts"][0]["actor"]["start"] == 11
    else:
        assert fs["partial"]


@pytest.mark.parametrize("bad", [None, {"p": "p0"}, row(v="invented action"), row(v="Fjord reports"),
    row(p="p1"), row(t="invented"), row(n=0), row(priority=True)])
def test_partial_history_retains_original_indices_and_invalid_proposals(bad):
    source = document("Fjord reports revenue.")
    raw = {"facts": [bad, row()]}
    fs = compact.compile_facts(source, raw, AT, passage_ids=["p0"])
    assert fs["partial"] and len(fs["facts"]) == 1
    assert fs["rejected_assertions"][0]["index"] == 0
    assert fs["rejected_assertions"][0]["proposal"] == bad
    assert fs["compact_extraction"] == raw and source_facts.verify(fs, source, AT)


@pytest.mark.parametrize("field", ["compact_extraction", "extraction", "expanded_indices", "event_contract", "facts", "rejected_assertions", "partial", "passage_ids"])
def test_compact_facts_cannot_be_rewritten_after_source_validation(field):
    source = document("Fjord reports revenue.")
    fs = compile_row(source, row())
    modified = deepcopy(fs)
    modified[field] = "tampered"
    with pytest.raises((ValueError, TypeError)):
        source_facts.verify(modified, source, AT)


@pytest.mark.parametrize("status", ["WITHDRAWN", "SUPERSEDED", "HELD"])
def test_current_revision_and_clock_still_bind_compact_wire(status):
    source = document("Fjord reports revenue.")
    fs = compile_row(source, row())
    for change in [{"status": status}, {"revision": "new"}, {"available_at": (AT + timedelta(seconds=1)).isoformat()}]:
        with pytest.raises(ValueError):
            source_facts.verify(fs, {**source, **change}, AT)


@pytest.mark.parametrize("raw", [{"facts": [] , "priority": True}, {"facts": "wrong"}, {"facts": [{}]*65}])
def test_compact_envelope_is_bounded(raw):
    with pytest.raises(ValueError, match="envelope"):
        compact.compile_facts(document("Fjord reports revenue."), raw, AT, passage_ids=["p0"])


def test_budget_counts_utf8_and_keeps_output_allowance_without_truncation():
    packet = {"source": "Việt Nam " * 120}
    original = deepcopy(packet)
    short = request_budget(packet, "source only", context=4096, output_tokens=256)
    long = request_budget(packet, "source only", context=4096, output_tokens=4096)
    assert short["fits"] and not long["fits"] and packet == original
    assert long["input_utf8_upper_bound"] == short["input_utf8_upper_bound"]


@pytest.mark.parametrize("context,output", [(4095, 256), (32769, 256), (8192, 255), (8192, 4097)])
def test_budget_cannot_bypass_transport_limits(context, output):
    with pytest.raises(ValueError):
        request_budget({}, "read", context=context, output_tokens=output)
