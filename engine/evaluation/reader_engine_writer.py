"""Local source reader -> deterministic company/narrative engine -> LLM news writer."""

import argparse
import json
from datetime import datetime
from pathlib import Path

import httpx

from engine import company_news_writer as writer
from engine import source_reader as reader
from engine.evaluation import company_benchmark as cb
from engine.evaluation.benchmark import local_environment, pin, read, state, write
from engine.evaluation.hybrid_shadow import prepare, verify
from engine.ingestion.contracts import digest
from engine.local_analyst import LocalAnalyst, parse_json_response
from engine.normalized_assessment import assess
from engine.source_facts import document


def run(directory, expected, output, analyst=None):
    directory, output = Path(directory), Path(output)
    exp = verify(directory, expected)
    if output.exists():
        raise ValueError("New immutable reader-engine-writer run required")
    output.mkdir(parents=True)
    at = datetime.fromisoformat(exp["as_of"])
    with local_environment():
        _, all_bundles = state(exp["company_benchmark"]["profiles"], at)
    companies = {c["company_id"] for c in exp["companies"]}
    target_profiles = {r["input"]["profile_id"] for r in read(Path(exp["company_benchmark"]["freeze"]) / "inputs.json")}
    bundles = {k: b for k, b in all_bundles.items() if k in target_profiles}
    if set(bundles) != target_profiles or {b.company_id for b in bundles.values()} != companies or len(bundles) != len(companies):
        raise ValueError("Pinned unique profile/company universe required before model calls")
    predictions: list = []
    records, cards = [], []
    for index, item in enumerate(read(directory / "inputs.json")):
        record = {"source_id": item["id"], "status": "UNAVAILABLE", "stage": "READER", "delivery": "disabled"}
        if analyst is not None:
            try:
                source = document(item["source_metadata"].get("url") or item["id"], item["source_sha256"],
                    item["source"], available_at=at, published_at=item["source_metadata"].get("published_at"))
                write(output / f"{index:03d}-source.json", source)
                packet = reader.packet(source, at)
                write(output / f"{index:03d}-reader-packet.json", packet)
                raw = analyst.generate(packet, reader.instructions(packet), reader.response_schema(packet))
                write(output / f"{index:03d}-reader-call.json", raw)
                facts = reader.compile_partial(source, parse_json_response(raw), at)
                write(output / f"{index:03d}-facts.json", facts)
                record.update(partial=facts["partial"], rejected_assertions=len(facts["rejected_assertions"]))
                if facts["rejected_assertions"] and not facts["facts"]:
                    raise ValueError("No valid source assertions; no engine fallback")
                record.update(stage="ENGINE", facts=len(facts["facts"]))
                decision = assess(facts, source, bundles, at)
                write(output / f"{index:03d}-engine.json", decision)
                predictions.extend({"id": item["company_units"][r["company_id"]],
                    "selected": r["selected"], "priority": r["priority"]} for r in decision["decisions"])
                record.update(stage="WRITER", selected=sum(r["selected"] for r in decision["decisions"]))
                packet = writer.packet(decision)
                write(output / f"{index:03d}-writer-packet.json", packet)
                if packet["cards"]:
                    raw = analyst.generate(packet, writer.PROMPT, writer.response_schema(packet))
                    write(output / f"{index:03d}-writer-call.json", raw)
                    proposed = parse_json_response(raw)
                else:
                    proposed = {"cards": {}}
                # Reopen current source-backed profiles; neither writer nor cached decisions can override changes.
                with local_environment():
                    _, current_bundles = state(exp["company_benchmark"]["profiles"], at)
                current_bundles = {k: b for k, b in current_bundles.items() if k in target_profiles}
                final = writer.finalize(proposed, decision, facts, source, current_bundles, at,
                                        expected_decision_sha256=digest(decision))
                write(output / f"{index:03d}-preview.json", final)
                cards.extend(final["cards"])
                record.update(status="COMPLETED", preview_cards=len(final["cards"]))
            except (ValueError, KeyError, TypeError, OSError, httpx.HTTPError) as exc:
                record.update(status="HELD", reason=str(exc)[:1000])
        records.append(record)
        write(output / f"{index:03d}-status.json", record)
    verify(directory, expected)
    write(output / "predictions.json", predictions)
    write(output / "preview-feed.json", {"cards": cards, "delivery": "disabled", "push_sent": 0})
    p = exp["company_benchmark"]
    rows = read(Path(p["freeze"]) / "inputs.json")
    reference = cb.load_reference(p["reference"], p["reference_sha256"], p["freeze_sha256"])
    complete = len(predictions) == len(rows)
    report = {"version": "READER_ENGINE_WRITER_V2", "normalization_compiler": reader.PARTIAL_VERSION,
        "reader_instruction_version": reader.GUIDE_VERSION,
        "model": analyst.identity if analyst else None,
        "sources": len(records), "engine_units": len(predictions), "expected_units": len(rows),
        "status": "COMPLETED" if all(r["status"] == "COMPLETED" for r in records) else "INCOMPLETE",
        "engine_benchmark": cb.score(rows, predictions, reference["labels"]) if complete else None,
        "records": records, "preview_cards": len(cards), "push_sent": 0, "delivery": "disabled",
        "partial_sources": sum(bool(r.get("partial")) for r in records),
        "rejected_assertions": sum(r.get("rejected_assertions", 0) for r in records),
        "reference": "EXPOSED_AI_DEVELOPMENT_NOT_BLIND_OR_HUMAN_GOLD",
        "limitations": ["Literal source alignment does not prove actor/phase semantics",
            "Engine retains existing shared discovery coverage limits",
            "Generated wording semantic fidelity not independently verified",
            "Local snapshot preview, not live delivery or 100-cluster acceptance"]}
    write(output / "report.json", report)
    write(output / "receipt.json", {"experiment_sha256": expected,
        "files": [pin(p) for p in sorted(output.glob("*.json"))]})
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare", "run"])
    parser.add_argument("--pointer", type=Path, default=Path("source-cache/quality-benchmark-current.json"))
    parser.add_argument("--experiment", type=Path)
    parser.add_argument("--sha256")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--model")
    parser.add_argument("--endpoint", default="http://127.0.0.1:11435")
    args = parser.parse_args()
    if args.action == "prepare":
        report = prepare(args.pointer, args.output)
    else:
        if not args.experiment or not args.sha256:
            parser.error("Pinned experiment required")
        analyst = LocalAnalyst(args.model, endpoint=args.endpoint) if args.model else None
        try:
            report = run(args.experiment, args.sha256, args.output, analyst)
        finally:
            if analyst:
                analyst.close()
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
