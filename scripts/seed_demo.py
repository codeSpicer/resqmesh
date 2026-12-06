#!/usr/bin/env python3
"""Fill the ResQMesh dashboard with realistic sample reports.

You normally run this through ./seed.sh (macOS/Linux) or seed.bat (Windows),
which finds Python for you. It talks to a running server over HTTP.

    ./seed.sh                 # add ~12 sample reports
    ./seed.sh --clear         # wipe existing reports, then add samples
    ./seed.sh --clear --no-add   # wipe only

By default it finds the server automatically (tries localhost:8000, then your
LAN IP). Override with --url http://192.168.1.5:8000 and --key demo-key.

Only the Python standard library is used, so it runs even without the venv.
"""
from __future__ import annotations

import argparse
import json
import socket
import sys
import urllib.error
import urllib.request
from uuid import uuid4

# (sender label, report text) — a realistic spread of CRITICAL / URGENT / ROUTINE.
SAMPLES = [
    ("PHONE-4F2A", "Two people are trapped on the second floor, water rising fast."),
    ("PHONE-9C11", "An elderly man is unconscious and not breathing."),
    ("PHONE-7B30", "Severe bleeding from a leg injury after the wall collapsed."),
    ("PHONE-2E88", "Building collapse reported on 5th street, people possibly inside."),
    ("PHONE-A2D9", "Smoke filling the stairwell, we are evacuating now."),
    ("PHONE-C81E", "Flood water above the knees on the main road."),
    ("PHONE-31FA", "A child is stuck on the roof and cannot get down."),
    ("PHONE-55B7", "A few people are injured but walking, we need bandages."),
    ("PHONE-0D4C", "No fire spreading here, we are safe, just checking in."),
    ("PHONE-6E90", "Supply drop point is set up, water and blankets available."),
    ("PHONE-8A12", "Road is clear near the school, no flooding."),
    ("PHONE-1C23", "Please send more drinking water to the shelter when possible."),
]


def _lan_ip() -> str | None:
    """Best-effort primary LAN IP, without sending any traffic."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return None


def _health(url: str) -> bool:
    try:
        with urllib.request.urlopen(url.rstrip("/") + "/api/health", timeout=3) as r:
            return r.status == 200
    except Exception:
        return False


def discover(override: str | None) -> str:
    """Return a reachable server URL, or raise with a clear message."""
    if override:
        if _health(override):
            return override
        raise SystemExit(
            f"Cannot reach the server at {override}.\n"
            "  Is it running? Start it in another terminal with ./run.sh"
        )
    candidates = ["http://localhost:8000", "http://127.0.0.1:8000"]
    lan = _lan_ip()
    if lan:
        candidates.append(f"http://{lan}:8000")
    for url in candidates:
        if _health(url):
            return url
    raise SystemExit(
        "Could not find a running server on port 8000.\n"
        "  Start it first in another terminal:  ./run.sh   (or run.bat on Windows)"
    )


def post(url: str, key: str, payload: dict) -> dict:
    req = urllib.request.Request(
        url.rstrip("/") + "/api/messages/receive",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json", "X-API-Key": key},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        return json.loads(resp.read())


def clear(url: str, key: str) -> int:
    req = urllib.request.Request(
        url.rstrip("/") + "/api/messages",
        headers={"X-API-Key": key},
        method="DELETE",
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        return json.loads(resp.read()).get("deleted", 0)


def main() -> int:
    parser = argparse.ArgumentParser(description="Add realistic sample reports to ResQMesh.")
    parser.add_argument("--url", default=None, help="Server URL (auto-detected if omitted)")
    parser.add_argument("--key", default="demo-key", help="API key (default: demo-key)")
    parser.add_argument("--clear", action="store_true", help="Delete all reports first")
    parser.add_argument("--no-add", action="store_true", help="Only clear; do not add samples")
    args = parser.parse_args()

    server = discover(args.url)
    print(f"Server found at {server}")

    try:
        if args.clear:
            deleted = clear(server, args.key)
            print(f"Cleared {deleted} existing report(s).")
        if args.no_add:
            print("Done (clear only).")
            return 0

        counts = {"CRITICAL": 0, "URGENT": 0, "ROUTINE": 0}
        for sender, text in SAMPLES:
            row = post(
                server,
                args.key,
                {"message_id": str(uuid4()), "message": text, "sender_id": sender},
            )
            counts[row["priority"]] = counts.get(row["priority"], 0) + 1
            print(f"  + {row['id']}  {row['priority']:<8}  {text[:52]}")

        print("-" * 60)
        print(f"Added {len(SAMPLES)} reports: "
              f"{counts['CRITICAL']} critical, {counts['URGENT']} urgent, {counts['ROUTINE']} routine.")
        print("Open the dashboard and they will be there.")
        return 0
    except urllib.error.HTTPError as e:
        print(f"Server returned {e.code}: {e.read().decode(errors='replace')}", file=sys.stderr)
        print("Hint: is the API key correct? (use --key demo-key)", file=sys.stderr)
        return 1
    except urllib.error.URLError as e:
        print(f"Cannot reach {server}: {e.reason}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
