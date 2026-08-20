from pathlib import Path

from app.teamwork import calculate_teamwork
from app.teamwork_ledger import TeamworkLedgerStore
from app.teamwork_receipts import build_teamwork_receipt_html, safe_eve_color

ROOT = Path(__file__).resolve().parents[1]


def source(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def test_version_identity_and_existing_mail_scope_contract() -> None:
<<<<<<< HEAD
    assert '__version__ = "1.1.0"' in source("app/__init__.py")
    assert "PEARL/1.1.0" in source("app/universe.py")
    assert "PEARL/1.1.0" in source("app/killfeed.py")
    assert "PEARL/1.1.0" in source("app/map_live_data.py")
=======
    assert '__version__ = "1.0.6"' in source("app/__init__.py")
    assert "PEARL/1.0.6" in source("app/universe.py")
    assert "PEARL/1.0.6" in source("app/killfeed.py")
    assert "PEARL/1.0.6" in source("app/map_live_data.py")
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
    scopes = source("app/esi_settings.py")
    assert scopes.count('"esi-mail.send_mail.v1"') == 1
    assert "ESI_SCOPES =" in scopes


def _members():
    return [
        {"id": "a", "name": "Alice", "active": True},
        {"id": "b", "name": "Bob", "active": True},
        {"id": "unused", "name": "Unused", "active": True},
    ]


def _escalations():
    return [{
        "id": "e1", "status": "completed", "payer_member_id": "a",
        "participants": ["a", "b"], "investment_millions": 200, "loot_millions": 1000,
    }]


def test_teamwork_sale_deducts_reimbursement_at_final_payment(tmp_path: Path) -> None:
    store = TeamworkLedgerStore(tmp_path / "ledger.json", tmp_path / "backups")
    result = calculate_teamwork(_members(), _escalations())
    run = store.archive_run(
        name="Run 1", members=_members(), escalations=_escalations(),
        result=result, minimum_loot_millions=220,
    )
    preview = store.payout_preview([run], 900_000_000)
    by_name = {row["name"]: row for row in preview}
    assert "Unused" not in by_name
    assert by_name["Alice"]["gross_payout_isk"] == 450_000_000
    assert by_name["Alice"]["reimbursement_receive_isk"] == 100_000_000
    assert by_name["Alice"]["payout_isk"] == 550_000_000
    assert by_name["Bob"]["reimbursement_deduction_isk"] == 100_000_000
    assert by_name["Bob"]["payout_isk"] == 350_000_000
    assert sum(int(row["payout_isk"]) for row in preview) == 900_000_000


def test_selected_run_settlement_remains_optional_and_global_pool_remains_available(tmp_path: Path) -> None:
    store = TeamworkLedgerStore(tmp_path / "ledger.json", tmp_path / "backups")
    result = calculate_teamwork(_members(), _escalations())
    runs = [store.archive_run(name=f"Run {i}", members=_members(), escalations=_escalations(), result=result, minimum_loot_millions=220) for i in (1, 2)]
    settlement = store.settle_runs([runs[0]["id"]], net_sale_isk=900_000_000)
    assert settlement["run_ids"] == [runs[0]["id"]]
    assert [run["id"] for run in store.unsettled_runs()] == [runs[1]["id"]]


def test_deleting_run_invalidates_affected_settlement_and_reopens_survivors(tmp_path: Path) -> None:
    store = TeamworkLedgerStore(tmp_path / "ledger.json", tmp_path / "backups")
    result = calculate_teamwork(_members(), _escalations())
    runs = [store.archive_run(name=f"Run {i}", members=_members(), escalations=_escalations(), result=result, minimum_loot_millions=220) for i in (1, 2)]
    store.settle_runs([run["id"] for run in runs], net_sale_isk=1_800_000_000)
    outcome = store.delete_runs([runs[0]["id"]])
    assert outcome["runs"] == 1
    assert outcome["settlements"] == 1
    assert outcome["reopened_runs"] == 1
    assert store.settlements() == []
    remaining = store.runs()[0]
    assert remaining["id"] == runs[1]["id"] and not remaining["settled"]


def test_receipt_uses_eve_palette_and_shows_transfer_separately_from_profit() -> None:
    body = build_teamwork_receipt_html([
        {
            "name": "Plunder",
            "gross_payout_isk": 900_000_000,
            "reimbursement_deduction_isk": 300_000_000,
            "reimbursement_receive_isk": 0,
            "payout_isk": 600_000_000,
            "actual_profit_isk": 700_000_000,
        },
    ], total_sale_isk=900_000_000, tax_color="#ff5555", net_color="#55dd88", total_color="#ffd166")
    assert "<b>Plunder</b>: 600.000.000 ISK" in body
    assert "tax - 300.000.000 ISK" in body
    assert "profit - 700.000.000 ISK" in body
    assert "#ffff0000" in body and "#ff00ff00" in body and "#ffffff00" in body
    assert "#ff5555" not in body and "#55dd88" not in body and "#ffd166" not in body
    assert safe_eve_color("#123456", "#ff5555") == "#ffff0000"


def test_teamwork_history_is_grouped_and_supports_selected_actions_and_receipt() -> None:
    widget = source("app/teamwork_widget.py")
    assert "QTreeWidget" in widget and "QTreeWidgetItem" in widget
    assert "root.addChild(child)" in widget
    assert "def settle_all_runs" in widget and "def settle_selected_runs" in widget
    assert "def delete_selected_runs" in widget
    assert "prompt_add_active_escalations" in widget
    assert "remove_selected_members" in widget and "remove_all_members" in widget
    assert "teamwork_receipt_auto_send" in widget
    assert "send_mail_to_recipients" in source("app/esi.py")
    assert "resolve_mail_recipients" in source("app/esi.py")


def test_map_final_ux_contract() -> None:
    map_source = source("app/map_tool/widget.py")
    assert 'self.text("map_intel_alerts_detected", details=intel_tooltip)' in map_source
    assert 'tooltip.append("* * * * *")' in map_source
    assert 'boundary_region' in map_source and 'external_depth' in map_source
    assert 'system_overlay_tooltip_items' in map_source
    # Context menu no longer creates the redundant select-escalation action.
    context = map_source.split("def contextMenuEvent", 1)[1].split("class MapToolWidget", 1)[0]
    assert 'label_select_escalation' not in context
    focus = map_source.split("def focus_active_character_region", 1)[1].split("def sync_dynamic_state", 1)[0]
    assert "centerOn(item)" in focus
    assert "render_map(fit=True)" not in focus


def test_preview_mouse_activation_keeps_user_input_context_and_uses_shared_legacy_path() -> None:
    preview = source("app/preview_tool.py")
    display = preview.split("class PreviewDisplay", 1)[1]
    mouse = display.split("def mousePressEvent", 1)[1].split("def mouseMoveEvent", 1)[0]
    assert "self.activated.emit(int(self.client.hwnd))" in mouse
    assert "QTimer.singleShot(0, lambda hwnd=target_hwnd" not in mouse
    activation = preview.split("def activate_window", 1)[1].split("def minimize_window", 1)[0]
    assert "SetForegroundWindow(target)" in activation
    assert "AttachThreadInput(current_thread, foreground_thread, True)" in activation
    assert "target_thread" in activation
    assert "AttachThreadInput(current_thread, target_thread, True)" in activation
    assert "AttachThreadInput(current_thread, target_thread, False)" in activation
<<<<<<< HEAD
    assert "SetActiveWindow" in activation
=======
    assert "SetActiveWindow" not in activation
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
    assert "SetWindowPos" not in activation
    assert "preview_activation_retry" not in preview


def test_sovereignty_layer_default_is_off() -> None:
    map_source = source("app/map_tool/widget.py")
    restore = map_source.split("def _restore_settings", 1)[1].split("def _save_settings", 1)[0]
    assert "self.show_sovereignty: False" in restore


def test_favorites_offer_focus_and_destination_targets() -> None:
    main = source("app/main_window.py")
    block = main.split("def show_navigation_favorites_dialog", 1)[1].split("def navigation_favorite_systems", 1)[0]
    assert "navigation_favorite_focus" in block
    assert "navigation_favorite_set_route" in block
    assert "map_set_destination_for_character" in block
    assert "self.map_tool.select_system(system, center=True)" in block
