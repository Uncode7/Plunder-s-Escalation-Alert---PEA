from pathlib import Path

from app.ansiblex import AnsiblexLink
from app.navigation import HybridStep, plan_cyno_support_route, plan_gate_route_with_ansiblex
from app.teamwork import calculate_teamwork
from app.teamwork_ledger import TeamworkLedgerStore

ROOT = Path(__file__).resolve().parents[1]
LY = 9_460_000_000_000_000.0


def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def details(name: str, system_id: int, x_ly: float) -> tuple[str, dict[str, object]]:
    return name, {
        "id": system_id,
        "region": "Tenerifis",
        "position": [x_ly * LY, 0.0, 0.0],
        "security": -0.5,
    }


def members():
    return [
        {"id": "a", "name": "Alice", "active": True},
        {"id": "b", "name": "Bob", "active": True},
        {"id": "c", "name": "Carol", "active": True},
    ]


def escalations_for_run_one():
    return [
        {
            "id": "r1e1",
            "status": "completed",
            "payer_member_id": "a",
            "participants": ["a", "b"],
            "investment_millions": 100,
            "loot_millions": 400,
        }
    ]


def escalations_for_run_two():
    return [
        {
            "id": "r2e1",
            "status": "completed",
            "payer_member_id": "c",
            "participants": ["b", "c"],
            "investment_millions": 120,
            "loot_millions": 600,
        }
    ]


def test_teamwork_real_sale_is_one_global_pool_across_all_unpaid_runs(tmp_path: Path) -> None:
    store = TeamworkLedgerStore(tmp_path / "ledger.json", tmp_path / "backups")
    for name, escalation_rows in (
        ("Run 1", escalations_for_run_one()),
        ("Run 2", escalations_for_run_two()),
    ):
        store.archive_run(
            name=name,
            members=members(),
            escalations=escalation_rows,
            result=calculate_teamwork(members(), escalation_rows),
            minimum_loot_millions=220,
        )

    credits = store.outstanding_credit_history()
    assert {(row["run_name"], row["name"]) for row in credits} >= {
        ("Run 1", "Alice"),
        ("Run 1", "Bob"),
        ("Run 2", "Bob"),
        ("Run 2", "Carol"),
    }

    preview = store.outstanding_payout_preview(1_000_000_000)
    by_name = {row["name"]: row for row in preview}
    # Run 1 credit: Alice 200, Bob 200. Run 2: Bob 300, Carol 300.
    # Global pool therefore uses 200 / 500 / 300, not independent run batches.
    assert round(by_name["Alice"]["share_percent"], 6) == 20.0
    assert round(by_name["Bob"]["share_percent"], 6) == 50.0
    assert round(by_name["Carol"]["share_percent"], 6) == 30.0
    assert sum(int(row["payout_isk"]) for row in preview) == 1_000_000_000

    settlement = store.settle_outstanding_runs(net_sale_isk=1_000_000_000)
    assert len(settlement["run_ids"]) == 2
    assert store.unsettled_runs() == []
    # Immutable run/member credits remain available after settlement for audit.
    assert len(store.credit_history_rows(store.runs())) == 4


def test_history_ui_keeps_global_pool_default_with_optional_selected_run_settlement() -> None:
    widget = source("app/teamwork_widget.py")
    assert "outstanding_payout_preview" in widget
    assert "def settle_all_runs" in widget
    assert "def settle_selected_runs" in widget
    assert "credit_history_rows" in widget


def test_equal_length_gate_route_prefers_gate_over_ansiblex() -> None:
    graph = {
        "A": ["B"],
        "B": ["A"],
    }
    route = plan_gate_route_with_ansiblex(
        graph,
        [AnsiblexLink("paid", "A", "B")],
        "A",
        "B",
        use_ansiblex=True,
    )
    assert route is not None
    assert [step.kind for step in route.steps] == ["gate"]


def test_cyno_uses_pharolux_only_when_it_strictly_saves_steps() -> None:
    systems = dict([
        details("A", 30010001, 0.0),
        details("MID", 30010002, 3.0),
        details("B", 30010003, 6.0),
    ])
    graph = {
        "A": ["MID"],
        "MID": ["A", "B"],
        "B": ["MID"],
    }
    support = plan_cyno_support_route(
        graph,
        [],
        "A",
        [HybridStep("A", "B", "jump", 6.0)],
        system_details=systems,
        pharolux_beacons=[{
            "structure_id": 77,
            "name": "B Pharolux",
            "system": "B",
            "system_id": 30010003,
        }],
        maximum_range_ly=8.0,
        use_pharolux=True,
        allow_pharolux_bridge=True,
        nearby_step_limit=0,
    )
    assert [step.kind for step in support.steps] == ["bridge"]


def test_route_display_explicitly_shows_escalation_already_at_origin_first() -> None:
    main = source("app/main_window.py")
    assert "current_start_target" in main
    assert 'self.tr("route_current_escalation_stop", system=current_stop)' in main
    assert "ESCALATION JÁ NO SISTEMA ATUAL" in source("app/translations.py")


def test_gate_preference_policy_is_encoded_for_cyno_and_pharolux_ties() -> None:
    navigation = source("app/navigation.py")
    assert "prefer free ordinary gates over paid/special shortcuts" in navigation
    assert "len(chosen_pharolux[2]) < normal_cost" in navigation
    assert "route.total_steps, route.ansiblex_count, route.gate_count" in navigation


def test_version_is_081_for_runtime_and_build() -> None:
<<<<<<< HEAD
    assert '__version__ = "1.1.0"' in source("app/__init__.py")
    assert "PEARL/1.1.0" in source("app/universe.py")
    assert "PEARL/1.1.0" in source("app/killfeed.py")
    assert "PEARL/1.1.0" in source("app/map_live_data.py")
    assert "PEARL 1.1.0" in source("build_exe.bat")
=======
    assert '__version__ = "1.0.6"' in source("app/__init__.py")
    assert "PEARL/1.0.6" in source("app/universe.py")
    assert "PEARL/1.0.6" in source("app/killfeed.py")
    assert "PEARL/1.0.6" in source("app/map_live_data.py")
    assert "PEARL 1.0.6" in source("build_exe.bat")
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4


def test_shortest_route_keeps_an_escalation_at_the_origin_as_first_stop() -> None:
    graph = {
        "UALX": ["MID"],
        "MID": ["UALX", "3L3N"],
        "3L3N": ["MID"],
    }
    route = plan_gate_route_with_ansiblex(graph, [], "UALX", "3L3N", use_ansiblex=False)
    assert route is not None

    from app.navigation import plan_gate_multi_stop_route

    multi = plan_gate_multi_stop_route(
        graph,
        [],
        "UALX",
        ["UALX", "3L3N"],
        use_ansiblex=False,
    )
    assert multi is not None
    assert multi.targets[0] == "UALX"
    assert multi.target_route_indexes[0] == 0


def test_sequential_slice_preserves_zero_travel_current_escalation_for_display() -> None:
    main = source("app/main_window.py")
    assert '"current_start_target": current_start_target' in main
    assert "if index == start_index and target == current_system" in main
    assert "no pointless waypoint is" in main
