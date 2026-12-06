"""Transparent offline baseline triage. Human review is always required."""
CRITICAL = ("trapped", "unconscious", "not breathing", "severe bleeding", "collapsed", "child missing", "fire spreading", "building collapse")
URGENT = ("injured", "medical help", "smoke", "flood", "rising water", "stuck", "burn", "bleeding", "evacuate")

def classify(text: str) -> dict:
    t = (text or "").lower()
    if any(k in t for k in CRITICAL):
        return {"priority": "CRITICAL", "confidence": 0.86, "reason": "Matched high-risk emergency phrase; verify with responder"}
    if any(k in t for k in URGENT):
        return {"priority": "URGENT", "confidence": 0.72, "reason": "Matched urgent-risk phrase; verify with responder"}
    return {"priority": "ROUTINE", "confidence": 0.55, "reason": "No high-risk phrase matched; manual review recommended"}
