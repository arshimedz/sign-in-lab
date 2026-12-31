import argparse
import json
import shutil
from pathlib import Path

from .dashboard import serve
from .detection import detect


DATA = Path(__file__).resolve().parent.parent / "data"


def evaluate(output):
    output.mkdir(parents=True, exist_ok=True)
    for filename in ("events.jsonl", "labels.json"):
        shutil.copyfile(DATA / filename, output / filename)

    events = [json.loads(line) for line in (output / "events.jsonl").read_text().splitlines()]
    incidents = set(json.loads((output / "labels.json").read_text())["incident_sign_ins"])
    successes = {event["id"] for event in events if event["event"] == "sign_in_success"}
    if incidents - successes:
        raise ValueError("Every incident label must refer to a successful sign-in")

    alerts = detect(events)
    flagged = {alert["sign_in_id"] for alert in alerts}
    if flagged - successes or len(alerts) != len(flagged):
        raise ValueError("Each alert must refer to a distinct successful sign-in")

    true_positives = incidents & flagged
    false_positives = flagged - incidents
    missed = incidents - flagged
    report = {
        "event_count": len(events),
        "sign_ins_scored": len(successes),
        "true_positives": len(true_positives),
        "false_positives": len(false_positives),
        "false_negatives": len(missed),
        "true_negatives": len(successes - (flagged | incidents)),
        "precision": round(len(true_positives) / len(flagged), 3) if flagged else None,
        "recall": round(len(true_positives) / len(incidents), 3) if incidents else None,
        "false_positive_ids": sorted(false_positives),
        "missed_sign_in_ids": sorted(missed),
        "alerts": alerts,
    }
    result = json.dumps(report, indent=2) + "\n"
    (output / "detection-report.json").write_text(result, encoding="utf-8")
    print(result, end="")


def main():
    parser = argparse.ArgumentParser(description="Sign-in investigation lab")
    commands = parser.add_subparsers(dest="command", required=True)
    server = commands.add_parser("serve", help="Open the investigation dashboard")
    server.add_argument("--port", type=int, default=8000)
    report = commands.add_parser("evaluate", help="Score the detection rule")
    report.add_argument("--output", type=Path, default=Path("artifacts"))
    args = parser.parse_args()

    if args.command == "serve":
        serve(DATA / "events.jsonl", args.port)
    else:
        evaluate(args.output)


if __name__ == "__main__":
    main()
