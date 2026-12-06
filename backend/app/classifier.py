"""Transparent rule-based triage. Advisory only; a human must verify every report.

Matching rules:
- Word-boundary matching, so "sunburn" does not match "burn" and "flooding of
  emails" does not match "flood" as a metaphor (see benign markers below).
- Basic negation: a keyword preceded (in the same clause) by no/not/without/...
  is ignored, e.g. "no fire spreading, we are safe" and "not injured".
- Metaphorical uses of flood/flooding are suppressed when benign context markers
  (email, inbox, newsletter, notification, spam) appear in the text.

The function returns the matched keywords as ``keywords`` and a human-readable
``reason`` string. No ML model is involved; see docs/architecture.md.
"""
from __future__ import annotations

import re
from typing import Iterable

CRITICAL_KEYWORDS = (
    "trapped",
    "trapped under",
    "unconscious",
    "not breathing",
    "no pulse",
    "severe bleeding",
    "collapsed",
    "building collapse",
    "child missing",
    "missing child",
    "fire spreading",
    "cardiac arrest",
    "drowning",
    "electrocuted",
    "stampede",
)
URGENT_KEYWORDS = (
    "injured",
    "medical help",
    "smoke",
    "flood",
    "flooding",
    "rising water",
    "stuck",
    "burn",
    "burning",
    "bleeding",
    "evacuate",
    "gas leak",
    "aftershock",
    "fire",
)

# Words that turn a nearby mention into a negated mention.
NEGATOR_WORDS = frozenset(
    {
        "no",
        "not",
        "without",
        "never",
        "isn't",
        "isnt",
        "aren't",
        "arent",
        "don't",
        "dont",
        "doesn't",
        "doesnt",
        "didn't",
        "didnt",
    }
)
# When these appear, metaphorical uses of the words below are not escalated.
BENIGN_MARKERS_RE = re.compile(r"\b(emails?|inbox|newsletter|notifications?|spam)\b", re.IGNORECASE)
METAPHOR_KEYWORDS = frozenset({"flood", "flooding"})


def _compile(keywords: Iterable[str]) -> list[tuple[str, re.Pattern[str]]]:
    compiled = []
    for keyword in keywords:
        # Multi-word phrases allow flexible whitespace/hyphen between words.
        pattern = r"\b" + re.escape(keyword).replace(r"\ ", r"[\s\-]+") + r"\b"
        compiled.append((keyword, re.compile(pattern, re.IGNORECASE)))
    return compiled


_CRITICAL_RE = _compile(CRITICAL_KEYWORDS)
_URGENT_RE = _compile(URGENT_KEYWORDS)


def _is_negated(text: str, start: int) -> bool:
    """True if the ~3 words before ``start`` (same clause) contain a negator."""
    prefix = text[max(0, start - 40):start]
    # Only look inside the current clause so "no water, people trapped" keeps "trapped".
    prefix = re.split(r"[.,;:!?]", prefix)[-1]
    words = re.findall(r"[a-z']+", prefix.lower())
    return any(word in NEGATOR_WORDS for word in words[-3:])


def _matches(text: str, compiled: list[tuple[str, re.Pattern[str]]], benign: bool) -> list[str]:
    found: list[str] = []
    for keyword, regex in compiled:
        for match in regex.finditer(text):
            if _is_negated(text, match.start()):
                continue
            if keyword in METAPHOR_KEYWORDS and benign:
                continue
            found.append(keyword)
            break
    return found


def classify(text: str) -> dict:
    """Return {priority, confidence, keywords, reason} for an emergency report."""
    cleaned = (text or "").strip()
    benign = bool(BENIGN_MARKERS_RE.search(cleaned))

    critical = _matches(cleaned, _CRITICAL_RE, benign)
    urgent = [] if critical else _matches(cleaned, _URGENT_RE, benign)

    if critical:
        priority, base_confidence, matched = "CRITICAL", 0.86, critical
    elif urgent:
        priority, base_confidence, matched = "URGENT", 0.72, urgent
    else:
        return {
            "priority": "ROUTINE",
            "confidence": 0.55,
            "keywords": [],
            "reason": "No high-risk keyword matched",
        }

    # Preserve order while de-duplicating, then nudge confidence upward per extra hit.
    keywords = list(dict.fromkeys(matched))
    confidence = round(min(0.95, base_confidence + 0.02 * (len(keywords) - 1)), 2)
    return {
        "priority": priority,
        "confidence": confidence,
        "keywords": keywords,
        "reason": ", ".join(keywords),
    }
