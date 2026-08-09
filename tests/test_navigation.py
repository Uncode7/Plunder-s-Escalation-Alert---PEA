from app.navigation import (
    black_ops_range_ly,
    distance_ly,
    gate_route,
    plan_black_ops_route,
    plan_gate_multi_stop_route,
    plan_multi_stop_route,
)


LY = 9_460_000_000_000_000.0


def details(name: str, system_id: int, x_ly: float, security: float = -0.5) -> tuple[str, dict]:
    return name, {
        "id": system_id,
        "region": "Tenerifis",
        "position": [x_ly * LY, 0.0, 0.0],
        "security": security,
    }


def test_gate_route_and_direct_distance() -> None:
    systems = dict([
        details("A-AAA", 30000001, 0),
        details("B-BBB", 30000002, 1),
        details("C-CCC", 30000003, 2),
    ])
    graph = {"A-AAA": ["B-BBB"], "B-BBB": ["A-AAA", "C-CCC"], "C-CCC": ["B-BBB"]}
    assert gate_route(graph, "A-AAA", "C-CCC") == ("A-AAA", "B-BBB", "C-CCC")
    assert distance_ly(systems, "A-AAA", "C-CCC") == 2.0


def test_black_ops_range_uses_jdc_level() -> None:
    assert black_ops_range_ly(1) == 4.8
    assert black_ops_range_ly(5) == 8.0


def test_black_ops_planner_finds_minimum_jump_route() -> None:
    systems = dict([
        details("START", 30000001, 0, security=0.9),
        details("MID-1", 30000002, 6),
        details("MID-2", 30000003, 8),
        details("TARGET", 30000004, 15),
    ])
    route = plan_black_ops_route(systems, "START", "TARGET", 5)
    assert route is not None
    assert route.systems == ("START", "MID-2", "TARGET")
    assert route.jump_count == 2
    assert route.maximum_range_ly == 8.0


def test_multi_stop_route_chooses_fewer_jumps_and_marks_targets() -> None:
    systems = dict([
        details("START", 30000001, 0.0),
        details("A", 30000002, 3.0),
        details("B", 30000003, 6.0),
        details("C", 30000004, 9.0),
    ])
    route = plan_multi_stop_route(systems, "START", ["C", "A"], 0)
    assert route is not None
    assert route.targets == ("A", "C")
    assert route.systems == ("START", "A", "B", "C")
    assert route.target_route_indexes == (1, 3)


def test_jump_profiles_match_smt_max_ranges_at_jdc_five() -> None:
    from app.navigation import JUMP_PROFILES, jump_profile_range_ly

    expected = {
        "super_titan": 6.0,
        "carrier_dread_fax": 7.0,
        "command_carrier": 7.5,
        "black_ops": 8.0,
        "jump_freighter_rorqual": 10.0,
    }
    assert set(expected) == set(JUMP_PROFILES)
    for key, maximum in expected.items():
        assert jump_profile_range_ly(key, 5) == maximum


def test_hybrid_route_uses_ansiblex_without_spending_gate_budget() -> None:
    from app.ansiblex import AnsiblexLink
    from app.navigation import plan_hybrid_jump_route

    systems = dict([
        details("START", 30000001, 0.0),
        details("A", 30000002, 7.0),
        details("B", 30000003, 20.0),
        details("TARGET", 30000004, 27.0),
    ])
    route = plan_hybrid_jump_route(
        systems,
        {"A": [], "B": []},
        [AnsiblexLink("bridge", "A", "B")],
        "START",
        "TARGET",
        "black_ops",
        5,
        0,
    )
    assert route is not None
    assert [step.kind for step in route.steps] == ["jump", "ansiblex", "jump"]
    assert route.gate_count == 0
    assert route.jump_count == 2


def test_hybrid_route_respects_maximum_normal_gates() -> None:
    from app.ansiblex import AnsiblexLink
    from app.navigation import plan_hybrid_jump_route

    systems = dict([
        details("START", 30000001, 0.0),
        details("A", 30000002, 7.0),
        details("B", 30000003, 20.0),
        details("C", 30000004, 21.0, security=0.9),
        details("TARGET", 30000005, 29.0),
    ])
    graph = {"B": ["C"], "C": ["B"]}
    bridge = [AnsiblexLink("bridge", "A", "B")]
    assert plan_hybrid_jump_route(systems, graph, bridge, "START", "TARGET", maximum_gate_jumps=0) is None
    route = plan_hybrid_jump_route(systems, graph, bridge, "START", "TARGET", maximum_gate_jumps=1)
    assert route is not None
    assert [step.kind for step in route.steps] == ["jump", "ansiblex", "gate", "jump"]


