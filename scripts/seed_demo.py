#!/usr/bin/env python3
"""Seed the ResQMesh server with realistic demo incidents.

Usage (start the server first):
    python scripts/seed_demo.py                     # add ~10 sample incidents
    python scripts/seed_demo.py --clear             # clear DB then add samples
    python scripts/seed_demo.py --clear --no-add    # only clear
    python scripts/seed_demo.py --url http://192.168.1.5:8000 --key demo-key

Each incident is posted with a fresh UUID so re-running adds new rows (the
server dedupes on message_id but these are new each run). Simulated=True is
NOT set here: these are realistic *reports*, presented as received messages.
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request
from uuid import uuid4

SAMPLES = [
    ("GATEWAY-RELAY-7", "Two people are trapped on the second floor, water rising fast."),
    ("PHONE-4F2A", "Fire spreading through the market stalls near the east gate."),
    ("PHONE-9C11", "An elderly man is unconscious and not breathing."),
    ("PHONE-7B30", "Severe bleeding from a leg injury after the wall collapsed."),
    ("GATEWAY-RELAY-2", "Building collapse reported on 5th street, people possibly inside."),
    ("PHONE-A2D9", "Smoke filling the stairwell, we are evacuating now."),
    ("PHONE-C81E", "Flood water above the knees on the main road."),
    ("PHONE-31FA", "A child is stuck on the roof and cannot get down."),
    ("PHONE-55B7", "Minor: a few people are injured but walking, need bandages."),
    ("PHONE-0D4C", "No fire spreading here, we are safe, just checking in."),
    ("PHONE-6E90", "Supply drop point is set up, water and blankets available."),
    ("PHONE-8A12", "Road is clear near the school, no flooding."),
]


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
    parser = argparse.ArgumentParser(description="Seed ResQMesh demo incidents.")
    parser.add_argument("--url", default="http://localhost:8000", help="Server base URL")
    parser.add_argument("--key", default="demo-key", help="API key (X-API-Key)")
    parser.add_argument("--clear", action="store_true", help="Delete all incidents first")
    parser.add_argument("--no-add", action="store_true", help="Do not add samples (clear only)")
    args = parser.parse_args()

    try:
        if args.clear:
            deleted = clear(args.url, args.key)
            print(f"Cleared {deleted} incident(s).")
        if args.no_add:
            return 0

        for sender, text in SAMPLES:
            payload = {
                "message_id": str(uuid4()),
                "message": text,
                "sender_id": sender,
            }
            row = post(args.url, args.key, payload)
            print(f"  + {row['id']} {row['priority']:<8} {text[:50]}")
        print(f"Seeded {len(SAMPLES)} incidents at {args.url}.")
        return 0
    except urllib.error.HTTPError as e:
        print(f"Server returned {e.code}: {e.read().decode(errors='replace')}", file=sys.stderr)
        print("Hint: is the API key correct? (--key)", file=sys.stderr)
        return 1
    except urllib.error.URLError as e:
        print(f"Cannot reach server at {args.url}: {e.reason}", file=sys.stderr)
        print("Hint: start the server first with ./run.sh", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
