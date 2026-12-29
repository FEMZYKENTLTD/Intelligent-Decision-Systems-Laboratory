"""Two-direction traffic signal simulator - a safe finite-state machine.

Directions: North-South (NS) and East-West (EW).  Safety invariant:
**NS and EW are never simultaneously permitted to move.**

State machine per direction:  GREEN -> YELLOW -> ALL_RED (clearance) ->
RED (waiting) -> GREEN ...  A flashing-amber FAULT state and a held
EMERGENCY (all-red) state override normal operation and are always safe.

This is educational simulation software. It is NOT certified road
infrastructure control software and must never be used on real roads.
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from enum import Enum

DISCLAIMER = ("EDUCATIONAL SIMULATION ONLY - this is not certified road "
              "infrastructure control software and must never control real signals.")


class SignalState(str, Enum):
    GREEN = "GREEN"
    YELLOW = "YELLOW"
    RED = "RED"
    ALL_RED = "ALL_RED"      # clearance interval between phases
    FLASHING = "FLASHING"    # fault mode (flashing amber)
    EMERGENCY = "EMERGENCY"  # held all-red


class Mode(str, Enum):
    AUTO = "AUTO"
    MANUAL = "MANUAL"


# Safe normal sequence (per phase): GREEN -> YELLOW -> ALL_RED -> other GREEN
_NEXT_NORMAL = {
    SignalState.GREEN: SignalState.YELLOW,
    SignalState.YELLOW: SignalState.ALL_RED,
    SignalState.ALL_RED: "SWAP",  # resolved to the other direction's GREEN
}


@dataclass
class PhaseConfig:
    green_seconds: int = 12
    yellow_seconds: int = 3
    clearance_seconds: int = 2  # all-red safety interval

    def __post_init__(self):
        for name, val in [("green_seconds", self.green_seconds),
                          ("yellow_seconds", self.yellow_seconds),
                          ("clearance_seconds", self.clearance_seconds)]:
            if not isinstance(val, (int, float)) or isinstance(val, bool) or val <= 0:
                raise ValueError(f"{name} must be a positive number, got {val!r}.")


@dataclass
class SignalEvent:
    timestamp: str
    message: str
    kind: str = "info"  # info | warning | danger | pedestrian | emergency | fault


@dataclass
class TrafficSimulator:
    config: PhaseConfig = field(default_factory=PhaseConfig)
    mode: Mode = Mode.AUTO

    # runtime state
    active_direction: str = "NS"           # which direction is being served
    _state: SignalState = SignalState.GREEN
    _elapsed: float = 0.0                  # seconds spent in current state
    paused: bool = False
    pedestrian_requested: bool = False
    pedestrian_served_count: int = 0
    emergency_active: bool = False
    fault_active: bool = False
    _manual_target: SignalState | None = None
    _history: list[SignalEvent] = field(default_factory=list)
    _cycle_count: int = 0

    def __post_init__(self):
        self._log(f"Simulator initialised: {self.active_direction} GREEN "
                  f"({self.config.green_seconds}s), mode={self.mode.value}.", "info")

    # ------------------------------------------------------------------ #
    def _log(self, message: str, kind: str = "info"):
        self._history.append(SignalEvent(time.strftime("%H:%M:%S"), message, kind))
        if len(self._history) > 200:
            self._history = self._history[-200:]

    # -- computed views ------------------------------------------------- #
    @property
    def state(self) -> SignalState:
        if self.fault_active:
            return SignalState.FLASHING
        if self.emergency_active:
            return SignalState.EMERGENCY
        return self._state

    @property
    def duration_in_state(self) -> int:
        return {SignalState.GREEN: self.config.green_seconds,
                SignalState.YELLOW: self.config.yellow_seconds,
                SignalState.ALL_RED: self.config.clearance_seconds}.get(
                    self._state, self.config.clearance_seconds)

    @property
    def countdown(self) -> int:
        if self.state in (SignalState.FLASHING, SignalState.EMERGENCY):
            return 0
        return max(0, int(self.duration_in_state - self._elapsed))

    @property
    def next_state_label(self) -> str:
        if self.fault_active:
            return "FLASHING (fault - operator action required)"
        if self.emergency_active:
            return "EMERGENCY HOLD (all red)"
        if self._state == SignalState.GREEN:
            return f"YELLOW after {self.countdown}s"
        if self._state == SignalState.YELLOW:
            return f"ALL-RED clearance after {self.countdown}s"
        other = "EW" if self.active_direction == "NS" else "NS"
        return f"{other} GREEN after {self.countdown}s clearance"

    def signals(self) -> dict[str, SignalState]:
        """Current lamp state per direction. Never both non-red."""
        st = self.state
        if st == SignalState.FLASHING:
            return {"NS": SignalState.FLASHING, "EW": SignalState.FLASHING}
        if st == SignalState.EMERGENCY or st == SignalState.ALL_RED:
            return {"NS": SignalState.RED, "EW": SignalState.RED}
        other = "EW" if self.active_direction == "NS" else "NS"
        return {self.active_direction: st, other: SignalState.RED}

    def action_for(self, direction: str) -> str:
        lamp = self.signals()[direction]
        return {SignalState.GREEN: "GO", SignalState.YELLOW: "PREPARE TO STOP",
                SignalState.RED: "STOP", SignalState.FLASHING: "PROCEED WITH CAUTION (fault)",
                SignalState.EMERGENCY: "STOP (emergency)",
                SignalState.ALL_RED: "STOP"}.get(lamp, "STOP")

    def is_safe(self) -> bool:
        """Safety invariant check: never both directions GO/YELLOW."""
        lamps = self.signals().values()
        moving = [l for l in lamps if l in (SignalState.GREEN, SignalState.YELLOW)]
        return len(moving) <= 1

    @property
    def history(self) -> list[SignalEvent]:
        return list(self._history)

    # ------------------------------------------------------------------ #
    # simulation clock
    def tick(self, seconds: float = 1.0) -> None:
        """Advance the simulation clock (auto mode; no-op when paused/manual/holds)."""
        if seconds < 0:
            raise ValueError("seconds must be >= 0")
        if self.paused or self.mode == Mode.MANUAL or self.emergency_active or self.fault_active:
            return
        remaining = float(seconds)
        while remaining > 0:
            step = min(remaining, self.duration_in_state - self._elapsed)
            self._elapsed += step
            remaining -= step
            if self._elapsed >= self.duration_in_state:
                self._advance()
                if self.paused:
                    break

    def _advance(self):
        prev = self._state
        self._elapsed = 0.0
        if prev == SignalState.GREEN:
            self._state = SignalState.YELLOW
            self._log(f"{self.active_direction} GREEN -> YELLOW ({self.config.yellow_seconds}s).", "info")
            # A pedestrian request is served by extending into clearance walk:
            if self.pedestrian_requested:
                self._log("Pedestrian request pending - will be served during the coming all-red clearance.", "pedestrian")
        elif prev == SignalState.YELLOW:
            self._state = SignalState.ALL_RED
            self._log(f"{self.active_direction} YELLOW -> ALL-RED clearance ({self.config.clearance_seconds}s). "
                      "All directions stopped for safety.", "warning")
        elif prev == SignalState.ALL_RED:
            self.active_direction = "EW" if self.active_direction == "NS" else "NS"
            self._state = SignalState.GREEN
            self._cycle_count += 1
            served = ""
            if self.pedestrian_requested:
                self.pedestrian_requested = False
                self.pedestrian_served_count += 1
                served = " Pedestrian crossing served during clearance."
            self._log(f"Phase swap complete: {self.active_direction} GREEN "
                      f"({self.config.green_seconds}s). Cycle #{self._cycle_count}.{served}",
                      "pedestrian" if served else "info")

    # ------------------------------------------------------------------ #
    # controls
    def pause(self):
        self.paused = True
        self._log("Simulation PAUSED by operator.", "warning")

    def resume(self):
        self.paused = False
        self._log("Simulation RESUMED.", "info")

    def set_mode(self, mode) -> None:
        mode = Mode(mode) if not isinstance(mode, Mode) else mode
        self.mode = mode
        self._log(f"Operating mode set to {mode.value}.", "info")

    def manual_advance(self) -> bool:
        """In MANUAL mode, operator steps to the next safe state."""
        if self.mode != Mode.MANUAL:
            self._log("Manual advance ignored: simulator is in AUTO mode.", "warning")
            return False
        if self.emergency_active or self.fault_active:
            self._log("Manual advance blocked: emergency/fault hold is active (safe state).", "danger")
            return False
        self._advance()
        return True

    def request_pedestrian(self):
        if not self.pedestrian_requested:
            self.pedestrian_requested = True
            self._log("Pedestrian crossing REQUESTED (button pressed). Will be served at next all-red clearance.", "pedestrian")

    def trigger_emergency(self):
        self.emergency_active = True
        self.pedestrian_requested = False
        self._log("EMERGENCY MODE activated: all directions held at RED (safest state).", "emergency")

    def clear_emergency(self):
        if self.fault_active:
            self._log("Cannot clear emergency while a fault is active.", "danger")
            return
        self.emergency_active = False
        self._state = SignalState.ALL_RED
        self._elapsed = 0.0
        self._log("Emergency cleared: entering ALL-RED clearance before normal service resumes.", "info")

    def inject_fault(self):
        self.fault_active = True
        self.emergency_active = False
        self._log("FAULT DETECTED: lamps failed safe to FLASHING AMBER. Operator intervention required.", "fault")

    def clear_fault(self):
        self.fault_active = False
        self._state = SignalState.ALL_RED
        self._elapsed = 0.0
        self._log("Fault cleared: entering ALL-RED clearance before normal service resumes.", "info")

    def reset(self):
        self.active_direction = "NS"
        self._state = SignalState.GREEN
        self._elapsed = 0.0
        self.paused = False
        self.pedestrian_requested = False
        self.emergency_active = False
        self.fault_active = False
        self._cycle_count = 0
        self._log("System RESET to initial state (NS GREEN).", "warning")

    @property
    def cycle_count(self) -> int:
        return self._cycle_count

    def snapshot(self) -> dict:
        sigs = self.signals()
        return {
            "state": self.state.value, "mode": self.mode.value, "paused": self.paused,
            "active_direction": self.active_direction,
            "ns_lamp": sigs["NS"].value, "ew_lamp": sigs["EW"].value,
            "ns_action": self.action_for("NS"), "ew_action": self.action_for("EW"),
            "countdown": self.countdown, "next_state": self.next_state_label,
            "pedestrian_requested": self.pedestrian_requested,
            "pedestrian_served": self.pedestrian_served_count,
            "emergency": self.emergency_active, "fault": self.fault_active,
            "safe": self.is_safe(), "cycles": self._cycle_count,
            "history": [f"{e.timestamp}  {e.message}" for e in self._history],
            "disclaimer": DISCLAIMER,
        }
