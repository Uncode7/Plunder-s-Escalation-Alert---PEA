from app.route_integrity import (
    audit_route_payload,
    jump_destinations,
    normalize_route_payload,
    systems_from_steps,
)


def test_systems_from_steps_requires_one_continuous_chain() -> None:
    assert systems_from_steps([
        {"from": "a", "to": "b", "kind": "jump"},
        {"from": "b", "to": "c", "kind": "gate"},
    ]) == ["A", "B", "C"]
    assert systems_from_steps([
        {"from": "A", "to": "B", "kind": "jump"},
        {"from": "X", "to": "C", "kind": "jump"},
    ]) == []


def test_normalizer_makes_declared_black_ops_route_match_animated_steps() -> None:
    payload = {
        "source": "temporary_route",
        "steps": [
            {"from": "A", "to": "B", "kind": "jump", "distance_ly": 3.0},
            {"from": "B", "to": "C", "kind": "gate"},
        ],
        "black_ops_steps": [
            {"from": "A", "to": "B", "kind": "jump", "distance_ly": 3.0},
            {"from": "B", "to": "C", "kind": "gate"},
        ],
        "black_ops_route": ["A", "WRONG", "C"],
        "jump_route": ["A", "WRONG", "C"],
    }
    normalized, report = normalize_route_payload(payload)
    assert "black-ops-systems-vs-steps" in report.issues
    assert normalized["black_ops_route"] == ["A", "B", "C"]
    assert normalized["jump_route"] == ["A", "B", "C"]


def test_normalizer_keeps_black_ops_and_cyno_chains_independent() -> None:
    payload = {
        "source": "temporary_route",
        "steps": [
            {"from": "A", "to": "B", "kind": "jump"},
            {"from": "B", "to": "C", "kind": "jump"},
        ],
        "cyno_steps": [
            {"from": "X", "to": "Y", "kind": "gate"},
            {"from": "Y", "to": "B", "kind": "gate"},
            {"from": "B", "to": "Z", "kind": "gate"},
            {"from": "Z", "to": "C", "kind": "gate"},
        ],
        "black_ops_route": ["A", "B", "C"],
        "cyno_route": ["X", "Y", "B", "Z", "C"],
    }
    normalized, report = normalize_route_payload(payload)
    assert not report.issues
    assert normalized["black_ops_route"] == ["A", "B", "C"]
    assert normalized["cyno_route"] == ["X", "Y", "B", "Z", "C"]


def test_cyno_light_waypoints_are_exactly_jump_destinations() -> None:
    steps = [
        {"from": "A", "to": "B", "kind": "jump"},
        {"from": "B", "to": "C", "kind": "gate"},
        {"from": "C", "to": "D", "kind": "ansiblex"},
        {"from": "D", "to": "E", "kind": "jump"},
    ]
    assert jump_destinations(steps) == ["B", "E"]
    report = audit_route_payload({"steps": steps, "black_ops_route": ["A", "B", "C", "D", "E"]})
    assert report.cyno_light_waypoints == ("B", "E")
