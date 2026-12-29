"""The lecturer's simple traffic-light decision rules, kept verbatim-simple.

    Red    -> STOP
    Yellow -> PREPARE TO STOP
    Green  -> GO
    anything else -> INVALID STATE reported
"""
from __future__ import annotations

_DECISIONS = {
    "red": ("STOP", "The signal is red. Vehicles must stop before the stop line."),
    "yellow": ("PREPARE TO STOP", "The signal is yellow (amber). Vehicles should prepare to stop unless already crossing."),
    "green": ("GO", "The signal is green. Vehicles may proceed with caution."),
}


def decide(signal: object) -> dict:
    """Return {'state', 'action', 'explanation', 'valid'} for any input."""
    if not isinstance(signal, str) or not signal.strip():
        return {"state": None, "action": "INVALID STATE", "valid": False,
                "explanation": f"Invalid signal input {signal!r}: expected 'red', 'yellow' or 'green'."}
    key = signal.strip().lower()
    if key == "amber":
        key = "yellow"
    if key in _DECISIONS:
        action, expl = _DECISIONS[key]
        return {"state": key.upper(), "action": action, "valid": True, "explanation": expl}
    return {"state": None, "action": "INVALID STATE", "valid": False,
            "explanation": f"Invalid signal state {signal!r}: expected 'red', 'yellow' or 'green'."}