def test_gate_route_with_ansiblex_prefers_bridge_and_respects_disabled_state() -> None:
    from app.ansiblex import AnsiblexLink
    from app.navigation import plan_gate_route_with_ansiblex

    graph = {
        "START": ["G1"],
        "G1": ["START", "G2"],
        "G2": ["G1", "TARGET"],
        "TARGET": ["G2"],
    }
    active = [AnsiblexLink("active", "START", "TARGET")]
    route = plan_gate_route_with_ansiblex(graph, active, "START", "TARGET")
    assert route is not None
    assert route.systems == ("START", "TARGET")
    assert [step.kind for step in route.steps] == ["ansiblex"]
    assert route.gate_count == 0

    disabled = [AnsiblexLink("disabled", "START", "TARGET", enabled=False)]
    route = plan_gate_route_with_ansiblex(graph, disabled, "START", "TARGET")
    assert route is not None
    assert route.systems == ("START", "G1", "G2", "TARGET")
    assert route.gate_count == 3


def test_hybrid_multi_stop_gate_limit_is_total_for_the_whole_plan() -> None:
    from app.ansiblex import AnsiblexLink
    from app.navigation import plan_hybrid_multi_stop_route

    systems = dict([
        details("START", 30000001, 0.0),
        details("A", 30000002, 7.0),
        details("B", 30000003, 20.0),
        details("C", 30000004, 21.0, security=0.9),
        details("T1", 30000005, 29.0),
        details("D", 30000006, 36.0),
        details("E", 30000007, 49.0),
        details("F", 30000008, 50.0, security=0.9),
        details("T2", 30000009, 58.0),
    ])
    graph = {"B": ["C"], "C": ["B"], "E": ["F"], "F": ["E"]}
    bridges = [
        AnsiblexLink("one", "A", "B"),
        AnsiblexLink("two", "D", "E"),
    ]
    assert plan_hybrid_multi_stop_route(
        systems, graph, bridges, "START", ["T1", "T2"],
        maximum_gate_jumps=1,
    ) is None
    route = plan_hybrid_multi_stop_route(
        systems, graph, bridges, "START", ["T1", "T2"],
        maximum_gate_jumps=2,
    )
    assert route is not None
    assert route.gate_count == 2


def test_legacy_multi_stop_greedy_path_handles_more_than_ten_targets() -> None:
    systems = dict([details("START", 30000001, 0.0)])
    destinations = []
    for index in range(1, 12):
        name = f"T{index}"
        destinations.append(name)
        systems[name] = details(name, 30000001 + index, float(index) * 0.5)[1]
    route = plan_multi_stop_route(systems, "START", destinations, 5)
    assert route is not None
    assert set(route.targets) == set(destinations)


def test_hybrid_multi_stop_honors_optional_final_escalation() -> None:
    from app.navigation import plan_hybrid_multi_stop_route

    systems = dict([
        details("START", 30000101, 0.0),
        details("A", 30000102, 1.0),
        details("B", 30000103, 2.0),
        details("C", 30000104, 3.0),
    ])
    route = plan_hybrid_multi_stop_route(
        systems,
        {},
        [],
        "START",
        ["A", "B", "C"],
        maximum_gate_jumps=0,
        use_ansiblex=False,
        final_destination="B",
    )
    assert route is not None
    assert route.targets[-1] == "B"
    assert set(route.targets) == {"A", "B", "C"}


def test_gate_multi_stop_route_honors_final_destination_and_uses_ansiblex() -> None:
    from app.ansiblex import AnsiblexLink

    graph = {
        "START": ["A"],
        "A": ["START", "B"],
        "B": ["A", "C"],
        "C": ["B"],
    }
    route = plan_gate_multi_stop_route(
        graph,
        [AnsiblexLink("shortcut", "START", "B")],
        "START",
        ["A", "B", "C"],
        use_ansiblex=True,
        final_destination="A",
    )
    assert route is not None
    assert route.targets[-1] == "A"
    assert set(route.targets) == {"A", "B", "C"}
    assert route.ansiblex_count >= 1


def test_cyno_support_route_travels_ahead_by_gates_without_pharolux() -> None:
    from app.navigation import HybridStep, plan_cyno_support_route

    graph = {
        "UALX-3": ["MID"],
        "MID": ["UALX-3", "H-HWQR"],
        "H-HWQR": ["MID"],
    }
    support = plan_cyno_support_route(
        graph,
        [],
        "UALX-3",
        [HybridStep("UALX-3", "H-HWQR", "jump", 6.0)],
        use_ansiblex=True,
    )
    assert support.systems == ("UALX-3", "MID", "H-HWQR")
    assert [step.kind for step in support.steps] == ["gate", "gate"]
    assert support.bridge_count == 0
    assert support.gate_count == 2
    assert support.available is True
    assert support.segments[0].role == "travel_ahead_to_cyno_waypoint"
    assert support.segments[0].black_ops_kind == "jump"


