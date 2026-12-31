import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from lab.__main__ import DATA, evaluate
from lab.dashboard import render_dashboard
from lab.detection import detect


def sign_in(event_id, minute, outcome, account="taylor", source="203.0.113.21"):
    return {
        "id": event_id,
        "at": f"2026-01-12T09:{minute:02}:00Z",
        "event": f"sign_in_{outcome}",
        "account": account,
        "source": source,
    }


class DetectionTests(unittest.TestCase):
    def test_alert_links_to_success_and_three_prior_failures(self):
        events = [sign_in("s", 10, "success")] + [
            sign_in(f"f{minute}", minute, "failure") for minute in range(3)
        ]
        self.assertEqual(
            detect(events),
            [{"sign_in_id": "s", "related_event_ids": ["f0", "f1", "f2"]}],
        )

    def test_ignores_stale_failures(self):
        events = [sign_in(f"f{minute}", minute, "failure") for minute in range(3)]
        self.assertEqual(detect(events + [sign_in("s", 13, "success")]), [])

    def test_failures_for_another_account_do_not_count(self):
        events = [sign_in(f"f{minute}", minute, "failure") for minute in range(3)]
        self.assertEqual(detect(events + [sign_in("s", 3, "success", account="casey")]), [])

    def test_a_later_success_does_not_reuse_the_same_failures(self):
        failures = [sign_in(f"f{minute}", minute, "failure") for minute in range(3)]
        events = failures + [sign_in("s1", 3, "success"), sign_in("s2", 4, "success")]
        self.assertEqual([alert["sign_in_id"] for alert in detect(events)], ["s1"])


class LabTests(unittest.TestCase):
    def test_evidence_contains_the_input_and_consistent_metrics(self):
        with tempfile.TemporaryDirectory() as directory, contextlib.redirect_stdout(io.StringIO()):
            output = Path(directory)
            evaluate(output)
            self.assertEqual((output / "events.jsonl").read_bytes(), (DATA / "events.jsonl").read_bytes())
            self.assertEqual((output / "labels.json").read_bytes(), (DATA / "labels.json").read_bytes())
            report = json.loads((output / "detection-report.json").read_bytes())

        outcomes = ("true_positives", "false_positives", "false_negatives", "true_negatives")
        self.assertEqual(sum(report[outcome] for outcome in outcomes), report["sign_ins_scored"])
        self.assertEqual(report["false_positives"], len(report["false_positive_ids"]))
        self.assertEqual(report["false_negatives"], len(report["missed_sign_in_ids"]))

    def test_dashboard_filters_rows_and_escapes_text(self):
        events = [sign_in("<b>fixture</b>", 2, "success"), sign_in("other-event", 3, "success", "casey")]
        dashboard = render_dashboard(events, "taylor").decode("utf-8")
        self.assertIn("&lt;b&gt;fixture&lt;/b&gt;", dashboard)
        self.assertNotIn("<b>fixture</b>", dashboard)
        self.assertNotIn("other-event", dashboard)


if __name__ == "__main__":
    unittest.main()
