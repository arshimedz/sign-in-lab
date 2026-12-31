from collections import defaultdict
from datetime import datetime, timedelta


WINDOW = timedelta(minutes=10)
FAILURE_THRESHOLD = 3


def detect(events):
    """Flag a successful sign-in after repeated failures from the same source."""
    failures = defaultdict(list)
    alerts = []
    ordered = sorted(events, key=lambda event: datetime.fromisoformat(event["at"]))

    for event in ordered:
        timestamp = datetime.fromisoformat(event["at"])
        key = (event["account"], event["source"])

        if event["event"] == "sign_in_failure":
            failures[key].append((timestamp, event["id"]))
        elif event["event"] == "sign_in_success":
            history = failures.pop(key, [])
            recent = [event_id for at, event_id in history if timestamp - at <= WINDOW]
            if len(recent) >= FAILURE_THRESHOLD:
                alerts.append({"sign_in_id": event["id"], "related_event_ids": recent})

    return alerts
