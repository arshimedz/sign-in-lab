import json
from collections import Counter
from functools import partial
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from string import Template
from urllib.parse import parse_qs, urlsplit


TEMPLATE = Template(Path(__file__).with_suffix(".html").read_text(encoding="utf-8"))
EVENT_NAMES = {
    "sign_in_success": "Sign-in succeeded",
    "sign_in_failure": "Sign-in failed",
    "recovery_email_changed": "Recovery email changed",
    "document_viewed": "Document viewed",
}


def render_dashboard(events, account):
    filtered = [event for event in events if not account or event["account"] == account]
    accounts = sorted({event["account"] for event in events})
    counts = Counter(event["event"] for event in filtered)
    options = ['<option value="">All accounts</option>']
    for name in accounts:
        selected = " selected" if name == account else ""
        options.append(f'<option value="{escape(name)}"{selected}>{escape(name)}</option>')

    rows = []
    for event in sorted(filtered, key=lambda event: event["at"]):
        kind = event["event"]
        label = EVENT_NAMES.get(kind, kind)
        cells = [event["at"].removesuffix("Z").replace("T", " "), event["id"],
                 event["account"], label, event["source"]]
        rows.append("<tr>" + "".join(f"<td>{escape(cell)}</td>" for cell in cells) + "</tr>")

    return TEMPLATE.substitute(
        event_count=len(filtered),
        failure_count=counts["sign_in_failure"],
        success_count=counts["sign_in_success"],
        options="".join(options),
        rows="".join(rows) or '<tr><td colspan="5">No events for this account.</td></tr>',
    ).encode("utf-8")


class DashboardHandler(BaseHTTPRequestHandler):
    def __init__(self, *args, data, **kwargs):
        self.data = data
        super().__init__(*args, **kwargs)

    def do_GET(self):
        request = urlsplit(self.path)
        if request.path == "/healthz":
            self.respond(b"ok\n", "text/plain; charset=utf-8")
        elif request.path == "/events.jsonl":
            self.respond(self.data, "application/x-ndjson", download="events.jsonl")
        elif request.path == "/":
            account = parse_qs(request.query).get("account", [""])[0]
            events = [json.loads(line) for line in self.data.splitlines()]
            self.respond(render_dashboard(events, account), "text/html; charset=utf-8")
        else:
            self.send_error(404)

    def respond(self, data, media_type, download=None):
        self.send_response(200)
        self.send_header("Content-Type", media_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Content-Type-Options", "nosniff")
        if download:
            self.send_header("Content-Disposition", f'attachment; filename="{download}"')
        self.end_headers()
        self.wfile.write(data)


def serve(events_file, port):
    handler = partial(DashboardHandler, data=events_file.read_bytes())
    with ThreadingHTTPServer(("127.0.0.1", port), handler) as server:
        print(f"Sign-in lab listening on http://127.0.0.1:{server.server_port}", flush=True)
        server.serve_forever()
