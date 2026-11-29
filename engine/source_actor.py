"""Optional source-only syntax proposals. Never resolve identity through the graph."""

from engine.event_candidates import propose
from engine.ingestion.contracts import digest

VERSION = "SOURCE_ACTOR_RESOLUTION_V1"
ANNOTATIONS = "SOURCE_ACTOR_SYNTAX_V1"


def annotate(packet, nlp, parser_identity):
    """Export exact source-token coordinates; caller pins the local parser/model files."""
    passages = []
    for passage in packet["passages"]:
        doc = nlp(passage["text"])
        tokens = [{"start": t.idx, "end": t.idx + len(t.text), "text": t.text,
                   "head": t.head.i, "dep": t.dep_, "pos": t.pos_, "tag": t.tag_,
                   "lemma": t.lemma_, "entity": t.ent_type_,
                   "sentence_start": t.sent.start_char, "sentence_end": t.sent.end_char} for t in doc]
        passages.append({"passage_id": passage["id"], "text_sha256": digest(passage["text"]),
                         "tokens": tokens})
    result = {"version": ANNOTATIONS, "source_key": packet["source_key"],
              "parser": parser_identity, "passages": passages}
    validate(packet, result, digest(result))
    return result


def validate(packet, annotations, expected_sha256):
    """Bind independently produced parser output to the complete current source packet."""
    if not expected_sha256 or digest(annotations) != expected_sha256:
        raise ValueError("Actor annotation digest mismatch")
    parser = annotations.get("parser", {})
    if (annotations.get("version") != ANNOTATIONS or
            annotations.get("source_key") != packet["source_key"] or
            any(not isinstance(parser.get(k), str) or not parser[k] for k in
                ("engine", "version", "model", "model_version", "model_files_sha256"))):
        raise ValueError("Source-bound parser provenance required")
    rows = annotations.get("passages", [])
    if [r["passage_id"] for r in rows] != [p["id"] for p in packet["passages"]]:
        raise ValueError("Complete ordered unique source passages required")
    result = {}
    for passage, row in zip(packet["passages"], rows, strict=True):
        if row["text_sha256"] != digest(passage["text"]):
            raise ValueError("Actor annotation passage changed")
        # Reconstruct proposals, validating literal alignment, heads and sentence boundaries.
        candidates, _ = propose(passage["text"], row["tokens"])
        end = 0
        for token in row["tokens"]:
            if passage["text"][end:token["start"]].strip():
                raise ValueError("Actor syntax omitted source characters")
            end = token["end"]
        if passage["text"][end:].strip():
            raise ValueError("Actor syntax omitted source characters")
        result[passage["id"]] = (row["tokens"], candidates)
    return result


def recover(passage, spans, syntax):
    """Only omitted, explicit named subjects of the exact action are eligible.

    The parser is fallible. Recovery records a proposal, not verified identity or causality.
    Deliberately abstain on compound ownership, attribution, coordination and pronouns.
    """
    tokens, candidates = syntax
    action = spans["action"]
    asset = spans["asset"]
    matches = []
    reasons = set()
    for candidate in candidates:
        predicate = candidate["predicate"]
        offset = passage["start"]
        if not action["start"] <= offset + predicate["start"] < offset + predicate["end"] <= action["end"]:
            continue
        if candidate["review_flags"]:
            reasons.update(candidate["review_flags"])
            continue
        if "?" in candidate["sentence"]["text"]:
            reasons.add("QUESTION_REQUIRES_REVIEW")
            continue
        obj = candidate["object"]
        if asset and not offset + obj["start"] <= asset["start"] < asset["end"] <= offset + obj["end"]:
            reasons.add("ASSET_NOT_PREDICATE_OBJECT")
            continue
        actor = candidate["actor"]
        indices = {i for i, t in enumerate(tokens) if actor["start"] <= t["start"] < t["end"] <= actor["end"]}
        heads = [i for i in indices if tokens[i]["head"] not in indices]
        # No aliases from profiles: a named grammatical head is necessary but not identity proof.
        if len(heads) != 1 or tokens[heads[0]]["pos"] != "PROPN":
            reasons.add("ACTOR_NOT_EXPLICIT_NAME")
            continue
        head = heads[0]
        if any(tokens[i]["dep"] not in {"compound", "flat", "name", "det", "punct"}
               or tokens[i]["pos"] not in {"PROPN", "DET", "PUNCT"}
               for i in indices - {head}):
            reasons.add("COMPLEX_ACTOR_SCOPE")
            continue
        named_types = {tokens[i].get("entity", "") for i in indices if tokens[i]["pos"] == "PROPN"}
        if len(named_types) > 1:
            reasons.add("MIXED_NAMED_ACTOR_SCOPE")
            continue
        if len(actor["text"]) > 240 or passage["text"].count(actor["text"]) != 1:
            reasons.add("AMBIGUOUS_ACTOR_SPAN")
            continue
        matches.append({"actor": {"start": offset + actor["start"], "end": offset + actor["end"],
                                  "text": actor["text"]},
                        "predicate": {"start": offset + predicate["start"],
                                      "end": offset + predicate["end"], "text": predicate["text"]},
                        "voice": candidate["voice"]})
    if len(matches) != 1:
        return {"policy": VERSION, "status": "UNRESOLVED", "reasons":
                ["MULTIPLE_SUPPORTED_ACTIONS"] if len(matches) > 1 else sorted(reasons or {"NO_EXPLICIT_ROLE_MATCH"})}
    return {"policy": VERSION, "status": "SOURCE_SYNTAX_PROPOSAL", **matches[0],
            "identity": "UNVERIFIED", "delivery": "disabled"}
