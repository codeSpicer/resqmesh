#!/usr/bin/env python3
"""Interactive triage CLI. Advisory only; see backend/app/classifier.py.

Run from the repo root:  python ai/triage.py
"""
import sys
from pathlib import Path

# Make `backend` importable as a package root regardless of CWD.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from app.classifier import classify  # noqa: E402


if __name__ == "__main__":
    while True:
        try:
            text = input("Emergency description (q to quit): ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if text.lower() == "q":
            break
        if not text:
            continue
        print(classify(text))
