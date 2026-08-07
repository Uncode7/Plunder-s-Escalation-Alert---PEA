from app.intel import evaluate_intel_message
from app.killfeed import RegionalLoss, deduplicate_losses, positive_contact_ids
from app.navigation import plan_hybrid_multi_stop_route


LY = 9_460_000_000_000_000.0


def _system(system_id: int, x_ly: float) -> dict[str, object]:
    return {
        "id": system_id,
        "region": "Test",
        "position": [x_ly * LY, 0.0, 0.0],
        "security": -0.5,
    }


def test_large_battle_feed_is_bounded_and_deduplicated() -> None:
    rows = [
        RegionalLoss(
            killmail_id=index % 350 + 1,
            timestamp=f"2026-08-04T10:{index % 60:02d}:00Z",
            solar_system_id=30000001,
            ship_type_id=670,
            character_id=index + 1,
            corporation_id=20,
            alliance_id=30,
            total_value=float(index),
        )
        for index in range(1000)
    ]
    result = deduplicate_losses(rows, limit=200)
    assert len(result) == 200
    assert len({item.killmail_id for item in result}) == 200


def test_unknown_affiliation_is_not_promoted_to_blue() -> None:
    characters, corporations, alliances = positive_contact_ids([
        {"contact_id": 100, "contact_type": "corporation", "standing": 0.0},
        {"contact_id": 200, "contact_type": "alliance", "standing": -5.0},
    ])
    assert characters == set()
    assert corporations == set()
    assert alliances == set()


def test_intel_classifications_do_not_cross_trigger_rules() -> None:
    systems = {"A", "B"}
    danger = {"A"}
    ignored = evaluate_intel_message(
        "status hostile A", systems, danger,
        triggers=("hostile",), ignore_markers=("status",),
    )
    clear = evaluate_intel_message(
        "A clr", systems, danger,
        triggers=("hostile",), clear_markers=("clr",),
    )
    always = evaluate_intel_message(
        "capital ping B", systems, danger,
        triggers=("hostile",), always_markers=("capital ping",),
    )
    assert ignored.ignored and not ignored.should_alert
    assert clear.clear and not clear.should_alert
    assert always.always_trigger and always.should_alert


def test_final_escalation_remains_last_without_losing_other_targets() -> None:
    systems = {
        "START": _system(30000001, 0),
        "A": _system(30000002, 1),
        "B": _system(30000003, 2),
        "C": _system(30000004, 3),
    }
    route = plan_hybrid_multi_stop_route(
        systems, {}, [], "START", ["A", "B", "C"],
        maximum_gate_jumps=0, use_ansiblex=False, final_destination="A",
    )
    assert route is not None
    assert route.targets[-1] == "A"
    assert set(route.targets) == {"A", "B", "C"}
