from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def source(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def test_teamwork_tab_is_wired_inside_escalation_planner():
    main = source("app/main_window.py")
    assert "TeamworkFCWidget" in main
    assert "self.planner_tabs.insertTab(2, self.teamwork_tool" in main
    assert "self.tabs.addTab(self.teamwork_tool" not in main
    assert "self.teamwork_planner_tab_index = 2" in main
    assert 'self.planner_tabs.setTabText(2, self.tr("tab_teamwork_fc"))' in main


def test_teamwork_persistence_and_minimum_loot_defaults():
    config = source("app/config.py")
    assert '"teamwork_members": []' in config
    assert '"teamwork_escalations": []' in config
    assert '"teamwork_minimum_loot_millions": 220.0' in config


def test_fleet_read_scope_and_endpoints_are_present():
    settings = source("app/esi_settings.py")
    esi = source("app/esi.py")
    assert '"esi-fleets.read_fleet.v1"' in settings
    assert "def character_fleet(" in esi
    assert "def fleet_members(" in esi
    assert "/fleets/{int(fleet_id)}/members/" in esi


def test_teamwork_ui_supports_people_aliases_participants_and_settlement():
    widget = source("app/teamwork_widget.py")
    for token in (
        "teamwork_aliases_placeholder",
        "edit_participants",
        "teamwork_pay_now",
        "teamwork_receive_reimbursement",
        "teamwork_minimum_result",
        "sync_from_my_escalations",
        "import_fleet_members",
    ):
        assert token in widget
