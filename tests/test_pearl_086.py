from __future__ import annotations

import json
from pathlib import Path

from app.config import ConfigStore
from app.teamwork import calculate_teamwork
from app.teamwork_ledger import TeamworkLedgerStore
from app.teamwork_receipts import EVE_MAIL_COLORS, build_teamwork_receipt_html

ROOT = Path(__file__).resolve().parents[1]


def source(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def test_version_identity_is_086() -> None:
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


def test_receipt_palette_matches_exact_in_game_colors() -> None:
    assert EVE_MAIL_COLORS["red"] == "#ffff0000"
    assert EVE_MAIL_COLORS["green"] == "#ff00ff00"
    assert EVE_MAIL_COLORS["yellow"] == "#ffffff00"
    assert all(value.startswith("#ff") and len(value) == 9 for value in EVE_MAIL_COLORS.values())


def test_085_receipt_defaults_are_migrated_without_personal_branding(tmp_path: Path) -> None:
    config_path = tmp_path / "config.json"
    config_path.write_text(json.dumps({
        "teamwork_receipt_subject": "Recibo Leeroy 10-10",
        "teamwork_receipt_footer": "Não responda este e-mail automático, dúvidas DM no Discord do Plunder.",
        "teamwork_receipt_color_tax": "#ff5555",
        "teamwork_receipt_color_net": "#55dd88",
        "teamwork_receipt_color_total": "#ffd166",
    }), encoding="utf-8")
    config = ConfigStore(config_path)
    assert config.get("teamwork_receipt_subject") == ""
    assert config.get("teamwork_receipt_footer") == ""
    assert config.get("teamwork_receipt_color_tax") == "#ffff0000"
    assert config.get("teamwork_receipt_color_net") == "#ff00ff00"
    assert config.get("teamwork_receipt_color_total") == "#ffffff00"


def test_reimbursement_is_in_transfer_but_not_in_10_10_profit(tmp_path: Path) -> None:
    members = [
        {"id": f"d{i}", "name": f"david{i}", "active": True}
        for i in range(1, 5)
    ]
    escalations = [{
        "id": "e1",
        "status": "completed",
        "payer_member_id": "d1",
        "participants": ["d1", "d2", "d3", "d4"],
        "investment_millions": 420,
        "loot_millions": 1_672.836887,
    }]
    result = calculate_teamwork(members, escalations)
    store = TeamworkLedgerStore(tmp_path / "ledger.json", tmp_path / "backups")
    run = store.archive_run(
        name="Run 1", members=members, escalations=escalations,
        result=result, minimum_loot_millions=220,
    )
    preview = store.payout_preview([run], 1_672_836_887)
    by_name = {str(row["name"]): row for row in preview}

    payer = by_name["david1"]
    assert payer["gross_payout_isk"] == 418_209_222
    assert payer["reimbursement_receive_isk"] == 315_000_000
    assert payer["payout_isk"] == 733_209_222
    assert payer["actual_profit_isk"] == 313_209_222

    member = by_name["david2"]
    assert member["gross_payout_isk"] == 418_209_222
    assert member["reimbursement_deduction_isk"] == 105_000_000
    assert member["payout_isk"] == 313_209_222
    assert member["actual_profit_isk"] == 313_209_222

    body = build_teamwork_receipt_html(
        preview,
        total_sale_isk=1_672_836_887,
        title="Teamwork FC — Crédito Pago das 10-10",
        reimbursement_label="reembolso",
        profit_label="lucro",
        total_label="Total de escalations em loot",
        footer="Não responda este e-mail automático.",
    )
    assert "<b>david1</b>: 733.209.222 ISK" in body
    assert "reembolso + 315.000.000 ISK" in body
    assert "lucro - 313.209.222 ISK" in body
    assert "<b>david2</b>: 313.209.222 ISK" in body
    assert "tax - 105.000.000 ISK" in body


def test_receipt_defaults_and_extra_recipient_placeholder_are_translated() -> None:
    translations = source("app/translations_086.py")
    widget = source("app/teamwork_widget.py")
    assert '"teamwork_receipt_default_footer": "Não responda este e-mail automático."' in translations
    assert '"teamwork_receipt_extra_placeholder": "MyCorp,MyAlliance,MyFriends"' in translations
    assert 'self.receipt_extra_edit.setPlaceholderText(self.tr("teamwork_receipt_extra_placeholder"))' in widget
    assert 'configured_footer or self.tr("teamwork_receipt_default_footer")' in widget


def test_market_monitor_guides_missing_channel_then_autostarts_after_region() -> None:
    main = source("app/main_window.py")
    toggle = main.split("def toggle_monitoring", 1)[1].split("def on_start_windows_toggled", 1)[0]
    regions = main.split("def on_regions_changed", 1)[1].split("def update_region_count", 1)[0]
    assert "_market_setup_channel_dialog_pending = True" in toggle
    assert "show_monitor_settings()" in toggle
    assert "def _on_monitor_settings_closed" in toggle
    assert "self.planner_tabs.setCurrentIndex(self.regions_filters_planner_tab_index)" in toggle
    assert "self.market_rules_tabs.setCurrentIndex(0)" in toggle
    assert "def _try_finish_market_setup" in toggle
    assert "QTimer.singleShot(0, self.start_monitoring)" in toggle
    assert "self._try_finish_market_setup()" in regions