def test_cyno_support_prefers_free_gate_when_pharolux_only_ties() -> None:
    from app.navigation import HybridStep, plan_cyno_support_route

    systems = dict([
        details("UALX-3", 30001001, 0.0),
        details("H-HWQR", 30001002, 6.0),
    ])
    graph = {"UALX-3": ["H-HWQR"], "H-HWQR": ["UALX-3"]}
    support = plan_cyno_support_route(
        graph,
        [],
        "UALX-3",
        [HybridStep("UALX-3", "H-HWQR", "jump", 6.0)],
        use_ansiblex=True,
        system_details=systems,
        pharolux_beacons=[{
            "structure_id": 99,
            "name": "Destination Pharolux",
            "system": "H-HWQR",
            "system_id": 30001002,
        }],
        maximum_range_ly=8.0,
        use_pharolux=True,
        allow_pharolux_bridge=True,
        nearby_step_limit=0,
    )
    assert support.systems == ("UALX-3", "H-HWQR")
    # Equal travel length: ordinary gate wins over a paid bridge.
    assert [step.kind for step in support.steps] == ["gate"]
    assert support.bridge_count == 0
    assert support.gate_count == 1
    assert support.available is True
    assert support.segments[0].role == "travel_ahead_to_cyno_waypoint"


def test_cyno_support_does_not_use_pharolux_bridge_for_non_bridge_ship() -> None:
    from app.navigation import HybridStep, plan_cyno_support_route

    systems = dict([
        details("UALX-3", 30001001, 0.0),
        details("H-HWQR", 30001002, 6.0),
    ])
    graph = {"UALX-3": ["H-HWQR"], "H-HWQR": ["UALX-3"]}
    support = plan_cyno_support_route(
        graph,
        [],
        "UALX-3",
        [HybridStep("UALX-3", "H-HWQR", "jump", 6.0)],
        use_ansiblex=True,
        system_details=systems,
        pharolux_beacons=[{
            "structure_id": 99,
            "name": "Destination Pharolux",
            "system": "H-HWQR",
            "system_id": 30001002,
        }],
        maximum_range_ly=8.0,
        use_pharolux=True,
        allow_pharolux_bridge=False,
        nearby_step_limit=0,
    )
    assert [step.kind for step in support.steps] == ["gate"]
    assert support.bridge_count == 0


def test_cyno_support_route_travels_black_ops_gate_and_ansiblex_steps_together() -> None:
    from app.navigation import HybridStep, plan_cyno_support_route

    steps = [
        HybridStep("A", "B", "gate"),
        HybridStep("B", "C", "ansiblex", 0.0, "bridge"),
    ]
    support = plan_cyno_support_route({}, [], "A", steps, use_ansiblex=True)
    assert support.systems == ("A", "B", "C")
    assert [step.kind for step in support.steps] == ["gate", "ansiblex"]
    assert [segment.role for segment in support.segments] == [
        "travel_together",
        "travel_together",
    ]


def test_pharolux_shortcut_is_tied_to_black_ops_jump_leg_and_near_waypoint() -> None:
    from app.navigation import HybridStep, pharolux_support_options

    systems = dict([
        details("H-HWQR", 30001001, 0.0),
        details("I-LYTR", 30001002, 6.0),
        details("ABE-M2", 30001003, 5.5),
        details("TOO-FAR", 30001004, 12.0),
    ])
    graph = {
        "ABE-M2": ["I-LYTR"],
        "I-LYTR": ["ABE-M2"],
        "TOO-FAR": ["I-LYTR"],
    }
    options = pharolux_support_options(
        systems,
        graph,
        [],
        [HybridStep("H-HWQR", "I-LYTR", "jump", 6.0)],
        [
            {"structure_id": 11, "name": "Near Pharolux", "system": "ABE-M2", "system_id": 30001003},
            {"structure_id": 12, "name": "Far Pharolux", "system": "TOO-FAR", "system_id": 30001004},
        ],
        maximum_range_ly=8.0,
        nearby_step_limit=2,
    )
    assert len(options) == 1
    option = options[0]
    assert option["jump_from"] == "H-HWQR"
    assert option["waypoint"] == "I-LYTR"
    assert option["system"] == "ABE-M2"
    assert option["distance"] == 1
    assert option["gate_count"] == 1
    assert option["bridge_distance_ly"] == 5.5


def test_pharolux_exact_waypoint_is_best_possible_shortcut() -> None:
    from app.navigation import HybridStep, pharolux_support_options

    systems = dict([
        details("UALX-3", 30002001, 0.0),
        details("H-HWQR", 30002002, 7.0),
    ])
    options = pharolux_support_options(
        systems,
        {},
        [],
        [HybridStep("UALX-3", "H-HWQR", "jump", 7.0)],
        [{"structure_id": 21, "name": "H-H Pharolux", "system": "H-HWQR", "system_id": 30002002}],
        maximum_range_ly=8.0,
        nearby_step_limit=2,
    )
    assert len(options) == 1
    assert options[0]["exact_waypoint"] is True
    assert options[0]["distance"] == 0
    assert options[0]["cyno_route"] == ["H-HWQR"]


def test_cyno_support_marks_disconnected_jump_waypoint_unavailable() -> None:
    from app.navigation import HybridStep, plan_cyno_support_route

    support = plan_cyno_support_route(
        {"A": [], "B": []},
        [],
        "A",
        [HybridStep("A", "B", "jump", 4.0)],
        use_ansiblex=True,
    )
    assert support.available is False
    assert support.bridge_count == 0
    assert support.steps == ()
    assert len(support.unavailable_segments) == 1
    assert support.unavailable_segments[0].role == "unreachable_cyno_waypoint"
