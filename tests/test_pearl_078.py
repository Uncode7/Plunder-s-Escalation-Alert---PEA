from __future__ import annotations

import json
from pathlib import Path

from app.config import ConfigStore
from app.pharolux_access import allowed_pharolux_alliance_ids, pharolux_owner_allowed
from app.teamwork import closed_teamwork_source_ids, merge_source_escalations_into_run


ROOT = Path(__file__).resolve().parents[1]


def source(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def test_078_version_identity() -> None:
<<<<<<< HEAD
    assert '__version__ = "1.1.0"' in source("app/__init__.py")
    assert "PEARL/1.1.0" in source("app/universe.py")
    assert "PEARL 1.1.0" in source("build_exe.bat")
=======
    assert '__version__ = "1.0.6"' in source("app/__init__.py")
    assert "PEARL/1.0.6" in source("app/universe.py")
    assert "PEARL 1.0.6" in source("build_exe.bat")
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4


def test_078_teamwork_adds_to_current_run_without_resetting_existing_choices() -> None:
    existing = [
        {
            "id": "run-1",
            "source_escalation_id": "source-1",
            "system": "AAA",
            "region": "R1",
            "status": "active",
            "payer_member_id": "payer-old",
            "participants": ["member-a"],
            "investment_millions": 100,
            "loot_millions": 0,
        }
    ]
    source_rows = [
        {
            "id": "source-1",
            "system": "AAA",
            "region": "R1",
            "status": "completed",
            "price_paid_millions": 110,
            "fuel_spent_cost_isk": 10_000_000,
            "loot_millions": 300,
        },
        {
            "id": "source-2",
            "system": "BBB",
            "region": "R2",
            "status": "purchased",
            "price_paid_millions": 140,
        },
        {
            "id": "old-completed-not-in-run",
            "system": "CCC",
            "region": "R3",
            "status": "completed",
            "price_paid_millions": 120,
        },
    ]
    merged, added, updated = merge_source_escalations_into_run(
        existing,
        source_rows,
        active_member_ids=["member-a", "member-b"],
        default_payer_member_id="member-b",
    )
    assert added == 1
    assert updated == 1
    assert {row["source_escalation_id"] for row in merged} == {"source-1", "source-2"}
    first = next(row for row in merged if row["source_escalation_id"] == "source-1")
    assert first["status"] == "completed"
    assert first["payer_member_id"] == "payer-old"
    assert first["participants"] == ["member-a"]
    second = next(row for row in merged if row["source_escalation_id"] == "source-2")
    assert second["participants"] == ["member-a", "member-b"]
    assert second["payer_member_id"] == "member-b"


def test_078_completed_teamwork_escalations_are_route_closed_sources() -> None:
    rows = [
        {"id": "1", "source_escalation_id": "a", "system": "AAA", "status": "active"},
        {"id": "2", "source_escalation_id": "b", "system": "BBB", "status": "completed"},
        {"id": "3", "source_escalation_id": "c", "system": "CCC", "status": "failed"},
    ]
    assert closed_teamwork_source_ids(rows) == {"b", "c"}
    main = source("app/main_window.py")
    assert "teamwork_closed_sources = closed_teamwork_source_ids(" in main
    assert "if entry_id in teamwork_closed_sources:" in main
    widget = source("app/teamwork_widget.py")
    assert "runChanged = Signal()" in widget
    assert "self.teamwork_tool.runChanged.connect(self._on_teamwork_run_changed)" in main
    assert 'self.config.set("map_escalation_plan", {})' in main


def test_078_pharolux_policy_allows_own_alliance_brave_and_own_corp_only() -> None:
    allowed, own_corp = allowed_pharolux_alliance_ids(
        {"corporation_id": 10, "alliance_id": 100},
        {},
        [200],
    )
    assert allowed == {100, 200}
    assert own_corp == 10
    assert pharolux_owner_allowed(99, 100, own_corporation_id=own_corp, allowed_alliance_ids=allowed)
    assert pharolux_owner_allowed(98, 200, own_corporation_id=own_corp, allowed_alliance_ids=allowed)
    assert pharolux_owner_allowed(10, 0, own_corporation_id=own_corp, allowed_alliance_ids=allowed)
    assert not pharolux_owner_allowed(97, 300, own_corporation_id=own_corp, allowed_alliance_ids=allowed)


def test_078_old_pharolux_cache_is_invalidated_for_narrower_access_policy(tmp_path: Path) -> None:
    path = tmp_path / "config.json"
    path.write_text(
        json.dumps(
            {
                "pharolux_cache": {"123": {"structures": [{"structure_id": 1, "system": "AAA"}]}},
                "pharolux_global_cache": {"updated_at": 1, "structures": [{"structure_id": 1}]},
            }
        ),
        encoding="utf-8",
    )
    config = ConfigStore(path)
    assert config.get("pharolux_cache") == {}
    assert config.get("pharolux_global_cache") == {"updated_at": 0.0, "structures": []}
    assert config.get("pharolux_alliance_policy_v078") is True
    assert "Brave Collective" in config.get("pharolux_allowed_alliance_names")


def test_078_pharolux_owner_filter_uses_public_esi_without_new_scope() -> None:
    esi = source("app/esi.py")
    main = source("app/main_window.py")
    assert "def public_character_info" in esi
    assert "def public_corporation_info" in esi
    assert "def resolve_alliance_id" in esi
    assert "self.esi_client.public_corporation_info(owner_corporation_id)" in main
    assert "pharolux_owner_allowed(" in main


def test_078_webview_toc_is_advisory_and_frozen_runtime_probe_is_release_gate() -> None:
    audit = source("tools/check_webview2_bundle.py")
    build = source("build_exe.bat")
    assert "Isto nao reprova a build" in audit
    assert "return 0" in audit
    assert "dist\\PEARL.exe --pathfinder-webview-probe" in build
    assert 'if not "%WEBVIEW_PROBE_EXIT%"=="0"' in build
