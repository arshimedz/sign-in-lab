#!/usr/bin/env bash
set -eu

cd -- "$(dirname -- "$0")/.."
health_url=http://127.0.0.1:8000/healthz
log_path=/tmp/sign-in-lab.log

if curl -fsS --max-time 1 "$health_url" >/dev/null 2>&1; then
    exit 0
fi

setsid python3 -m lab serve </dev/null >"$log_path" 2>&1 &
for attempt in {1..20}; do
    if curl -fsS --max-time 1 "$health_url" >/dev/null 2>&1; then
        exit 0
    fi
    sleep 0.25
done

cat "$log_path" >&2
exit 1
