#!/usr/bin/env python
import argparse
import json
import random
import time
import urllib.error
import urllib.request


TEMPLATES = [
    {
        "source": "gateway",
        "event_type": "latency",
        "service": "edge-api",
        "environment": "production",
        "message": "p95 latency exceeded threshold",
        "payload": {"latency_ms": 1850, "region": "us-east-1"},
    },
    {
        "source": "payments-worker",
        "event_type": "queue_lag",
        "service": "payments",
        "environment": "production",
        "message": "payment settlement queue lag is increasing",
        "payload": {"queue_lag": 12500, "partition": 4},
    },
    {
        "source": "identity-api",
        "event_type": "error_rate",
        "service": "identity",
        "environment": "production",
        "message": "failed healthcheck and elevated error rate",
        "payload": {"error_rate": 0.25, "failed_requests": 650},
    },
    {
        "source": "inventory-cron",
        "event_type": "resource",
        "service": "inventory",
        "environment": "production",
        "message": "worker memory pressure warning",
        "payload": {"memory": 84, "cpu": 71},
    },
    {
        "source": "orders-api",
        "event_type": "request",
        "service": "orders",
        "environment": "production",
        "message": "normal request batch completed",
        "payload": {"latency_ms": 240, "requests": 1100},
    },
]


def jitter(event: dict) -> dict:
    event = json.loads(json.dumps(event))
    payload = event["payload"]
    if "latency_ms" in payload:
        payload["latency_ms"] = max(80, int(random.gauss(payload["latency_ms"], 250)))
    if "queue_lag" in payload:
        payload["queue_lag"] = max(100, int(random.gauss(payload["queue_lag"], 1800)))
    if "error_rate" in payload:
        payload["error_rate"] = round(max(0.01, random.gauss(payload["error_rate"], 0.05)), 3)
    if "memory" in payload:
        payload["memory"] = min(99, max(20, int(random.gauss(payload["memory"], 8))))
    if "cpu" in payload:
        payload["cpu"] = min(99, max(10, int(random.gauss(payload["cpu"], 10))))
    return event


def post_event(api_url: str, event: dict) -> None:
    body = json.dumps(event).encode("utf-8")
    request = urllib.request.Request(
        f"{api_url.rstrip('/')}/api/events",
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=10) as response:
        response.read()


def main() -> None:
    parser = argparse.ArgumentParser(description="Seed Operation SENTINEL with fake operational events.")
    parser.add_argument("--api-url", default="http://localhost:8000", help="Base API URL.")
    parser.add_argument("--count", type=int, default=25, help="Number of events to create.")
    parser.add_argument("--delay", type=float, default=0.0, help="Delay between events in seconds.")
    args = parser.parse_args()

    for index in range(args.count):
        event = jitter(random.choice(TEMPLATES))
        try:
            post_event(args.api_url, event)
            print(f"[{index + 1}/{args.count}] seeded {event['service']} {event['event_type']}")
        except urllib.error.URLError as exc:
            raise SystemExit(f"failed to post event to {args.api_url}: {exc}") from exc
        if args.delay:
            time.sleep(args.delay)


if __name__ == "__main__":
    main()
