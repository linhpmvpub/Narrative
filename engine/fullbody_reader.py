"""Complete, contiguous source windows for the existing source-only reader.

Windows are derived documents, not publisher revisions. Keep the parent manifest
and offset map beside every fact; this does not infer cross-window coreference.
"""

from engine import source_facts as sf
from engine.ingestion.contracts import digest
from engine.source_sentences import sentences

VERSION = "FULL_BODY_READER_WINDOWS_V1"


def plan(source, at, *, max_passages=8, max_chars=5000):
    canonical = sf.document(**source)
    now = sf.aware(at)
    if (canonical["status"] != "ACTIVE" or sf.aware(canonical["available_at"]) > now
            or canonical["published_at"] and sf.aware(canonical["published_at"]) > now):
        raise ValueError("Current source required")
    if not 1 <= max_passages <= 16 or not 2500 <= max_chars <= 10000:
        raise ValueError("Bounded reader window policy required")
    text = canonical["text"]
    # Split only at the existing sentence starts, preserving every source byte as text.
    starts = sorted({0, *(m.start() for m in sentences(text)), len(text)})
    ranges, begin, count = [], 0, 0
    for left, right in zip(starts, starts[1:], strict=False):
        if right - left > max_chars:
            raise ValueError("Source sentence exceeds window budget; no truncation")
        if count and (count >= max_passages or right - begin > max_chars):
            ranges.append((begin, left))
            begin, count = left, 0
        count += 1
    ranges.append((begin, len(text)))
    parent = digest(canonical)
    windows = []
    for index, (start, end) in enumerate(ranges):
        derived = sf.document(canonical["source_id"], digest([VERSION, parent, start, end]),
            text[start:end], available_at=canonical["available_at"], published_at=canonical["published_at"])
        packet = sf.packet(derived, now)  # Preserve existing passage length/time guards.
        if len(packet["passages"]) > max_passages:
            raise ValueError("Reader window passage budget exceeded")
        windows.append({"index": index, "start": start, "end": end, "source": derived})
    return {"version": VERSION, "parent_sha256": parent, "as_of": now.isoformat(),
            "policy": {"max_passages": max_passages, "max_chars": max_chars}, "windows": windows,
            "coverage": "COMPLETE_SOURCE_TEXT_NOT_COMPLETE_SEMANTIC_EXTRACTION", "delivery": "disabled"}


def verify(value, source, at):
    if value != plan(source, at, **value["policy"]):
        raise ValueError("Changed source window plan")


def parent_citations(value, source, at, window_index, fact_set):
    verify(value, source, at)
    window = value["windows"][window_index]
    facts = sf.verify(fact_set, window["source"], at)
    result = []
    for fact in facts.values():
        start = window["start"] + fact["span"]["start"]
        end = window["start"] + fact["span"]["end"]
        quote = source["text"][start:end]
        if quote != window["source"]["text"][fact["span"]["start"]:fact["span"]["end"]]:
            raise ValueError("Derived fact cannot be mapped to parent source")
        result.append({"fact_id": fact["id"], "parent_sha256": value["parent_sha256"],
                       "source_id": source["source_id"], "revision": source["revision"],
                       "start": start, "end": end, "quote": quote,
                       "window_index": window_index, "derived_source_revision": window["source"]["revision"]})
    return result
