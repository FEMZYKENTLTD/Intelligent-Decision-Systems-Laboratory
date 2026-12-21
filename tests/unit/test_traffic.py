import pytest

from app.traffic.decision import decide
from app.traffic.simulator import Mode, PhaseConfig, SignalState, TrafficSimulator


@pytest.mark.parametrize("signal,action", [
    ("red", "STOP"), ("RED", "STOP"), ("yellow", "PREPARE TO STOP"),
    ("amber", "PREPARE TO STOP"), ("green", "GO"), (" Green ", "GO"),
])
def test_simple_decision_rules(signal, action):
    d = decide(signal)
    assert d["valid"] and d["action"] == action


@pytest.mark.parametrize("signal", ["purple", "", "   ", None, 123, "stop"])
def test_invalid_signal_reported(signal):
    d = decide(signal)
    assert not d["valid"] and d["action"] == "INVALID STATE"


def make_sim(**kw):
    return TrafficSimulator(PhaseConfig(**kw))


def test_initial_state_and_safety():
    sim = make_sim()
    assert sim.signals()["NS"] == SignalState.GREEN
    assert sim.signals()["EW"] == SignalState.RED
    assert sim.is_safe() and sim.action_for("NS") == "GO" and sim.action_for("EW") == "STOP"


def test_normal_transition_sequence_and_invariant():
    sim = make_sim(green_seconds=3, yellow_seconds=2, clearance_seconds=2)
    seen = []
    for _ in range(60):
        sim.tick(1)
        assert sim.is_safe(), "SAFETY VIOLATION: both directions moving"
        seen.append((sim.active_direction, sim.state.value))
    states = {s for _, s in seen}
    assert {"GREEN", "YELLOW", "ALL_RED"} <= states
    assert sim.cycle_count >= 2  # phases swapped repeatedly
    assert sim.signals()["NS"] != sim.signals()["EW"] or sim.state == SignalState.ALL_RED


def test_pause_resume():
    sim = make_sim(green_seconds=5)
    sim.pause()
    before = (sim.state, sim.countdown)
    sim.tick(10)
    assert (sim.state, sim.countdown) == before
    sim.resume()
    sim.tick(1)
    assert sim.countdown == before[1] - 1


def test_pedestrian_request_served_at_clearance():
    sim = make_sim(green_seconds=2, yellow_seconds=1, clearance_seconds=1)
    sim.request_pedestrian()
    assert sim.pedestrian_requested
    for _ in range(30):
        sim.tick(1)
        if sim.pedestrian_served_count:
            break
    assert sim.pedestrian_served_count == 1 and not sim.pedestrian_requested


def test_emergency_hold_is_safe_and_blocks_clock():
    sim = make_sim()
    sim.tick(2)
    sim.trigger_emergency()
    assert sim.state == SignalState.EMERGENCY
    assert sim.signals() == {"NS": SignalState.RED, "EW": SignalState.RED}
    sim.tick(100)
    assert sim.state == SignalState.EMERGENCY
    sim.clear_emergency()
    assert sim.state == SignalState.ALL_RED


def test_fault_flashing_and_recovery():
    sim = make_sim()
    sim.inject_fault()
    assert sim.state == SignalState.FLASHING
    assert sim.signals()["NS"] == SignalState.FLASHING
    sim.tick(50)  # clock blocked in fault
    assert sim.state == SignalState.FLASHING
    sim.clear_fault()
    assert sim.state == SignalState.ALL_RED and sim.is_safe()


def test_reset():
    sim = make_sim()
    sim.tick(20)
    sim.request_pedestrian()
    sim.reset()
    assert sim.active_direction == "NS" and sim.state == SignalState.GREEN
    assert not sim.pedestrian_requested and not sim.paused


def test_manual_mode():
    sim = make_sim(green_seconds=5)
    assert sim.manual_advance() is False  # AUTO mode: ignored
    sim.set_mode(Mode.MANUAL)
    sim.tick(100)  # clock does not run in manual
    assert sim.state == SignalState.GREEN
    assert sim.manual_advance() is True
    assert sim.state == SignalState.YELLOW
    sim.trigger_emergency()
    assert sim.manual_advance() is False  # blocked during emergency


def test_invalid_config_rejected():
    with pytest.raises(ValueError):
        PhaseConfig(green_seconds=0)
    with pytest.raises(ValueError):
        make_sim().tick(-1)
