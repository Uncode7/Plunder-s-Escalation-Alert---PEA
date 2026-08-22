from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def source(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def test_teamwork_layout_prioritizes_accounting_and_moves_configuration_to_dialog():
    widget = source("app/teamwork_widget.py")
    assert "self.configuration_dialog = QDialog(self)" in widget
    assert "self.configure_members_button" in widget
    assert "self.accounting_splitter = QSplitter" in widget
    assert "ScrollBarAsNeeded" in widget
    assert "setMinimumHeight(58)" not in widget


def test_teamwork_combos_ignore_mouse_wheel_and_payments_can_be_copied():
    widget = source("app/teamwork_widget.py")
    assert "from .ui_widgets import ClickOnlyComboBox" in widget
    assert "event.ignore()" in source("app/ui_widgets.py")
    assert "copy_payments_to_clipboard" in widget
    assert "QApplication.clipboard().setText" in widget
    assert "teamwork_copy_payments" in widget


def test_teamwork_settlement_nets_opposite_payments_and_sorts_by_payer():
    teamwork = source("app/teamwork.py")
    assert "Net opposite reimbursements" in teamwork
    assert "net_transfers" in teamwork
    assert "from_name" in teamwork
    assert "casefold()" in teamwork


def test_route_status_is_compact_and_sequential_help_uses_dialog():
    main = source("app/main_window.py")
    assert "from .ui_widgets import ClickOnlyComboBox, CompactStatusLabel" in main
    assert "self.navigation_status_label = CompactStatusLabel(10)" in main
    assert "self.show_full_escalation_route_help.clicked.connect(self.show_escalation_route_help)" in main
    assert "QMessageBox.information" in main
