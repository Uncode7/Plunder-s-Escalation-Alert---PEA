from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def source(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def test_089_jump_freighter_skill_is_wired_only_to_the_ab_fuel_panel() -> None:
    main = source("app/main_window.py")
    config = source("app/config.py")
    transfer = source("app/transfer.py")
    assert "fuel_jump_freighters_combo" in main
    assert '"navigation_jump_freighters_level": 5' in config
    assert '"navigation_jump_freighters_level"' in transfer
    assert "jump_freighters_level=jf_level" in main


def test_089_clr_map_marker_is_white_not_escalation_yellow() -> None:
    widget = source("app/map_tool/widget.py")
    clear_block = widget.split('elif state == "clear":', 1)[1].split("else:", 1)[0]
    assert 'QColor("#ffffff")' in clear_block
    assert "#f4d35e" not in clear_block


def test_089_teamwork_receipt_fields_are_not_reloaded_by_periodic_character_refresh() -> None:
    widget = source("app/teamwork_widget.py")
    refresh = widget.split("    def refresh_esi_characters", 1)[1].split("    def import_fleet_members", 1)[0]
    show = widget.split("    def show_configuration_dialog", 1)[1].split("    def _formatted_payments_text", 1)[0]
    assert "_load_receipt_settings()" not in refresh
    assert "_load_receipt_settings()" in show


def test_089_finishing_run_completes_snapshot_before_archive() -> None:
    widget = source("app/teamwork_widget.py")
    finish = widget.split("    def finish_current_run", 1)[1].split("    def show_history_dialog", 1)[0]
    assert "complete_run_escalations" in finish
    assert "escalations=completed_escalations" in finish
    assert "self.escalationChanged.emit(dict(entry))" in finish


def test_089_updater_supports_release_highlights_and_per_version_dismissal() -> None:
    main = source("app/main_window.py")
    updater = source("app/update_manager.py")
    config = source("app/config.py")
    assert "extract_release_highlights" in updater
    assert '"update_latest_highlights": []' in config
    assert '"update_dismissed_version": ""' in config
    assert "box.setInformativeText" in main
    assert "box.setCheckBox" in main


def test_089_teamwork_history_exposes_settlement_payments_and_copy_receipt() -> None:
    widget = source("app/teamwork_widget.py")
    receipts = source("app/teamwork_receipts.py")
    translations = source("app/translations_089.py")
    assert "history_copy_receipt_button" in widget
    assert "copy_history_receipt" in widget
    assert 'self.tr("teamwork_history_settlement_payment")' in widget
    assert 'payout.get("payout_isk"' in widget
    assert "build_teamwork_receipt_text" in receipts
    assert 'receipt_text=receipt_text' in widget
    assert '"receipt_text": str(receipt_text or "").strip()' in source("app/teamwork_ledger.py")
    assert '"teamwork_copy_receipt"' in translations
    assert '"teamwork_receipt_copied"' in translations


def test_089_plain_receipt_matches_settlement_financial_values() -> None:
    from app.teamwork_receipts import build_teamwork_receipt_text

    text = build_teamwork_receipt_text(
        [
            {
                "name": "david1",
                "gross_payout_isk": 418_209_222,
                "reimbursement_receive_isk": 315_000_000,
                "reimbursement_deduction_isk": 0,
                "payout_isk": 733_209_222,
                "actual_profit_isk": 313_209_222,
            },
            {
                "name": "david2",
                "gross_payout_isk": 418_209_222,
                "reimbursement_receive_isk": 0,
                "reimbursement_deduction_isk": 105_000_000,
                "payout_isk": 313_209_222,
                "actual_profit_isk": 313_209_222,
            },
        ],
        total_sale_isk=1_672_836_887,
        title="Teamwork FC — Crédito Pago das 10-10",
        tax_label="tax",
        reimbursement_label="reembolso",
        profit_label="lucro",
        total_label="Total de escalations em loot",
    )
    assert "david1: 733.209.222 ISK (reembolso + 315.000.000 ISK) (lucro - 313.209.222 ISK)" in text
    assert "david2: 313.209.222 ISK (tax - 105.000.000 ISK) (lucro - 313.209.222 ISK)" in text
    assert "Total de escalations em loot: 1.672.836.887 ISK" in text
