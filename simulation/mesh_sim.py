#!/usr/bin/env python3
"""SIMULATION ONLY — not radio relaying.

This script illustrates the *intended* future mesh design: a message travels
Sender -> Relay-A -> Relay-B -> Gateway over multiple hops, and higher-priority
messages are forwarded first. Nothing here touches Bluetooth or any real radio;
the "path" is computed on a fixed in-memory graph. It exists to explain the
concept in the demo, not to demonstrate delivery.

If networkx is installed it uses Dijkstra on a small graph. If not, it falls
back to a hardcoded path so the script still runs anywhere (no install needed).

Optional: with --post, each message is also sent to a running server with
``simulated: true`` so the dashboard shows it with a SIMULATED badge. Those
messages are single HTTP POSTs to the gateway — they do NOT actually traverse
the hops printed here.

Usage:
    python simulation/mesh_sim.py
    python simulation/mesh_sim.py --post --url http://localhost:8000 --key demo-key
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from heapq import heappop, heappush
from uuid import uuid4

PRIORITY_RANK = {"CRITICAL": 0, "URGENT": 1, "ROUTINE": 2}

# The illustrative network topology (fixed; no radios involved).
EDGES = [("Sender", "Relay-A"), ("Relay-A", "Relay-B"), ("Relay-B", "Gateway")]

SAMPLES = [
    ("RQ-101", "ROUTINE", "Supply drop point established, water available."),
    ("RQ-102", "CRITICAL", "Two people trapped under rubble, need rescue now."),
    ("RQ-103", "URGENT", "Smoke visible from the north stairwell."),
]


@dataclass(order=True)
class Packet:
    sort_key: tuple
    message_id: str = field(compare=False)
    priority: str = field(compare=False)
    text: str = field(compare=False, default="")
    path: list = field(compare=False, default_factory=list)


def _path() -> list[str]:
    """Shortest path Sender->Gateway, via networkx if available else hardcoded."""
    try:
        import networkx as nx  # optional

        graph = nx.Graph()
        graph.add_edges_from(EDGES)
        return list(nx.shortest_path(graph, "Sender", "Gateway"))
    except Exception:
        return ["Sender", "Relay-A", "Relay-B", "Gateway"]


def run_demo() -> list[dict]:
    path = _path()
    queue: list[Packet] = []
    for mid, priority, text in SAMPLES:
        heappush(queue, Packet((PRIORITY_RANK[priority], 0), mid, priority, text))

    out = []
    while queue:
        packet = heappop(queue)
        out.append(
            {
                "id": packet.message_id,
                "priority": packet.priority,
                "text": packet.text,
                "path": path,
                "hops": len(path) - 1,
                "simulated": True,
            }
        )
    return out


def post(url: str, key: str, item: dict) -> dict:
    payload = {
        "message_id": str(uuid4()),
        "message": item["text"],
        "sender_id": "SIM-RELAY",
        "simulated": True,
    }
    req = urllib.request.Request(
        url.rstrip("/") + "/api/messages/receive",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json", "X-API-Key": key},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        return json.loads(resp.read())


def main() -> int:
    parser = argparse.ArgumentParser(description="ResQMesh mesh SIMULATION (not real relaying).")
    parser.add_argument("--post", action="store_true", help="Also POST messages to the server (simulated=true)")
    parser.add_argument("--url", default="http://localhost:8000")
    parser.add_argument("--key", default="demo-key")
    args = parser.parse_args()

    print("=" * 66)
    print(" SIMULATION — conceptual multi-hop mesh, NOT radio/BLE relaying")
    print(" Paths below are computed on a fixed graph and printed for illustration.")
    print("=" * 66)
    results = run_demo()
    for item in results:
        print(
            f"  [{item['priority']:<8}] {item['id']}  "
            f"{' -> '.join(item['path'])}  ({item['hops']} hops, SIMULATED)"
        )

    if args.post:
        print("-" * 66)
        print(f" Posting {len(results)} message(s) to {args.url} with simulated=true ...")
        try:
            for item in results:
                row = post(args.url, args.key, item)
                print(f"  + {row['id']} {row['priority']:<8} simulated={row['simulated']}")
        except urllib.error.HTTPError as e:
            print(f" Server error {e.code}: {e.read().decode(errors='replace')}", file=sys.stderr)
            return 1
        except urllib.error.URLError as e:
            print(f" Cannot reach {args.url}: {e.reason}", file=sys.stderr)
            return 1
    print("=" * 66)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
