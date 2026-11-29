from copy import deepcopy
from datetime import UTC, datetime, timedelta

import pytest

from engine import fullbody_reader as full
from engine import source_facts as sf
from engine import source_reader as reader

AT = datetime(2026, 11, 29, tzinfo=UTC)


def source(text="Fjord reports revenue.\n\nCedar resumes deliveries."):
    return sf.document("https://example.org/article", "publisher-v1", text, available_at=AT)


@pytest.mark.parametrize("limit", [1, 2, 8, 16])
def test_complete_contiguous_coverage_beyond_single_reader_limit(limit):
    article = source("\n\n".join(f"Fjord reports revenue for period {n}." for n in range(140)))
    with pytest.raises(ValueError, match="passage count"):
        reader.packet(article, AT)
    value = full.plan(article, AT, max_passages=limit)
    assert "".join(w["source"]["text"] for w in value["windows"]) == article["text"]
    assert all(len(reader.packet(w["source"], AT)["passages"]) <= limit for w in value["windows"])
    assert all(a["end"] == b["start"] for a, b in zip(value["windows"], value["windows"][1:], strict=False))
    full.verify(value, article, AT)


def test_parent_offsets_bind_each_repeated_sentence_to_its_occurrence():
    article = source("Fjord reports revenue.\nFjord reports revenue.")
    value = full.plan(article, AT, max_passages=1)
    citations = []
    for window in value["windows"]:
        draft = {"facts": [{"passage": "p0", "actor": {"text": "Fjord", "occurrence": None},
            "action": {"text": "reports", "occurrence": None}, "asset": {"text": "revenue", "occurrence": None},
            "group": "results", "phase": "REPORTED", "negated": False}]}
        facts = reader.compile_partial(window["source"], draft, AT)
        citations += full.parent_citations(value, article, AT, window["index"], facts)
    assert len({c["fact_id"] for c in citations}) == 2
    assert citations[0]["end"] < citations[1]["start"]
    assert all(article["text"][c["start"]:c["end"]] == c["quote"] for c in citations)


@pytest.mark.parametrize("field", ["text", "revision", "status", "available_at", "published_at"])
def test_parent_changes_cannot_reuse_plan(field):
    article = source()
    value = full.plan(article, AT)
    changed = {**article, field: {"text": article["text"] + " Changed.", "revision": "v2",
        "status": "WITHDRAWN", "available_at": (AT + timedelta(seconds=1)).isoformat(),
        "published_at": (AT + timedelta(seconds=1)).isoformat()}[field]}
    with pytest.raises(ValueError):
        full.verify(value, changed, AT)


@pytest.mark.parametrize("mutation", ["missing", "reordered", "offset", "text", "policy"])
def test_plan_tampering_is_rejected(mutation):
    article = source()
    value = deepcopy(full.plan(article, AT, max_passages=1))
    if mutation == "missing":
        value["windows"].pop()
    elif mutation == "reordered":
        value["windows"].reverse()
    elif mutation == "offset":
        value["windows"][1]["start"] -= 1
    elif mutation == "text":
        value["windows"][0]["source"]["text"] += " Invented."
    else:
        value["policy"]["max_passages"] = 128
    with pytest.raises(ValueError):
        full.verify(value, article, AT)


def test_oversized_sentence_is_held_not_cut():
    with pytest.raises(ValueError):
        full.plan(source("A" * 2600 + "."), AT)


def test_other_window_facts_cannot_supply_citations():
    article = source()
    value = full.plan(article, AT, max_passages=1)
    facts = reader.compile_partial(value["windows"][0]["source"], {"facts": []}, AT)
    with pytest.raises(ValueError):
        full.parent_citations(value, article, AT, 1, facts)
