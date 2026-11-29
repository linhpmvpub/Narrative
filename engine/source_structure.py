"""Versioned article boundaries. Preserve source offsets and legacy segmentation."""

import re

from engine import source_facts as sf
from engine.ingestion.contracts import digest

VERSION = "ARTICLE_STRUCTURE_V1"
CONTEXT = re.compile(r"^(?:about\s+.{1,100}|(?:.+?\s+)?forward[- ]looking statements?|"
                     r"safe harbor(?: statement)?|cautionary statement|contacts?|investor contacts?)\s*:?$", re.I)
ABBREVIATION = re.compile(r"\b(?:Inc|Corp|Ltd|Co|plc|Mr|Mrs|Ms|Dr|Prof|Sr|Jr|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec|Calif|Mass|Wash|Tex)\.", re.I)


def sentence_ranges(text, start, end):
    """Do not split semicolon lists or leave quote closers as separate assertions."""
    value = text[start:end]
    protected: set[int] = set()
    for m in re.finditer(r"(?:https?://|www\.)\S+|[\w.+-]+@[\w.-]+\.[A-Za-z]+", value):
        protected.update(range(m.start(), m.start() + len(m.group().rstrip(".!?;,)"))))
    for m in re.finditer(r"\b(?:[A-Za-z]\.){2,}|\d+\.\d+", value):
        protected.update(range(m.start(), m.end()))
    for m in ABBREVIATION.finditer(value):
        tail = value[m.end():]
        if re.match(r"\s*(?:[,():]|[a-z]|\d)", tail) or m.group().lower() in {"mr.", "mrs.", "ms.", "dr.", "prof."}:
            protected.add(m.end() - 1)
    begin, pos = 0, 0
    while pos < len(value):
        if value[pos] in ".!?" and pos not in protected:
            stop = pos + 1
            while stop < len(value) and value[stop] in '.!?"”’\')':
                stop += 1
            if stop == len(value) or value[stop].isspace():
                a, b = begin, stop
                while a < b and value[a].isspace():
                    a += 1
                if a < b:
                    yield start + a, start + b
                begin, pos = stop, stop
                continue
        pos += 1
    while begin < len(value) and value[begin].isspace():
        begin += 1
    if begin < len(value):
        yield start + begin, end


def structure(source, at):
    canonical = sf.document(**source)
    now = sf.aware(at)
    if (canonical["status"] != "ACTIVE" or sf.aware(canonical["available_at"]) > now
            or canonical["published_at"] and sf.aware(canonical["published_at"]) > now):
        raise ValueError("Current source required")
    text = canonical["text"]
    blocks: list[dict] = []
    passages: list[dict] = []
    context = False
    for match in re.finditer(r"\S[\s\S]*?(?=\n\s*\n|\Z)", text):
        start, end = match.start(), match.end()
        while end > start and text[end - 1].isspace():
            end -= 1
        body = text[start:end]
        heading = len(body) <= 140 and len(body.split()) <= 18 and not re.search(r'[.!?]["”’\')]*$', body)
        if CONTEXT.fullmatch(body) or re.match(r"^This (?:press )?release contains forward-looking", body, re.I):
            context = True
        kind = "CONTEXT" if context else "HEADING" if heading else "BODY"
        block = {"id": f"b{len(blocks)}", "start": start, "end": end, "text": body, "kind": kind}
        blocks.append(block)
        for a, b in sentence_ranges(text, start, end):
            if b - a > 2500 and kind == "BODY":
                raise ValueError("Structured passage exceeds budget; no truncation")
            passages.append({"id": f"p{len(passages)}", "block_id": block["id"], "start": a, "end": b,
                             "text": text[a:b], "kind": kind})
    if not passages or len(passages) > 256:
        raise ValueError("Bounded nonempty structured source required")
    return {"version": VERSION, "source_key": digest([VERSION, canonical]), "blocks": blocks,
            "passages": passages, "delivery": "disabled"}


def packets(source, at, *, size=6):
    if not 1 <= size <= 8:
        raise ValueError("Bounded packet size required")
    value = structure(source, at)
    # Context remains in the plan/source and cannot become independent operating facts.
    body = [p for p in value["passages"] if p["kind"] == "BODY"]
    return [{"version": VERSION, "source_key": value["source_key"],
             "passages": body[i:i + size], "scope": "BODY_ONLY_CONTEXT_RETAINED_IN_SOURCE_PLAN"}
            for i in range(0, len(body), size)]
