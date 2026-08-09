from app.map_live_data import (
    normalize_eve_scout_connections,
    normalize_skyhooks,
    normalize_sovereignty,
    normalize_system_jumps,
    normalize_system_kills,
)

NAMES = {30000001: "UALX-3", 30000002: "3L3N-X", 30000003: "ZD1-Z2"}


def test_kills_and_jumps_are_mapped_by_system_id():
    kills = normalize_system_kills([
        {"system_id": 30000001, "npc_kills": 120, "ship_kills": 7, "pod_kills": 2}
    ], NAMES)
    jumps = normalize_system_jumps([{"system_id": 30000001, "ship_jumps": 55}], NAMES)
    assert kills["UALX-3"]["npc_kills"] == 120
    assert kills["UALX-3"]["ship_kills"] == 7
    assert jumps["UALX-3"] == 55


def test_sovereignty_accepts_current_style_fields():
    payload = [{
        "system_id": 30000002,
        "alliance_id": 99000001,
        "activity_defense_multiplier": 4.7,
        "military_index": 5.0,
        "industry_index": 3.2,
        "strategic_index": 4.1,
    }]
    result, owners = normalize_sovereignty(payload, NAMES)
    assert owners == {99000001}
    assert result["3L3N-X"]["adm"] == 4.7
    assert result["3L3N-X"]["indexes"]["military"] == 5.0


def test_raidable_skyhooks_group_by_system_and_keep_window():
    payload = [{
        "solar_system_id": 30000003,
        "structure_id": 123,
        "start": "2026-08-08T10:00:00Z",
        "end": "2026-08-08T12:00:00Z",
    }]
    result = normalize_skyhooks(payload, NAMES, now=1786186800.0)
    assert result["ZD1-Z2"][0]["structure_id"] == 123
    assert result["ZD1-Z2"][0]["start"] is not None


def test_eve_scout_parser_accepts_nested_route_shape_and_assumed_hub():
    known = {"UALX-3", "3L3N-X", "ZD1-Z2"}
    payload = {
        "data": [{
            "signature_id": "ABC-123",
            "destination": {"name": "UALX-3"},
            "expiry": "2026-08-08T12:00:00Z",
        }]
    }
    rows = normalize_eve_scout_connections(payload, known, assumed_hub="Thera")
    assert len(rows) == 1
    assert rows[0]["hub"] == "Thera"
    assert rows[0]["system"] == "UALX-3"
    assert rows[0]["signature"] == "ABC-123"


def test_eve_scout_parser_does_not_invent_unknown_system():
    rows = normalize_eve_scout_connections(
        [{"hub": "Turnur", "destination": "NOT-A-REAL-SYSTEM"}],
        {"UALX-3"},
    )
    assert rows == []
