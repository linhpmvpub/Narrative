"""Local two-stage company shadow pipeline; immutable outputs, no feed promotion."""

import argparse
import json
from datetime import datetime
from pathlib import Path

import httpx

from engine import fact_reasoning as reasoning
from engine import source_facts as facts
from engine.evaluation import company_benchmark as cb
from engine.evaluation.benchmark import pin, read, write
from engine.evaluation.hybrid_shadow import prepare, verify
from engine.ingestion.contracts import digest
from engine.local_analyst import LocalAnalyst, parse_json_response


def run(directory, expected, output, analyst=None, *, actor_annotations=None, expected_annotations_sha256=None):
    directory, output = Path(directory), Path(output)
    exp = verify(directory, expected)
    if actor_annotations is not None:
        if not expected_annotations_sha256 or digest(actor_annotations) != expected_annotations_sha256:
            raise ValueError("Pinned actor annotation bundle required")
    elif expected_annotations_sha256 is not None:
        raise ValueError("Missing actor annotation bundle")
    if output.exists():
        raise ValueError("New immutable fact-graph run required")
    output.mkdir(parents=True)
    if actor_annotations is not None:
        write(output / "actor-annotations.json", actor_annotations)
    inputs = read(directory / "inputs.json")
    routes = read(directory / "catalog.json")
    at = datetime.fromisoformat(exp["as_of"])
    predictions: list = []
    records = []
    for index, item in enumerate(inputs):
        record = {"source_id": item["id"], "status": "UNAVAILABLE", "delivery": "disabled"}
        if analyst is not None:
            try:
                # Availability is the frozen snapshot cutoff, not a fabricated fetch timestamp.
                source = facts.document(item["id"], item["source_sha256"], item["source"], available_at=at,
                                        published_at=item["source_metadata"].get("published_at"))
                source_packet = facts.packet(source, at)
                write(output / f"{index:03d}-source-packet.json", source_packet)
                extracted = analyst.generate(source_packet, facts.PROMPT, facts.response_schema(source_packet))
                write(output / f"{index:03d}-extraction-call.json", extracted)
                syntax = actor_annotations[source_packet["source_key"]] if actor_annotations is not None else None
                if actor_annotations is not None and not isinstance(syntax, dict):
                    raise ValueError("Source actor annotations missing; no silent fallback")
                fact_set = facts.compile_facts(source, parse_json_response(extracted), at,
                    actor_annotations=syntax, expected_annotations_sha256=digest(syntax) if syntax is not None else None)
                write(output / f"{index:03d}-facts.json", fact_set)
                ctx, model_packet = reasoning.context(fact_set, source, exp["companies"], routes, at)
                write(output / f"{index:03d}-context.json", ctx)
                write(output / f"{index:03d}-graph-packet.json", model_packet)
                schema = reasoning.response_schema(exp["companies"], facts=fact_set["facts"],
                                                   routes=model_packet["graph"]["routes"])
                analyzed = analyst.generate(model_packet, reasoning.PROMPT, schema)
                write(output / f"{index:03d}-graph-call.json", analyzed)
                values = reasoning.assess(parse_json_response(analyzed), fact_set, source, ctx, at,
                                          expected_context_sha256=digest(ctx))
                predictions.extend({**d, "id": item["company_units"][d["company_id"]]} for d in values)
                record.update(status="COMPLETED", facts=len(fact_set["facts"]),
                              context_bytes=ctx["retrieval"]["bytes"], routes=len(ctx["retrieved"]))
            except (ValueError, KeyError, TypeError, httpx.HTTPError) as exc:
                record.update(status="FAILED", reason=str(exc)[:1000])
        records.append(record)
        write(output / f"{index:03d}-status.json", record)
    verify(directory, expected)
    write(output / "predictions.json", predictions)
    # No labels enter either model stage. A failed source makes the full score unavailable.
    p = exp["company_benchmark"]
    rows = read(Path(p["freeze"]) / "inputs.json")
    reference = cb.load_reference(p["reference"], p["reference_sha256"], p["freeze_sha256"])
    complete = len(predictions) == len(rows)
    report = {"version": reasoning.VERSION, "model": analyst.identity if analyst else None,
        "status": "COMPLETED" if complete else "UNAVAILABLE" if analyst is None else "INCOMPLETE",
        "benchmark": cb.score(rows, predictions, reference["labels"]) if complete else None,
        "sources": len(inputs), "company_units": len(rows), "predicted_units": len(predictions),
        "completed_sources": sum(r["status"] == "COMPLETED" for r in records),
        "withheld_units": sum(bool(d["validation_faults"]) for d in predictions),
        "reference_kind": "EXPOSED_AI_DEVELOPMENT_NOT_HUMAN_GOLD", "delivery": "disabled",
        "limitations": ["source extraction and graph judgments remain semantic interpretations",
            "snapshot replay is not a live lifecycle integration", "lexical retrieval is not semantic truth",
            "no financial magnitude, human utility or 100-cluster blind claim"]}
    write(output / "report.json", report)
    write(output / "receipt.json", {"experiment_sha256": expected,
        "actor_annotations_sha256": expected_annotations_sha256,
        "files": [pin(p) for p in sorted(output.glob("*.json"))], "delivery": "disabled"})
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare", "run"])
    parser.add_argument("--pointer", type=Path, default=Path("source-cache/quality-benchmark-current.json"))
    parser.add_argument("--experiment", type=Path)
    parser.add_argument("--sha256")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--model")
    parser.add_argument("--actor-annotations", type=Path)
    parser.add_argument("--actor-annotations-sha256")
    parser.add_argument("--endpoint", default="http://127.0.0.1:11435")
    args = parser.parse_args()
    if args.action == "prepare":
        result = prepare(args.pointer, args.output)
    else:
        if not args.experiment or not args.sha256:
            parser.error("Pinned experiment required")
        analyst = LocalAnalyst(args.model, endpoint=args.endpoint) if args.model else None
        try:
            result = run(args.experiment, args.sha256, args.output, analyst,
                actor_annotations=read(args.actor_annotations) if args.actor_annotations else None,
                expected_annotations_sha256=args.actor_annotations_sha256)
        finally:
            if analyst:
                analyst.close()
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
