from __future__ import annotations

import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import Callable

from PySide6.QtCore import QTimer, Qt, Signal
from PySide6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QCheckBox,
    QComboBox,
    QDialog,
    QFileDialog,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QInputDialog,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QMenu,
    QPushButton,
    QSplitter,
    QTableWidget,
    QTableWidgetItem,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

from .background_tasks import BackgroundTaskHub
from .config import ConfigStore
from .esi import DEFAULT_ESI_CLIENT_ID, EsiClient
from .esi_settings import FLEET_ESI_SCOPES
from .teamwork import (
<<<<<<< HEAD
    apply_participant_standard,
=======
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
    calculate_teamwork,
    complete_run_escalations,
    member_for_character,
    merge_source_escalations_into_run,
    normalize_escalations,
    normalize_members,
    route_membership_state,
)
from .teamwork_ledger import TeamworkLedgerStore
from .teamwork_receipts import EVE_MAIL_COLORS, build_teamwork_receipt_html, build_teamwork_receipt_text, payment_member_names, safe_eve_color




class ClickOnlyComboBox(QComboBox):
    """Do not change a selection when the user scrolls a surrounding list."""

    def wheelEvent(self, event) -> None:  # type: ignore[no-untyped-def]
        event.ignore()


class TeamworkFCWidget(QWidget):
    """Group-run accounting by real person rather than EVE character."""

    runChanged = Signal()
    escalationChanged = Signal(object)
    createEscalationRequested = Signal(str)
    destinationRequested = Signal(str, object)
    quickRouteRequested = Signal(str)
<<<<<<< HEAD
    archivedEscalations = Signal(object)
=======
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4

    def __init__(
        self,
        config: ConfigStore,
        tr: Callable[..., str],
        get_my_escalations: Callable[[], list[dict[str, object]]],
        get_esi_characters: Callable[[], list[dict[str, object]]],
        esi_client: EsiClient,
        background_tasks: BackgroundTaskHub,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.config = config
        self.tr = tr
        self.get_my_escalations = get_my_escalations
        self.get_esi_characters = get_esi_characters
        self.esi_client = esi_client
        self.background_tasks = background_tasks
        self.ledger = TeamworkLedgerStore()
        self._loading = False
        self._build_ui()
        self.retranslate_ui()
        self.refresh_all()
        self._load_receipt_settings()

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(12, 10, 12, 10)
        root.setSpacing(7)

        # Configuration is intentionally kept out of the main accounting view.
        # It is important, but normally used only at the beginning of a run.
        self.configuration_dialog = QDialog(self)
        self.configuration_dialog.setModal(False)
        self.configuration_dialog.resize(1080, 620)
        configuration_layout = QHBoxLayout(self.configuration_dialog)
        configuration_layout.setContentsMargins(12, 12, 12, 12)
        configuration_layout.setSpacing(10)

        self.members_group = QGroupBox()
        members_layout = QVBoxLayout(self.members_group)
        add_row = QHBoxLayout()
        self.member_name_edit = QLineEdit()
        self.member_aliases_edit = QLineEdit()
        self.add_member_button = QPushButton()
        self.add_member_button.clicked.connect(self.add_manual_member)
        self.member_name_edit.returnPressed.connect(self.add_manual_member)
        add_row.addWidget(self.member_name_edit, 2)
        add_row.addWidget(self.member_aliases_edit, 3)
        add_row.addWidget(self.add_member_button)
        members_layout.addLayout(add_row)

        esi_row = QHBoxLayout()
        self.esi_character_combo = ClickOnlyComboBox()
        self.import_fleet_button = QPushButton()
        self.import_fleet_button.clicked.connect(self.import_fleet_members)
        esi_row.addWidget(self.esi_character_combo, 1)
        esi_row.addWidget(self.import_fleet_button)
        members_layout.addLayout(esi_row)

        self.members_table = QTableWidget(0, 4)
        self.members_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.members_table.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.members_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.members_table.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.members_table.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.members_table.verticalHeader().setVisible(False)
        header = self.members_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        members_layout.addWidget(self.members_table)
        member_remove_row = QHBoxLayout()
        member_remove_row.addStretch()
        self.remove_selected_members_button = QPushButton()
        self.remove_selected_members_button.setObjectName("dangerButton")
        self.remove_selected_members_button.clicked.connect(self.remove_selected_members)
        self.remove_all_members_button = QPushButton()
        self.remove_all_members_button.setObjectName("dangerButton")
        self.remove_all_members_button.clicked.connect(self.remove_all_members)
        member_remove_row.addWidget(self.remove_selected_members_button)
        member_remove_row.addWidget(self.remove_all_members_button)
        members_layout.addLayout(member_remove_row)
        configuration_layout.addWidget(self.members_group, 3)

        self.settings_group = QGroupBox()
        settings = QGridLayout(self.settings_group)
        self.minimum_loot_label = QLabel()
        self.minimum_loot_edit = QLineEdit()
        self.minimum_loot_edit.setMaximumWidth(130)
        self.minimum_loot_edit.editingFinished.connect(self._save_minimum_loot)
        self.default_payer_label = QLabel()
        self.default_payer_combo = ClickOnlyComboBox()
        self.default_payer_combo.currentIndexChanged.connect(self._save_default_payer)
        self.sync_escalations_button = QPushButton()
        self.sync_escalations_button.clicked.connect(self.sync_from_my_escalations)
        self.teamwork_hint_label = QLabel()
        self.teamwork_hint_label.setWordWrap(True)
        self.teamwork_hint_label.setStyleSheet("color:#9eaaa3;")
        self.fleet_status_label = QLabel()
        self.fleet_status_label.setWordWrap(True)

        self.receipt_auto_send = QCheckBox()
        self.receipt_auto_send.toggled.connect(self._save_receipt_settings)
        self.receipt_sender_label = QLabel()
        self.receipt_sender_combo = ClickOnlyComboBox()
        self.receipt_sender_combo.currentIndexChanged.connect(self._save_receipt_settings)
        self.receipt_include_members = QCheckBox()
        self.receipt_include_members.toggled.connect(self._save_receipt_settings)
        self.receipt_extra_label = QLabel()
        self.receipt_extra_edit = QLineEdit()
        self.receipt_extra_edit.editingFinished.connect(self._save_receipt_settings)
        self.receipt_subject_label = QLabel()
        self.receipt_subject_edit = QLineEdit()
        self.receipt_subject_edit.editingFinished.connect(self._save_receipt_settings)
        self.receipt_intro_label = QLabel()
        self.receipt_intro_edit = QLineEdit()
        self.receipt_intro_edit.editingFinished.connect(self._save_receipt_settings)
        self.receipt_footer_label = QLabel()
        self.receipt_footer_edit = QLineEdit()
        self.receipt_footer_edit.editingFinished.connect(self._save_receipt_settings)
        self.receipt_colors_label = QLabel()
        self.receipt_tax_color_combo = ClickOnlyComboBox()
        self.receipt_net_color_combo = ClickOnlyComboBox()
        self.receipt_total_color_combo = ClickOnlyComboBox()
        for label, color in EVE_MAIL_COLORS.items():
            display_label = label.replace("_", " ").title()
            for combo in (self.receipt_tax_color_combo, self.receipt_net_color_combo, self.receipt_total_color_combo):
                combo.addItem(display_label, color)
        self.receipt_tax_color_combo.currentIndexChanged.connect(self._save_receipt_settings)
        self.receipt_net_color_combo.currentIndexChanged.connect(self._save_receipt_settings)
        self.receipt_total_color_combo.currentIndexChanged.connect(self._save_receipt_settings)
        color_row = QHBoxLayout()
        color_row.addWidget(self.receipt_tax_color_combo)
        color_row.addWidget(self.receipt_net_color_combo)
        color_row.addWidget(self.receipt_total_color_combo)

        self.close_configuration_button = QPushButton()
        self.close_configuration_button.clicked.connect(self.configuration_dialog.hide)
        settings.addWidget(self.minimum_loot_label, 0, 0)
        settings.addWidget(self.minimum_loot_edit, 0, 1)
        settings.addWidget(self.default_payer_label, 1, 0)
        settings.addWidget(self.default_payer_combo, 1, 1)
        settings.addWidget(self.sync_escalations_button, 2, 0, 1, 2)
        settings.addWidget(self.teamwork_hint_label, 3, 0, 1, 2)
        settings.addWidget(self.fleet_status_label, 4, 0, 1, 2)
        settings.addWidget(self.receipt_auto_send, 5, 0, 1, 2)
        settings.addWidget(self.receipt_sender_label, 6, 0)
        settings.addWidget(self.receipt_sender_combo, 6, 1)
        settings.addWidget(self.receipt_include_members, 7, 0, 1, 2)
        settings.addWidget(self.receipt_extra_label, 8, 0)
        settings.addWidget(self.receipt_extra_edit, 8, 1)
        settings.addWidget(self.receipt_subject_label, 9, 0)
        settings.addWidget(self.receipt_subject_edit, 9, 1)
        settings.addWidget(self.receipt_intro_label, 10, 0)
        settings.addWidget(self.receipt_intro_edit, 10, 1)
        settings.addWidget(self.receipt_footer_label, 11, 0)
        settings.addWidget(self.receipt_footer_edit, 11, 1)
        settings.addWidget(self.receipt_colors_label, 12, 0)
        settings.addLayout(color_row, 12, 1)
        settings.setRowStretch(13, 1)
        settings.addWidget(self.close_configuration_button, 14, 0, 1, 2)
        settings.setColumnStretch(1, 1)
        configuration_layout.addWidget(self.settings_group, 2)

        # Compact main toolbar: configuration plus one-line run totals.
        toolbar = QHBoxLayout()
        toolbar.setSpacing(6)
        self.configure_members_button = QPushButton()
        self.configure_members_button.setObjectName("secondaryButton")
        self.configure_members_button.clicked.connect(self.show_configuration_dialog)
        toolbar.addWidget(self.configure_members_button)
        self.add_escalation_button = QPushButton()
        self.add_escalation_button.setObjectName("secondaryButton")
        self.add_escalation_button.clicked.connect(self.prompt_add_escalation)
        toolbar.addWidget(self.add_escalation_button)
        self.add_active_escalation_button = QPushButton()
        self.add_active_escalation_button.setObjectName("secondaryButton")
        self.add_active_escalation_button.clicked.connect(self.prompt_add_active_escalations)
        toolbar.addWidget(self.add_active_escalation_button)
        self.finish_run_button = QPushButton()
        self.finish_run_button.setObjectName("primaryButton")
        self.finish_run_button.clicked.connect(self.finish_current_run)
        toolbar.addWidget(self.finish_run_button)
        self.history_button = QPushButton()
        self.history_button.setObjectName("secondaryButton")
        self.history_button.clicked.connect(self.show_history_dialog)
        toolbar.addWidget(self.history_button)

        self.teamwork_investment_card = QLabel()
        self.teamwork_loot_card = QLabel()
        self.teamwork_profit_card = QLabel()
        self.teamwork_minimum_card = QLabel()
        for card in (
            self.teamwork_investment_card,
            self.teamwork_loot_card,
            self.teamwork_profit_card,
            self.teamwork_minimum_card,
        ):
            card.setObjectName("teamworkSummaryChip")
            card.setMinimumHeight(28)
            card.setMaximumHeight(30)
            card.setMinimumWidth(125)
            card.setAlignment(Qt.AlignmentFlag.AlignCenter)
            card.setStyleSheet(
                "QLabel#teamworkSummaryChip { background:#17251e; border:1px solid #315a45; "
                "border-radius:5px; padding:3px 8px; font-weight:700; }"
            )
            toolbar.addWidget(card, 1)
        root.addLayout(toolbar)

        self.escalations_group = QGroupBox()
        escalation_layout = QVBoxLayout(self.escalations_group)
        self.escalations_table = QTableWidget(0, 8)
        self.escalations_table.verticalHeader().setVisible(False)
        self.escalations_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.escalations_table.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.escalations_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.escalations_table.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.escalations_table.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.escalations_table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.escalations_table.customContextMenuRequested.connect(self.show_escalation_context_menu)
        esc_header = self.escalations_table.horizontalHeader()
        for column in range(8):
            esc_header.setSectionResizeMode(column, QHeaderView.ResizeMode.Interactive)
        for column, width in enumerate((105, 135, 150, 105, 105, 105, 130, 90)):
            self.escalations_table.setColumnWidth(column, width)
        escalation_layout.addWidget(self.escalations_table)
        escalation_actions = QHBoxLayout()
        self.bulk_participants_button = QPushButton()
        self.bulk_participants_button.setObjectName("secondaryButton")
        self.bulk_participants_button.clicked.connect(self.edit_all_participants)
        escalation_actions.addWidget(self.bulk_participants_button)
        escalation_actions.addStretch()
        self.remove_selected_escalations_button = QPushButton()
        self.remove_selected_escalations_button.setObjectName("dangerButton")
        self.remove_selected_escalations_button.clicked.connect(self.remove_selected_escalations)
        self.remove_all_escalations_button = QPushButton()
        self.remove_all_escalations_button.setObjectName("dangerButton")
        self.remove_all_escalations_button.clicked.connect(self.remove_all_escalations)
        escalation_actions.addWidget(self.remove_selected_escalations_button)
        escalation_actions.addWidget(self.remove_all_escalations_button)
        escalation_layout.addLayout(escalation_actions)
        self.escalations_group.setMinimumHeight(240)

        self.member_summary_group = QGroupBox()
        member_summary_layout = QVBoxLayout(self.member_summary_group)
        self.summary_table = QTableWidget(0, 6)
        self.summary_table.verticalHeader().setVisible(False)
        self.summary_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.summary_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.summary_table.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.summary_table.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        summary_header = self.summary_table.horizontalHeader()
        summary_header.setSectionResizeMode(0, QHeaderView.ResizeMode.Interactive)
        self.summary_table.setColumnWidth(0, 220)
        for column in range(1, 8):
            summary_header.setSectionResizeMode(column, QHeaderView.ResizeMode.ResizeToContents)
        member_summary_layout.addWidget(self.summary_table)
        self.member_summary_group.setMinimumHeight(175)

        self.payments_group = QGroupBox()
        payments_layout = QVBoxLayout(self.payments_group)
        payment_actions = QHBoxLayout()
        payment_actions.addStretch()
        self.copy_payments_button = QPushButton()
        self.copy_payments_button.setObjectName("secondaryButton")
        self.copy_payments_button.clicked.connect(self.copy_payments_to_clipboard)
        payment_actions.addWidget(self.copy_payments_button)
        payments_layout.addLayout(payment_actions)
        self.payments_table = QTableWidget(0, 3)
        self.payments_table.verticalHeader().setVisible(False)
        self.payments_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.payments_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.payments_table.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.payments_table.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        pay_header = self.payments_table.horizontalHeader()
        pay_header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        pay_header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        pay_header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        payments_layout.addWidget(self.payments_table)
        self.payments_group.setMinimumHeight(175)

        bottom_splitter = QSplitter(Qt.Orientation.Horizontal)
        bottom_splitter.addWidget(self.member_summary_group)
        bottom_splitter.addWidget(self.payments_group)
        bottom_splitter.setStretchFactor(0, 3)
        bottom_splitter.setStretchFactor(1, 2)
        bottom_splitter.setSizes([760, 500])

        self.accounting_splitter = QSplitter(Qt.Orientation.Vertical)
        self.accounting_splitter.addWidget(self.escalations_group)
        self.accounting_splitter.addWidget(bottom_splitter)
        self.accounting_splitter.setStretchFactor(0, 3)
        self.accounting_splitter.setStretchFactor(1, 2)
        self.accounting_splitter.setSizes([410, 260])
        root.addWidget(self.accounting_splitter, 1)
        self._build_history_dialog()

    def _build_history_dialog(self) -> None:
        self.history_dialog = QDialog(self)
        self.history_dialog.setModal(False)
        self.history_dialog.resize(1180, 760)
        layout = QVBoxLayout(self.history_dialog)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)

        actions = QHBoxLayout()
        self.history_refresh_button = QPushButton()
        self.history_refresh_button.clicked.connect(self.refresh_history_dialog)
        self.history_export_button = QPushButton()
        self.history_export_button.clicked.connect(self.export_history)
        self.history_import_button = QPushButton()
        self.history_import_button.clicked.connect(self.import_history)
        self.history_copy_receipt_button = QPushButton()
        self.history_copy_receipt_button.setObjectName("secondaryButton")
        self.history_copy_receipt_button.clicked.connect(self.copy_history_receipt)
        self.history_clear_button = QPushButton()
        self.history_clear_button.setObjectName("dangerButton")
        self.history_clear_button.clicked.connect(self.clear_history)
        self.history_delete_selected_button = QPushButton()
        self.history_delete_selected_button.setObjectName("dangerButton")
        self.history_delete_selected_button.clicked.connect(self.delete_selected_runs)
        actions.addWidget(self.history_refresh_button)
        actions.addWidget(self.history_export_button)
        actions.addWidget(self.history_import_button)
        actions.addWidget(self.history_copy_receipt_button)
        actions.addWidget(self.history_delete_selected_button)
        actions.addWidget(self.history_clear_button)
        actions.addStretch()
        self.history_status_label = QLabel()
        self.history_status_label.setStyleSheet("color:#9eaaa3;")
        actions.addWidget(self.history_status_label)
        layout.addLayout(actions)

        self.history_runs_table = QTreeWidget()
        self.history_runs_table.setColumnCount(10)
        self.history_runs_table.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.history_runs_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.history_runs_table.setUniformRowHeights(True)
        self.history_runs_table.setAnimated(False)
        self.history_runs_table.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.history_runs_table.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.history_runs_table.itemSelectionChanged.connect(self._update_selected_run_actions)
        history_header = self.history_runs_table.header()
        for column in range(10):
            history_header.setSectionResizeMode(column, QHeaderView.ResizeMode.ResizeToContents)
        history_header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        history_header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)

        self.sale_group = QGroupBox()
        sale_layout = QVBoxLayout(self.sale_group)
        sale_controls = QHBoxLayout()
        self.net_sale_label = QLabel()
        self.net_sale_edit = QLineEdit()
        self.net_sale_edit.setMaximumWidth(180)
        self.net_sale_edit.setPlaceholderText("2.5b / 2500m / 2500000000")
        self.net_sale_edit.editingFinished.connect(self.refresh_sale_preview)
        self.calculate_sale_button = QPushButton()
        self.calculate_sale_button.clicked.connect(self.refresh_sale_preview)
        self.copy_sale_button = QPushButton()
        self.copy_sale_button.clicked.connect(self.copy_sale_payouts)
        self.settle_sale_button = QPushButton()
        self.settle_sale_button.setObjectName("primaryButton")
        self.settle_sale_button.clicked.connect(self.settle_all_runs)
        self.settle_selected_button = QPushButton()
        self.settle_selected_button.setObjectName("secondaryButton")
        self.settle_selected_button.clicked.connect(self.settle_selected_runs)
        sale_controls.addWidget(self.net_sale_label)
        sale_controls.addWidget(self.net_sale_edit)
        sale_controls.addWidget(self.calculate_sale_button)
        sale_controls.addWidget(self.copy_sale_button)
        sale_controls.addStretch()
        sale_controls.addWidget(self.settle_selected_button)
        sale_controls.addWidget(self.settle_sale_button)
        sale_layout.addLayout(sale_controls)

        self.sale_payouts_table = QTableWidget(0, 8)
        self.sale_payouts_table.verticalHeader().setVisible(False)
        self.sale_payouts_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.sale_payouts_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.sale_payouts_table.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.sale_payouts_table.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        payout_header = self.sale_payouts_table.horizontalHeader()
        payout_header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        for column in range(1, 6):
            payout_header.setSectionResizeMode(column, QHeaderView.ResizeMode.ResizeToContents)
        sale_layout.addWidget(self.sale_payouts_table)

        splitter = QSplitter(Qt.Orientation.Vertical)
        splitter.addWidget(self.history_runs_table)
        splitter.addWidget(self.sale_group)
        splitter.setStretchFactor(0, 3)
        splitter.setStretchFactor(1, 2)
        splitter.setSizes([410, 300])
        layout.addWidget(splitter, 1)

    def show_configuration_dialog(self) -> None:
        self.refresh_esi_characters()
        self.refresh_members()
        self._load_receipt_settings()
        self.configuration_dialog.show()
        self.configuration_dialog.raise_()
        self.configuration_dialog.activateWindow()

    def _formatted_payments_text(self, result: dict[str, object] | None = None) -> str:
        values = result if isinstance(result, dict) else getattr(self, "_last_teamwork_result", {})
        transfers = values.get("transfers", []) if isinstance(values, dict) else []
        if not isinstance(transfers, list) or not transfers:
            return f"**{self.tr('teamwork_payments_discord_title')}**\n{self.tr('teamwork_no_payments')}"

        lines = [f"**{self.tr('teamwork_payments_discord_title')}**"]
        current_payer = ""
        payer_total = 0.0
        for transfer in transfers:
            if not isinstance(transfer, dict):
                continue
            payer = str(transfer.get("from_name", "") or "")
            receiver = str(transfer.get("to_name", "") or "")
            amount = float(transfer.get("amount_millions", 0.0) or 0.0)
            if payer != current_payer:
                if current_payer:
                    lines.append(f"{self.tr('teamwork_payment_total')}: {self._format_money(payer_total)} ISK")
                lines.append("")
                lines.append(f"**{payer}**")
                current_payer = payer
                payer_total = 0.0
            payer_total += amount
            lines.append(f"→ {receiver}: {self._format_money(amount)} ISK")
        if current_payer:
            lines.append(f"{self.tr('teamwork_payment_total')}: {self._format_money(payer_total)} ISK")
        return "\n".join(lines).strip()

    def copy_payments_to_clipboard(self) -> None:
        QApplication.clipboard().setText(self._formatted_payments_text())
        self.copy_payments_button.setText(self.tr("teamwork_payments_copied"))
        QTimer.singleShot(1600, self._reset_copy_payments_button)

    def _reset_copy_payments_button(self) -> None:
        self.copy_payments_button.setText(self.tr("teamwork_copy_payments"))

    @staticmethod
    def _parse_isk_value(text: str) -> int | None:
        raw = str(text or "").strip().lower().replace("isk", "").replace(" ", "")
        if not raw:
            return None
        multiplier = 1.0
        for suffix, factor in (("bil", 1_000_000_000.0), ("bi", 1_000_000_000.0), ("bn", 1_000_000_000.0), ("b", 1_000_000_000.0), ("mi", 1_000_000.0), ("m", 1_000_000.0)):
            if raw.endswith(suffix):
                raw = raw[:-len(suffix)]
                multiplier = factor
                break
        if not raw:
            return None
        if "," in raw and "." in raw:
            # Brazilian full-number formatting: 2.500.000.000,50
            if raw.rfind(",") > raw.rfind("."):
                raw = raw.replace(".", "").replace(",", ".")
            else:
                raw = raw.replace(",", "")
        elif "," in raw:
            raw = raw.replace(",", ".")
        elif multiplier == 1.0 and raw.count(".") > 1:
            raw = raw.replace(".", "")
        try:
            value = float(raw) * multiplier
        except ValueError:
            return None
        return max(0, int(round(value)))

    @staticmethod
    def _format_full_isk(value: int | float) -> str:
        return f"{int(round(float(value))):,}".replace(",", ".") + " ISK"

    def finish_current_run(self) -> None:
        escalations = self._escalations()
        if not escalations:
            QMessageBox.information(self, self.tr("teamwork_finish_run"), self.tr("teamwork_no_run_to_finish"))
            return
        pending = [entry for entry in escalations if str(entry.get("status", "active")) == "active"]
        if pending:
            answer = QMessageBox.question(
                self,
                self.tr("teamwork_finish_run"),
                self.tr("teamwork_finish_with_pending", count=len(pending)),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            if answer != QMessageBox.StandardButton.Yes:
                return
        default_name = datetime.now().strftime("Run %d/%m/%Y %H:%M")
        name, ok = QInputDialog.getText(
            self, self.tr("teamwork_finish_run"), self.tr("teamwork_run_name"), text=default_name
        )
        if not ok:
            return
        completed_at = datetime.now().isoformat(timespec="seconds")
        completed_escalations = complete_run_escalations(
            self._escalations(), completed_at
        )
        self.config.set("teamwork_escalations", completed_escalations)
        # Keep linked entries in My Escalations consistent before the immutable
        # run snapshot is moved to history. This also freezes their timers.
        for entry in completed_escalations:
            self.escalationChanged.emit(dict(entry))
        self.refresh_summary()
        result = getattr(self, "_last_teamwork_result", {})
        minimum_loot = float(self.config.get("teamwork_minimum_loot_millions", 220.0) or 220.0)
        try:
            archived = self.ledger.archive_run(
                name=str(name or default_name),
                members=self._members(),
                escalations=completed_escalations,
                result=result if isinstance(result, dict) else {},
                minimum_loot_millions=minimum_loot,
            )
        except OSError as exc:
            QMessageBox.critical(self, self.tr("teamwork_finish_run"), self.tr("teamwork_ledger_error", error=str(exc)))
            return
        archived_source_ids = [
            str(entry.get("source_escalation_id", "") or "")
            for entry in completed_escalations
            if str(entry.get("source_escalation_id", "") or "")
        ]
        if archived_source_ids:
            self.archivedEscalations.emit(archived_source_ids)
        # Closing a run resets only the live run. Members/aliases stay ready for
        # the next fleet, while the immutable accounting snapshot lives in the
        # dedicated ledger and its automatic backups.
        self.config.set("teamwork_escalations", [])
        self.refresh_all()
        self.runChanged.emit()
        QMessageBox.information(
            self,
            self.tr("teamwork_finish_run"),
            self.tr("teamwork_run_archived", name=str(archived.get("name", ""))),
        )
        self.refresh_history_dialog()

    def show_history_dialog(self) -> None:
        self.refresh_history_dialog()
        self.history_dialog.show()
        self.history_dialog.raise_()
        self.history_dialog.activateWindow()

    def _selected_history_run_ids(self) -> list[str]:
        if not hasattr(self, "history_runs_table"):
            return []
        values: list[str] = []
        for item in self.history_runs_table.selectedItems():
            root = item.parent() or item
            run_id = str(root.data(0, Qt.ItemDataRole.UserRole) or "").strip()
            if run_id and run_id not in values:
                values.append(run_id)
        return values

    def _selected_history_runs(self) -> list[dict[str, object]]:
        ids = set(self._selected_history_run_ids())
        if not ids:
            return []
        return [
            run for run in self.ledger.unsettled_runs()
            if str(run.get("id", "") or "") in ids
        ]

    def _selected_history_settlements(self) -> list[dict[str, object]]:
        selected_ids = set(self._selected_history_run_ids())
        if not selected_ids:
            return []
        settlement_ids = {
            str(run.get("settlement_id", "") or "").strip()
            for run in self.ledger.runs()
            if str(run.get("id", "") or "") in selected_ids
            and str(run.get("settlement_id", "") or "").strip()
        }
        return [
            settlement for settlement in self.ledger.settlements()
            if str(settlement.get("id", "") or "") in settlement_ids
        ]

    def _update_selected_run_actions(self) -> None:
        selected = self._selected_history_runs()
        if hasattr(self, "settle_selected_button"):
            self.settle_selected_button.setEnabled(bool(selected) and bool(self._parse_isk_value(self.net_sale_edit.text())))
        if hasattr(self, "history_delete_selected_button"):
            self.history_delete_selected_button.setEnabled(bool(self._selected_history_run_ids()))
        if hasattr(self, "history_copy_receipt_button"):
            self.history_copy_receipt_button.setEnabled(bool(self._selected_history_settlements()))

    @staticmethod
    def _history_member_rows(run: dict[str, object]) -> list[dict[str, object]]:
        return TeamworkLedgerStore.credit_history_rows([run])

    def refresh_history_dialog(self) -> None:
        if not hasattr(self, "history_runs_table"):
            return
        runs = sorted(
            self.ledger.runs(),
            key=lambda run: str(run.get("closed_at", "")),
            reverse=True,
        )
        settlements = {
            str(item.get("id", "") or ""): item
            for item in self.ledger.settlements()
            if isinstance(item, dict)
        }
        previously_selected = set(self._selected_history_run_ids())
        self.history_runs_table.clear()
        for run in runs:
            run_id = str(run.get("id", "") or "")
            settlement_id = str(run.get("settlement_id", "") or "")
            settlement = settlements.get(settlement_id, {})
            net_sale = int(settlement.get("net_sale_isk", 0) or 0) if isinstance(settlement, dict) else 0
            escalations = run.get("escalations", [])
            escalation_count = len(escalations) if isinstance(escalations, list) else 0
            root_values = [
                str(run.get("closed_at", "") or "").replace("T", " "),
                str(run.get("name", "") or ""),
                self.tr("teamwork_history_expand_members"),
                str(escalation_count),
                self._format_money(float(run.get("total_investment_millions", 0.0) or 0.0)),
                self._format_money(float(run.get("total_recorded_loot_millions", 0.0) or 0.0)),
                self._format_money(float(run.get("total_estimated_profit_millions", 0.0) or 0.0)),
                self.tr("teamwork_ledger_settled") if bool(run.get("settled", False)) else self.tr("teamwork_ledger_pending"),
                self._format_full_isk(net_sale) if net_sale > 0 else "—",
                "",
            ]
            root = QTreeWidgetItem(root_values)
            root.setData(0, Qt.ItemDataRole.UserRole, run_id)
            root.setFirstColumnSpanned(False)
            self.history_runs_table.addTopLevelItem(root)
            settlement_payouts = settlement.get("payouts", []) if isinstance(settlement, dict) else []
            payout_by_member: dict[str, dict[str, object]] = {}
            if isinstance(settlement_payouts, list):
                for payout in settlement_payouts:
                    if not isinstance(payout, dict):
                        continue
                    member_id = str(payout.get("member_id", "") or "").strip()
                    name_key = str(payout.get("name", "") or "").strip().casefold()
                    if member_id:
                        payout_by_member[f"id:{member_id}"] = payout
                    if name_key:
                        payout_by_member[f"name:{name_key}"] = payout
            for credit in self._history_member_rows(run):
                member_id = str(credit.get("member_id", "") or "").strip()
                name_key = str(credit.get("name", "") or "").strip().casefold()
                payout = payout_by_member.get(f"id:{member_id}") if member_id else None
                if payout is None and name_key:
                    payout = payout_by_member.get(f"name:{name_key}")
                settlement_payment = ""
                if isinstance(payout, dict):
                    amount = int(payout.get("payout_isk", 0) or 0)
                    deduction = int(payout.get("reimbursement_deduction_isk", 0) or 0)
                    reimbursement = int(payout.get("reimbursement_receive_isk", 0) or 0)
                    details: list[str] = []
                    if deduction > 0:
                        details.append(f"{self.tr('teamwork_receipt_mail_tax')} - {self._format_full_isk(deduction)}")
                    if reimbursement > 0:
                        details.append(f"{self.tr('teamwork_receipt_mail_reimbursement')} + {self._format_full_isk(reimbursement)}")
                    detail_text = f" ({' / '.join(details)})" if details else ""
                    settlement_payment = f"{self._format_full_isk(amount)}{detail_text}"
                child_values = [
                    "",
                    "",
                    str(credit.get("name", "") or ""),
                    "",
                    self._format_money(float(credit.get("investment_share_millions", 0.0) or 0.0)),
                    self._format_money(float(credit.get("estimated_loot_millions", 0.0) or 0.0)),
                    self._format_money(float(credit.get("estimated_profit_millions", 0.0) or 0.0)),
                    "",
                    "",
                    settlement_payment,
                ]
                child = QTreeWidgetItem(child_values)
                child.setData(0, Qt.ItemDataRole.UserRole, run_id)
                root.addChild(child)
            root.setExpanded(False)
            if run_id in previously_selected:
                root.setSelected(True)
        pending_count = sum(1 for run in runs if not bool(run.get("settled", False)))
        pending_members = len(self.ledger.aggregate_member_weights(self.ledger.unsettled_runs()))
        self.history_status_label.setText(
            self.tr("teamwork_history_pending_pool", count=pending_count, members=pending_members)
        )
        self.refresh_sale_preview()
        self._update_selected_run_actions()

    def _preview_for_runs(self, runs: list[dict[str, object]], sale_value: int) -> list[dict[str, object]]:
        return self.ledger.payout_preview(runs, sale_value)

    def refresh_sale_preview(self) -> None:
        if not hasattr(self, "sale_payouts_table"):
            return
        runs = self.ledger.unsettled_runs()
        sale_value = self._parse_isk_value(self.net_sale_edit.text()) or 0
        preview = self.ledger.outstanding_payout_preview(sale_value)
        self._last_sale_preview = preview
        self.sale_payouts_table.setRowCount(0)
        for row, member in enumerate(preview):
            self.sale_payouts_table.insertRow(row)
            values = (
                str(member.get("name", "") or ""),
                self._format_money(float(member.get("estimated_loot_millions", 0.0) or 0.0)),
                f"{float(member.get('share_percent', 0.0) or 0.0):.2f}%",
                self._format_full_isk(int(member.get("gross_payout_isk", 0) or 0)),
                self._format_full_isk(int(member.get("reimbursement_deduction_isk", 0) or 0)),
                self._format_full_isk(int(member.get("reimbursement_receive_isk", 0) or 0)),
                self._format_full_isk(int(member.get("payout_isk", 0) or 0)),
                self._format_full_isk(int(member.get("actual_profit_isk", 0) or 0)),
            )
            for column, value in enumerate(values):
                item = QTableWidgetItem(value)
                if column == 4 and int(member.get("reimbursement_deduction_isk", 0) or 0) > 0:
                    item.setForeground(Qt.GlobalColor.red)
                if column in {5, 6} and int(member.get("payout_isk", 0) or 0) > 0:
                    item.setForeground(Qt.GlobalColor.green)
                self.sale_payouts_table.setItem(row, column, item)
        valid = bool(runs) and sale_value > 0 and any(int(row.get("payout_isk", 0) or 0) != 0 for row in preview)
        self.settle_sale_button.setEnabled(valid)
        self.copy_sale_button.setEnabled(valid)
        self._update_selected_run_actions()

    def _sale_payouts_text(self, preview: object = None) -> str:
        values = preview if isinstance(preview, list) else getattr(self, "_last_sale_preview", [])
        if not isinstance(values, list) or not values:
            return self.tr("teamwork_no_sale_preview")
        lines = [f"**{self.tr('teamwork_sale_distribution')}**"]
        for row in values:
            if not isinstance(row, dict):
                continue
            payout = int(row.get("payout_isk", 0) or 0)
            gross = int(row.get("gross_payout_isk", payout) or 0)
            deduction = int(row.get("reimbursement_deduction_isk", 0) or 0)
            reimbursement = int(row.get("reimbursement_receive_isk", 0) or 0)
            if gross == 0 and payout == 0 and deduction == 0 and reimbursement == 0:
                continue
            adjustment = []
            if deduction:
                adjustment.append(f"-{self._format_full_isk(deduction)}")
            if reimbursement:
                adjustment.append(f"+{self._format_full_isk(reimbursement)}")
            suffix = f" ({' / '.join(adjustment)})" if adjustment else ""
            lines.append(f"{row.get('name', '')}: {self._format_full_isk(payout)}{suffix}")
        return "\n".join(lines)

    def copy_sale_payouts(self) -> None:
        QApplication.clipboard().setText(self._sale_payouts_text())
        self.history_status_label.setText(self.tr("teamwork_payments_copied"))

    def _settle_runs(self, runs: list[dict[str, object]], *, selected_only: bool) -> None:
        sale_value = self._parse_isk_value(self.net_sale_edit.text())
        if not runs or not sale_value:
            return
        preview = self._preview_for_runs(runs, sale_value)
        confirm_key = "teamwork_settle_selected_confirm" if selected_only else "teamwork_settle_sale_confirm"
        answer = QMessageBox.question(
            self,
            self.tr("teamwork_settle_sale"),
            self.tr(confirm_key, count=len(runs), value=self._format_full_isk(sale_value)),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        receipt_text = self._receipt_text_for_payouts(preview, sale_value)
        try:
            settlement = self.ledger.settle_runs(
                [str(run.get("id", "") or "") for run in runs],
                net_sale_isk=sale_value,
                receipt_text=receipt_text,
            )
        except (OSError, ValueError) as exc:
            QMessageBox.critical(self, self.tr("teamwork_settle_sale"), self.tr("teamwork_ledger_error", error=str(exc)))
            return
        QApplication.clipboard().setText(self._sale_payouts_text(preview))
        self.net_sale_edit.clear()
        self.refresh_history_dialog()
        self._send_settlement_receipt(settlement)
        QMessageBox.information(
            self, self.tr("teamwork_settle_sale"),
            self.tr("teamwork_sale_settled", count=len(settlement.get("run_ids", []))),
        )

    def settle_all_runs(self) -> None:
        self._settle_runs(self.ledger.unsettled_runs(), selected_only=False)

    def settle_selected_runs(self) -> None:
        runs = self._selected_history_runs()
        if not runs:
            QMessageBox.information(self, self.tr("teamwork_settle_sale"), self.tr("teamwork_select_runs_first"))
            return
        self._settle_runs(runs, selected_only=True)

    def delete_selected_runs(self) -> None:
        run_ids = self._selected_history_run_ids()
        if not run_ids:
            return
        answer = QMessageBox.question(
            self, self.tr("teamwork_delete_selected_runs"),
            self.tr("teamwork_delete_selected_runs_confirm", count=len(run_ids)),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        try:
            result = self.ledger.delete_runs(run_ids)
        except OSError as exc:
            QMessageBox.critical(self, self.tr("teamwork_history_title"), self.tr("teamwork_ledger_error", error=str(exc)))
            return
        self.refresh_history_dialog()
        self.history_status_label.setText(self.tr("teamwork_runs_deleted", count=int(result.get("runs", 0) or 0)))

    def _save_receipt_settings(self) -> None:
        if self._loading or not hasattr(self, "receipt_auto_send"):
            return
        values = {
            "teamwork_receipt_auto_send": self.receipt_auto_send.isChecked(),
            "teamwork_receipt_sender_character_id": int(self.receipt_sender_combo.currentData() or 0),
            "teamwork_receipt_include_paid_members": self.receipt_include_members.isChecked(),
            "teamwork_receipt_extra_recipients": self.receipt_extra_edit.text().strip(),
            "teamwork_receipt_subject": self.receipt_subject_edit.text().strip(),
            "teamwork_receipt_intro": self.receipt_intro_edit.text().strip(),
            "teamwork_receipt_footer": self.receipt_footer_edit.text().strip(),
            "teamwork_receipt_color_tax": str(self.receipt_tax_color_combo.currentData() or EVE_MAIL_COLORS["red"]),
            "teamwork_receipt_color_net": str(self.receipt_net_color_combo.currentData() or EVE_MAIL_COLORS["green"]),
            "teamwork_receipt_color_total": str(self.receipt_total_color_combo.currentData() or EVE_MAIL_COLORS["yellow"]),
        }
        self.config.data.update(values)
        self.config.save()

    def _load_receipt_settings(self) -> None:
        if not hasattr(self, "receipt_auto_send"):
            return
        self._loading = True
        try:
            self.receipt_auto_send.setChecked(bool(self.config.get("teamwork_receipt_auto_send", False)))
            self.receipt_include_members.setChecked(bool(self.config.get("teamwork_receipt_include_paid_members", True)))
            self.receipt_extra_edit.setText(str(self.config.get("teamwork_receipt_extra_recipients", "") or ""))
            self.receipt_subject_edit.setText(str(self.config.get("teamwork_receipt_subject", "") or ""))
            self.receipt_intro_edit.setText(str(self.config.get("teamwork_receipt_intro", "") or ""))
            self.receipt_footer_edit.setText(str(self.config.get("teamwork_receipt_footer", "") or ""))
            for combo, key, fallback in (
                (self.receipt_tax_color_combo, "teamwork_receipt_color_tax", EVE_MAIL_COLORS["red"]),
                (self.receipt_net_color_combo, "teamwork_receipt_color_net", EVE_MAIL_COLORS["green"]),
                (self.receipt_total_color_combo, "teamwork_receipt_color_total", EVE_MAIL_COLORS["yellow"]),
            ):
                normalized = safe_eve_color(self.config.get(key, fallback), fallback)
                index = combo.findData(normalized)
                combo.setCurrentIndex(max(0, index))
        finally:
            self._loading = False

    def _receipt_recipient_names(self, settlement: dict[str, object]) -> list[str]:
        names: list[str] = []
        payouts = settlement.get("payouts", [])
        if self.receipt_include_members.isChecked() and isinstance(payouts, list):
            names.extend(payment_member_names(row for row in payouts if isinstance(row, dict)))
        extra = self.receipt_extra_edit.text().replace("\n", ",")
        names.extend(part.strip() for part in extra.split(",") if part.strip())
        return list(dict.fromkeys(name for name in names if name))

    def _receipt_text_for_payouts(self, payouts: object, total_sale_isk: int) -> str:
        payout_rows = [dict(row) for row in payouts if isinstance(row, dict)] if isinstance(payouts, list) else []
        configured_footer = str(self.config.get("teamwork_receipt_footer", "") or "").strip()
        return build_teamwork_receipt_text(
            payout_rows,
            total_sale_isk=int(total_sale_isk or 0),
            intro=str(self.config.get("teamwork_receipt_intro", "") or ""),
            footer=configured_footer or self.tr("teamwork_receipt_default_footer"),
            title=self.tr("teamwork_receipt_mail_title"),
            tax_label=self.tr("teamwork_receipt_mail_tax"),
            reimbursement_label=self.tr("teamwork_receipt_mail_reimbursement"),
            profit_label=self.tr("teamwork_receipt_mail_profit"),
            total_label=self.tr("teamwork_receipt_mail_total"),
        )

    def _settlement_receipt_text(self, settlement: dict[str, object]) -> str:
        stored = str(settlement.get("receipt_text", "") or "").strip()
        if stored:
            return stored
        return self._receipt_text_for_payouts(
            settlement.get("payouts", []),
            int(settlement.get("net_sale_isk", 0) or 0),
        )

    def copy_history_receipt(self) -> None:
        settlements = self._selected_history_settlements()
        if not settlements:
            return
        receipts = [self._settlement_receipt_text(settlement) for settlement in settlements]
        QApplication.clipboard().setText("\n\n--------------------\n\n".join(receipts))
        self.history_status_label.setText(self.tr("teamwork_receipt_copied"))

    def _send_settlement_receipt(self, settlement: dict[str, object]) -> None:
        if not bool(self.config.get("teamwork_receipt_auto_send", False)):
            return
        try:
            sender_id = int(self.config.get("teamwork_receipt_sender_character_id", 0) or 0)
        except (TypeError, ValueError):
            sender_id = 0
        sender = next(
            (dict(item) for item in self.get_esi_characters() if int(item.get("character_id", 0) or 0) == sender_id),
            None,
        )
        if sender is None:
            self.history_status_label.setText(self.tr("teamwork_receipt_sender_missing"))
            return
        names = self._receipt_recipient_names(settlement)
        if not names:
            self.history_status_label.setText(self.tr("teamwork_receipt_recipients_missing"))
            return
        payouts = settlement.get("payouts", [])
        payout_rows = [dict(row) for row in payouts if isinstance(row, dict)] if isinstance(payouts, list) else []
        configured_subject = str(self.config.get("teamwork_receipt_subject", "") or "").strip()
        configured_footer = str(self.config.get("teamwork_receipt_footer", "") or "").strip()
        subject = configured_subject or self.tr("teamwork_receipt_default_subject")
        body = build_teamwork_receipt_html(
            payout_rows,
            total_sale_isk=int(settlement.get("net_sale_isk", 0) or 0),
            intro=str(self.config.get("teamwork_receipt_intro", "") or ""),
            footer=configured_footer or self.tr("teamwork_receipt_default_footer"),
            tax_color=str(self.config.get("teamwork_receipt_color_tax", EVE_MAIL_COLORS["red"]) or EVE_MAIL_COLORS["red"]),
            net_color=str(self.config.get("teamwork_receipt_color_net", EVE_MAIL_COLORS["green"]) or EVE_MAIL_COLORS["green"]),
            total_color=str(self.config.get("teamwork_receipt_color_total", EVE_MAIL_COLORS["yellow"]) or EVE_MAIL_COLORS["yellow"]),
            title=self.tr("teamwork_receipt_mail_title"),
            tax_label=self.tr("teamwork_receipt_mail_tax"),
            reimbursement_label=self.tr("teamwork_receipt_mail_reimbursement"),
            profit_label=self.tr("teamwork_receipt_mail_profit"),
            total_label=self.tr("teamwork_receipt_mail_total"),
        )
        task_key = f"teamwork_receipt_{str(settlement.get('id', '') or uuid.uuid4().hex)[:16]}"

        def task() -> object:
            resolved = self.esi_client.resolve_mail_recipients(names)
            resolved_names = {str(item.get("name", "") or "").casefold() for item in resolved}
            missing = [name for name in names if name.casefold() not in resolved_names]
            if not resolved:
                raise ValueError("No configured Teamwork receipt recipient could be resolved by ESI")
            mail_id = self.esi_client.send_mail_to_recipients(
                sender, DEFAULT_ESI_CLIENT_ID, resolved, subject, body
            )
            return {"mail_id": mail_id, "resolved": resolved, "missing": missing}

        def success(result: object) -> None:
            payload = result if isinstance(result, dict) else {}
            missing = payload.get("missing", [])
            if isinstance(missing, list) and missing:
                self.history_status_label.setText(
                    self.tr("teamwork_receipt_sent_missing", names=", ".join(str(value) for value in missing))
                )
            else:
                self.history_status_label.setText(self.tr("teamwork_receipt_sent"))

        def failure(error: str) -> None:
            self.history_status_label.setText(self.tr("teamwork_receipt_failed", error=error))

        if not self.background_tasks.start(task_key, task, on_success=success, on_error=failure):
            self.history_status_label.setText(self.tr("teamwork_receipt_busy"))

    def export_history(self) -> None:
        default_name = f"PEARL-Teamwork-History-{datetime.now().strftime('%Y%m%d-%H%M%S')}.csv"
        path_text, selected_filter = QFileDialog.getSaveFileName(
            self,
            self.tr("teamwork_export_history"),
            default_name,
            "CSV (*.csv);;JSON (*.json)",
        )
        if not path_text:
            return
        path = Path(path_text)
        try:
            if path.suffix.lower() == ".json" or "JSON" in selected_filter:
                if path.suffix.lower() != ".json":
                    path = path.with_suffix(".json")
                self.ledger.export_json(path)
            else:
                if path.suffix.lower() != ".csv":
                    path = path.with_suffix(".csv")
                self.ledger.export_csv(path)
        except OSError as exc:
            QMessageBox.critical(self, self.tr("teamwork_export_history"), self.tr("teamwork_ledger_error", error=str(exc)))
            return
        self.history_status_label.setText(self.tr("teamwork_history_exported", path=str(path)))


    def import_history(self) -> None:
        path_text, _selected_filter = QFileDialog.getOpenFileName(
            self,
            self.tr("teamwork_import_history"),
            "",
            "PEARL Teamwork JSON (*.json);;JSON (*.json)",
        )
        if not path_text:
            return
        try:
            result = self.ledger.import_json(Path(path_text))
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            QMessageBox.critical(
                self,
                self.tr("teamwork_import_history"),
                self.tr("teamwork_ledger_error", error=str(exc)),
            )
            return
        self.refresh_history_dialog()
        self.history_status_label.setText(
            self.tr(
                "teamwork_history_imported",
                runs=int(result.get("runs", 0)),
                settlements=int(result.get("settlements", 0)),
            )
        )

    def clear_history(self) -> None:
        answer = QMessageBox.warning(
            self,
            self.tr("teamwork_clear_history"),
            self.tr("teamwork_clear_history_body"),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        try:
            backup = self.ledger.clear_history()
        except OSError as exc:
            QMessageBox.critical(
                self,
                self.tr("teamwork_clear_history"),
                self.tr("teamwork_ledger_error", error=str(exc)),
            )
            return
        self.net_sale_edit.clear()
        self.refresh_history_dialog()
        self.history_status_label.setText(
            self.tr(
                "teamwork_history_cleared",
                backup=str(backup) if backup is not None else self.tr("teamwork_history_no_backup"),
            )
        )

    def _members(self) -> list[dict[str, object]]:
        return normalize_members(self.config.get("teamwork_members", []))

    def _escalations(self) -> list[dict[str, object]]:
        return normalize_escalations(self.config.get("teamwork_escalations", []))

    @staticmethod
    def _format_money(value: float) -> str:
        text = f"{float(value):,.1f}".replace(",", "X").replace(".", ",").replace("X", ".")
        return f"{text} M"

    @staticmethod
    def _parse_money(text: str) -> float | None:
        raw = str(text or "").strip().lower().replace("isk", "").replace("mi", "").replace("m", "").strip()
        if not raw:
            return None
        if "," in raw and "." in raw:
            raw = raw.replace(".", "").replace(",", ".")
        elif "," in raw:
            raw = raw.replace(",", ".")
        try:
            return max(0.0, float(raw))
        except ValueError:
            return None

    def _save_escalations(self, values: list[dict[str, object]]) -> None:
        self.config.set("teamwork_escalations", normalize_escalations(values))
        self.refresh_all()
        self.runChanged.emit()

    def add_manual_member(self) -> None:
        name = self.member_name_edit.text().strip()
        if not name:
            return
        aliases = [value.strip() for value in self.member_aliases_edit.text().split(",") if value.strip()]
        members = self._members()
        existing = member_for_character(members, name)
        if existing:
            self.fleet_status_label.setText(self.tr("teamwork_member_exists", name=name))
            return
        members.append({
            "id": uuid.uuid4().hex,
            "name": name,
            "aliases": aliases,
            "character_ids": [],
            "active": True,
        })
        self.config.set("teamwork_members", members)
        self.member_name_edit.clear()
        self.member_aliases_edit.clear()
        self.refresh_all()

    def _update_member(self, member_id: str, key: str, value: object) -> None:
        if self._loading:
            return
        members = self._members()
        for member in members:
            if str(member.get("id", "")) == member_id:
                member[key] = value
                break
        self.config.set("teamwork_members", members)
        self.refresh_all()

    def _remove_member_ids(self, member_ids: object) -> None:
        ids = {str(value or "") for value in member_ids} if isinstance(member_ids, (list, tuple, set)) else set()
        ids.discard("")
        if not ids:
            return
        members = [member for member in self._members() if str(member.get("id", "")) not in ids]
        escalations = self._escalations()
        for escalation in escalations:
            escalation["participants"] = [
                value for value in escalation.get("participants", []) if str(value) not in ids
            ]
            if str(escalation.get("payer_member_id", "")) in ids:
                escalation["payer_member_id"] = ""
        if str(self.config.get("teamwork_default_payer_member_id", "") or "") in ids:
            self.config.data["teamwork_default_payer_member_id"] = ""
        self.config.data["teamwork_members"] = members
        self.config.data["teamwork_escalations"] = escalations
        self.config.save()
        self.refresh_all()

    def remove_member(self, member_id: str) -> None:
        self._remove_member_ids([member_id])

    def remove_selected_members(self) -> None:
        selected_rows = sorted({index.row() for index in self.members_table.selectionModel().selectedRows()})
        ids = [self._member_row_ids[row] for row in selected_rows if 0 <= row < len(getattr(self, "_member_row_ids", []))]
        self._remove_member_ids(ids)

    def remove_all_members(self) -> None:
        members = self._members()
        if not members:
            return
        answer = QMessageBox.question(
            self, self.tr("teamwork_members_group"), self.tr("teamwork_remove_all_members_confirm", count=len(members)),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, QMessageBox.StandardButton.No,
        )
        if answer == QMessageBox.StandardButton.Yes:
            self._remove_member_ids([str(member.get("id", "") or "") for member in members])

    def _save_minimum_loot(self) -> None:
        value = self._parse_money(self.minimum_loot_edit.text())
        if value is None:
            value = float(self.config.get("teamwork_minimum_loot_millions", 220.0) or 220.0)
        self.config.set("teamwork_minimum_loot_millions", value)
        self.refresh_summary()

    def _save_default_payer(self) -> None:
        if self._loading:
            return
        self.config.set("teamwork_default_payer_member_id", str(self.default_payer_combo.currentData() or ""))

    def prompt_add_escalation(self) -> None:
        system, accepted = QInputDialog.getText(
            self,
            self.tr("teamwork_add_escalation"),
            self.tr("teamwork_add_escalation_prompt"),
        )
        normalized = str(system or "").strip().upper()
        if accepted and normalized:
            self.createEscalationRequested.emit(normalized)

    def prompt_add_active_escalations(self) -> None:
        linked = {str(entry.get("source_escalation_id", "") or "") for entry in self._escalations()}
        candidates = [
            dict(entry) for entry in self.get_my_escalations()
            if str(entry.get("id", "") or "") not in linked
            and str(entry.get("status", "purchased") or "purchased").casefold() in {"purchased", "active", "in_progress"}
        ]
        if not candidates:
            QMessageBox.information(self, self.tr("teamwork_add_active_escalations"), self.tr("teamwork_no_unsynced_active"))
            return
        dialog = QDialog(self)
        dialog.setWindowTitle(self.tr("teamwork_add_active_escalations"))
        dialog.resize(520, 440)
        layout = QVBoxLayout(dialog)
        hint = QLabel(self.tr("teamwork_add_active_hint"))
        hint.setWordWrap(True)
        layout.addWidget(hint)
        values = QListWidget()
        for entry in candidates:
            system = str(entry.get("system", "") or "").strip().upper()
            region = str(entry.get("region", "") or "").strip()
            label = f"{system} · {region}" if region else system
            item = QListWidgetItem(label)
            item.setData(Qt.ItemDataRole.UserRole, str(entry.get("id", "") or ""))
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            item.setCheckState(Qt.CheckState.Unchecked)
            values.addItem(item)
        layout.addWidget(values)
        row = QHBoxLayout()
        select_all = QPushButton(self.tr("select_all"))
        select_all.clicked.connect(lambda: [values.item(i).setCheckState(Qt.CheckState.Checked) for i in range(values.count())])
        row.addWidget(select_all)
        row.addStretch()
        cancel = QPushButton(self.tr("cancel"))
        ok = QPushButton(self.tr("ok"))
        cancel.clicked.connect(dialog.reject)
        ok.clicked.connect(dialog.accept)
        row.addWidget(cancel)
        row.addWidget(ok)
        layout.addLayout(row)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        selected_ids = {
            str(values.item(i).data(Qt.ItemDataRole.UserRole) or "")
            for i in range(values.count())
            if values.item(i).checkState() == Qt.CheckState.Checked
        }
        selected_sources = [entry for entry in candidates if str(entry.get("id", "") or "") in selected_ids]
        if not selected_sources:
            return
        members = self._members()
        active_members = [str(member.get("id", "") or "") for member in members if bool(member.get("active", True))]
        default_payer = str(self.config.get("teamwork_default_payer_member_id", "") or "")
        escalations, added, updated = merge_source_escalations_into_run(
            self._escalations(), selected_sources,
            active_member_ids=active_members, default_payer_member_id=default_payer,
        )
        self.config.set("teamwork_escalations", escalations)
        self.fleet_status_label.setText(self.tr("teamwork_sync_result", added=added, updated=updated))
        self.refresh_all()
        self.runChanged.emit()

<<<<<<< HEAD
    def edit_all_participants(self) -> None:
        escalations = self._escalations()
        members = self._members()
        if not escalations or not members:
            return
        dialog = QDialog(self)
        dialog.setWindowTitle(self.tr("teamwork_bulk_participants_title"))
        dialog.resize(520, 520)
        layout = QVBoxLayout(dialog)
        hint = QLabel(self.tr("teamwork_bulk_participants_hint"))
        hint.setWordWrap(True)
        layout.addWidget(hint)
        member_list = QListWidget()
        for member in members:
            member_id = str(member.get("id", "") or "")
            item = QListWidgetItem(str(member.get("name", "") or member_id))
            item.setData(Qt.ItemDataRole.UserRole, member_id)
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            item.setCheckState(
                Qt.CheckState.Checked if bool(member.get("active", True)) else Qt.CheckState.Unchecked
            )
            member_list.addItem(item)
        layout.addWidget(member_list, 1)
        only_unfinished = QCheckBox(self.tr("teamwork_bulk_only_unfinished"))
        only_unfinished.setChecked(True)
        layout.addWidget(only_unfinished)
        buttons = QHBoxLayout()
        select_all = QPushButton(self.tr("select_all"))
        select_all.clicked.connect(
            lambda: [member_list.item(i).setCheckState(Qt.CheckState.Checked) for i in range(member_list.count())]
        )
        clear_all = QPushButton(self.tr("clear_visible"))
        clear_all.clicked.connect(
            lambda: [member_list.item(i).setCheckState(Qt.CheckState.Unchecked) for i in range(member_list.count())]
        )
        buttons.addWidget(select_all)
        buttons.addWidget(clear_all)
        buttons.addStretch()
        cancel = QPushButton(self.tr("cancel"))
        ok = QPushButton(self.tr("ok"))
        cancel.clicked.connect(dialog.reject)
        ok.clicked.connect(dialog.accept)
        buttons.addWidget(cancel)
        buttons.addWidget(ok)
        layout.addLayout(buttons)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        participant_ids = [
            str(member_list.item(i).data(Qt.ItemDataRole.UserRole) or "")
            for i in range(member_list.count())
            if member_list.item(i).checkState() == Qt.CheckState.Checked
        ]
        escalations, changed = apply_participant_standard(
            escalations, participant_ids, only_unfinished=only_unfinished.isChecked()
        )
        if changed:
            self.config.set("teamwork_escalations", escalations)
            self.refresh_all()
            self.runChanged.emit()
        self.fleet_status_label.setText(
            self.tr("teamwork_bulk_participants_applied", count=changed)
        )

    def _selected_escalation_ids(self) -> list[str]:
        rows = sorted({index.row() for index in self.escalations_table.selectedIndexes()})
        result: list[str] = []
        for row in rows:
            item = self.escalations_table.item(row, 1)
            entry_id = str(item.data(Qt.ItemDataRole.UserRole) or "") if item is not None else ""
            if entry_id:
                result.append(entry_id)
        return result

    def remove_selected_escalations(self) -> None:
        selected_ids = set(self._selected_escalation_ids())
        if not selected_ids:
            return
        answer = QMessageBox.question(
            self,
            self.tr("teamwork_escalations_group"),
            self.tr("teamwork_remove_selected_escalations_confirm", count=len(selected_ids)),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        self._save_escalations([
            entry for entry in self._escalations()
            if str(entry.get("id", "") or "") not in selected_ids
        ])

    def remove_all_escalations(self) -> None:
        escalations = self._escalations()
        if not escalations:
            return
        answer = QMessageBox.question(
            self,
            self.tr("teamwork_escalations_group"),
            self.tr("teamwork_remove_all_escalations_confirm", count=len(escalations)),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer == QMessageBox.StandardButton.Yes:
            self._save_escalations([])

=======
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
    def show_escalation_context_menu(self, position) -> None:  # type: ignore[no-untyped-def]
        row = self.escalations_table.rowAt(position.y())
        if row < 0:
            return
        system_item = self.escalations_table.item(row, 1)
        system = str(system_item.text() if system_item is not None else "").strip().upper()
        if not system:
            return
        menu = QMenu(self.escalations_table)
        quick = menu.addAction(self.tr("teamwork_quick_jump"))
        destination_menu = menu.addMenu(self.tr("teamwork_send_destination"))
        all_action = destination_menu.addAction(self.tr("map_destination_all"))
        target_actions: dict[object, object] = {all_action: "all"}
        for character in self.get_esi_characters():
            character_id = int(character.get("character_id", 0) or 0)
            if not character_id:
                continue
            action = destination_menu.addAction(str(character.get("name", "") or character_id))
            target_actions[action] = character_id
        chosen = menu.exec(self.escalations_table.viewport().mapToGlobal(position))
        if chosen is quick:
            self.quickRouteRequested.emit(system)
        elif chosen in target_actions:
            self.destinationRequested.emit(system, target_actions[chosen])

    def sync_from_my_escalations(self) -> None:
        before_route_state = route_membership_state(self._escalations())
        members = self._members()
        active_members = [str(member["id"]) for member in members if bool(member.get("active", True))]
        default_payer = str(
            self.default_payer_combo.currentData()
            or self.config.get("teamwork_default_payer_member_id", "")
            or ""
        )
        escalations, added, updated = merge_source_escalations_into_run(
            self._escalations(),
            self.get_my_escalations(),
            active_member_ids=active_members,
            default_payer_member_id=default_payer,
        )
        self.config.set("teamwork_escalations", escalations)
        self.fleet_status_label.setText(
            self.tr("teamwork_sync_result", added=added, updated=updated)
        )
        self.refresh_all()
        after_route_state = route_membership_state(escalations)
        if after_route_state != before_route_state:
            self.runChanged.emit()

    def _update_escalation(self, entry_id: str, key: str, value: object) -> None:
        if self._loading:
            return
        entries = self._escalations()
        for entry in entries:
            if str(entry.get("id", "")) != entry_id:
                continue
            entry[key] = value
            if key == "payer_member_id" and value:
                participants = [str(item) for item in entry.get("participants", [])]
                if str(value) not in participants:
                    participants.append(str(value))
                entry["participants"] = participants
            break
        self.config.set("teamwork_escalations", entries)
        changed_entry = next(
            (dict(item) for item in entries if str(item.get("id", "")) == entry_id),
            None,
        )
        if changed_entry is not None:
            self.escalationChanged.emit(changed_entry)
        self.refresh_all()
        if key == "status":
            self.runChanged.emit()

    def _commit_escalation_money(self, entry_id: str, key: str, edit: QLineEdit) -> None:
        value = self._parse_money(edit.text())
        if value is None:
            self.refresh_escalations()
            return
        self._update_escalation(entry_id, key, value)

    def remove_escalation(self, entry_id: str) -> None:
        self._save_escalations([
            entry for entry in self._escalations() if str(entry.get("id", "")) != entry_id
        ])

    def edit_participants(self, entry_id: str) -> None:
        entries = self._escalations()
        entry = next((item for item in entries if str(item.get("id", "")) == entry_id), None)
        if entry is None:
            return
        dialog = QDialog(self)
        dialog.setWindowTitle(self.tr("teamwork_participants_title", system=str(entry.get("system", ""))))
        layout = QVBoxLayout(dialog)
        label = QLabel(self.tr("teamwork_participants_hint"))
        label.setWordWrap(True)
        layout.addWidget(label)
        list_widget = QListWidget()
        list_widget.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        selected = {str(value) for value in entry.get("participants", [])}
        for member in self._members():
            item = QListWidgetItem(str(member.get("name", "")))
            item.setData(Qt.ItemDataRole.UserRole, str(member.get("id", "")))
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            item.setCheckState(
                Qt.CheckState.Checked if str(member.get("id", "")) in selected else Qt.CheckState.Unchecked
            )
            list_widget.addItem(item)
        layout.addWidget(list_widget)
        buttons = QHBoxLayout()
        remove_selected = QPushButton(self.tr("teamwork_remove_selected_participants"))
        remove_selected.clicked.connect(
            lambda: [item.setCheckState(Qt.CheckState.Unchecked) for item in list_widget.selectedItems()]
        )
        remove_all = QPushButton(self.tr("teamwork_remove_all_participants"))
        remove_all.clicked.connect(
            lambda: [list_widget.item(i).setCheckState(Qt.CheckState.Unchecked) for i in range(list_widget.count())]
        )
        buttons.addWidget(remove_selected)
        buttons.addWidget(remove_all)
        buttons.addStretch()
        cancel = QPushButton(self.tr("cancel"))
        ok = QPushButton(self.tr("ok"))
        cancel.clicked.connect(dialog.reject)
        ok.clicked.connect(dialog.accept)
        buttons.addWidget(cancel)
        buttons.addWidget(ok)
        layout.addLayout(buttons)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        participants = [
            str(list_widget.item(index).data(Qt.ItemDataRole.UserRole) or "")
            for index in range(list_widget.count())
            if list_widget.item(index).checkState() == Qt.CheckState.Checked
        ]
        self._update_escalation(entry_id, "participants", participants)

    def refresh_esi_characters(self) -> None:
        selected = self.esi_character_combo.currentData()
        configured_sender = int(self.config.get("teamwork_receipt_sender_character_id", 0) or 0)
        self.esi_character_combo.blockSignals(True)
        self.receipt_sender_combo.blockSignals(True)
        self.esi_character_combo.clear()
        self.receipt_sender_combo.clear()
        self.receipt_sender_combo.addItem(self.tr("teamwork_receipt_no_sender"), 0)
        for character in self.get_esi_characters():
            label = str(character.get("name", "") or character.get("character_id", ""))
            character_id = int(character.get("character_id", 0) or 0)
            self.esi_character_combo.addItem(label, character_id)
            self.receipt_sender_combo.addItem(label, character_id)
        if selected is not None:
            index = self.esi_character_combo.findData(selected)
            if index >= 0:
                self.esi_character_combo.setCurrentIndex(index)
        sender_index = self.receipt_sender_combo.findData(configured_sender)
        self.receipt_sender_combo.setCurrentIndex(max(0, sender_index))
        self.esi_character_combo.blockSignals(False)
        self.receipt_sender_combo.blockSignals(False)

    def import_fleet_members(self) -> None:
        if self.background_tasks.is_active("teamwork_fleet"):
            return
        try:
            character_id = int(self.esi_character_combo.currentData() or 0)
        except (TypeError, ValueError):
            character_id = 0
        record = next(
            (item for item in self.get_esi_characters() if int(item.get("character_id", 0) or 0) == character_id),
            None,
        )
        if record is None:
            self.fleet_status_label.setText(self.tr("teamwork_fleet_select_character"))
            return
        if not EsiClient.record_has_scopes(record, FLEET_ESI_SCOPES):
            self.fleet_status_label.setText(
                self.tr("teamwork_fleet_reconnect", name=str(record.get("name", "")))
            )
            return
        character_record = dict(record)
        self.import_fleet_button.setEnabled(False)
        self.fleet_status_label.setText(self.tr("teamwork_fleet_loading"))

        def task() -> object:
            fleet = self.esi_client.character_fleet(character_record, DEFAULT_ESI_CLIENT_ID)
            fleet_id = int(fleet.get("fleet_id", 0) or 0)
            if fleet_id <= 0:
                raise ValueError("Character is not in a fleet")
            raw_members = self.esi_client.fleet_members(character_record, DEFAULT_ESI_CLIENT_ID, fleet_id)
            ids = [int(item.get("character_id", 0) or 0) for item in raw_members if int(item.get("character_id", 0) or 0) > 0]
            names = self.esi_client.resolve_names(ids)
            return [(character_id, names.get(character_id, str(character_id))) for character_id in ids]

        self.background_tasks.start(
            "teamwork_fleet",
            task,
            on_success=self._on_fleet_imported,
            on_error=self._on_fleet_failed,
            on_done=self._finish_fleet_thread,
        )

    def _on_fleet_imported(self, result: object) -> None:
        rows = result if isinstance(result, list) else []
        members = self._members()
        imported_ids = {int(row[0]) for row in rows if isinstance(row, (list, tuple)) and len(row) >= 2}
        # ESI-backed members reflect current fleet presence. Manual-only members
        # keep their explicit Active checkbox unchanged.
        for member in members:
            ids = member.get("character_ids", [])
            if isinstance(ids, list) and ids:
                member["active"] = any(int(value) in imported_ids for value in ids)
        added = 0
        matched = 0
        for row in rows:
            if not isinstance(row, (list, tuple)) or len(row) < 2:
                continue
            character_id = int(row[0])
            name = str(row[1] or character_id)
            member_id = member_for_character(members, name, character_id)
            if member_id is None:
                members.append({
                    "id": uuid.uuid4().hex,
                    "name": name,
                    "aliases": [name],
                    "character_ids": [character_id],
                    "active": True,
                })
                added += 1
                continue
            matched += 1
            for member in members:
                if str(member.get("id", "")) != member_id:
                    continue
                aliases = [str(value) for value in member.get("aliases", [])]
                if name.casefold() not in {value.casefold() for value in aliases} and name.casefold() != str(member.get("name", "")).casefold():
                    aliases.append(name)
                ids = [int(value) for value in member.get("character_ids", [])]
                if character_id not in ids:
                    ids.append(character_id)
                member["aliases"] = aliases
                member["character_ids"] = ids
                member["active"] = True
                break
        self.config.set("teamwork_members", members)
        self.fleet_status_label.setText(
            self.tr("teamwork_fleet_loaded", count=len(rows), added=added, matched=matched)
        )
        self.refresh_all()

    def _on_fleet_failed(self, error: str) -> None:
        self.fleet_status_label.setText(self.tr("teamwork_fleet_failed", error=error))

    def _finish_fleet_thread(self) -> None:
        self.import_fleet_button.setEnabled(True)

    def refresh_members(self) -> None:
        members = self._members()
        self._loading = True
        self._member_row_ids = [str(member.get("id", "") or "") for member in members]
        self.members_table.setRowCount(0)
        for row, member in enumerate(members):
            member_id = str(member.get("id", ""))
            self.members_table.insertRow(row)
            active = QCheckBox()
            active.setChecked(bool(member.get("active", True)))
            active.toggled.connect(
                lambda checked, item_id=member_id: self._update_member(item_id, "active", bool(checked))
            )
            self.members_table.setCellWidget(row, 0, active)
            name = QLineEdit(str(member.get("name", "")))
            name.editingFinished.connect(
                lambda item_id=member_id, edit=name: self._update_member(item_id, "name", edit.text().strip())
            )
            self.members_table.setCellWidget(row, 1, name)
            aliases = QLineEdit(", ".join(str(value) for value in member.get("aliases", [])))
            aliases.editingFinished.connect(
                lambda item_id=member_id, edit=aliases: self._update_member(
                    item_id, "aliases", [value.strip() for value in edit.text().split(",") if value.strip()]
                )
            )
            self.members_table.setCellWidget(row, 2, aliases)
            remove = QPushButton(self.tr("remove"))
            remove.clicked.connect(lambda _checked=False, item_id=member_id: self.remove_member(item_id))
            self.members_table.setCellWidget(row, 3, remove)
        selected = str(self.config.get("teamwork_default_payer_member_id", "") or "")
        self.default_payer_combo.blockSignals(True)
        self.default_payer_combo.clear()
        self.default_payer_combo.addItem(self.tr("teamwork_no_default_payer"), "")
        for member in members:
            self.default_payer_combo.addItem(str(member.get("name", "")), str(member.get("id", "")))
        index = self.default_payer_combo.findData(selected)
        self.default_payer_combo.setCurrentIndex(max(0, index))
        self.default_payer_combo.blockSignals(False)
        self._loading = False

    def refresh_escalations(self) -> None:
        members = self._members()
        member_names = {str(member.get("id", "")): str(member.get("name", "")) for member in members}
        entries = self._escalations()
        self._loading = True
        self.escalations_table.setRowCount(0)
        for row, entry in enumerate(entries):
            entry_id = str(entry.get("id", ""))
            self.escalations_table.insertRow(row)
            status = ClickOnlyComboBox()
            status.addItem(self.tr("teamwork_status_active"), "active")
            status.addItem(self.tr("teamwork_status_completed"), "completed")
            status.addItem(self.tr("teamwork_status_failed"), "failed")
            status.setCurrentIndex(max(0, status.findData(str(entry.get("status", "active")))))
            status.currentIndexChanged.connect(
                lambda _index, combo=status, item_id=entry_id: self._update_escalation(item_id, "status", str(combo.currentData()))
            )
            self.escalations_table.setCellWidget(row, 0, status)
            system_item = QTableWidgetItem(str(entry.get("system", "")))
            system_item.setData(Qt.ItemDataRole.UserRole, entry_id)
            self.escalations_table.setItem(row, 1, system_item)
            payer = ClickOnlyComboBox()
            payer.addItem("—", "")
            for member in members:
                payer.addItem(str(member.get("name", "")), str(member.get("id", "")))
            payer.setCurrentIndex(max(0, payer.findData(str(entry.get("payer_member_id", "")))))
            payer.currentIndexChanged.connect(
                lambda _index, combo=payer, item_id=entry_id: self._update_escalation(item_id, "payer_member_id", str(combo.currentData() or ""))
            )
            self.escalations_table.setCellWidget(row, 2, payer)
            investment = float(entry.get("investment_millions", 0.0) or 0.0)
            loot = float(entry.get("loot_millions", 0.0) or 0.0)
            investment_edit = QLineEdit(f"{investment:.1f}")
            investment_edit.setAlignment(Qt.AlignmentFlag.AlignRight)
            investment_edit.editingFinished.connect(
                lambda item_id=entry_id, edit=investment_edit: self._commit_escalation_money(item_id, "investment_millions", edit)
            )
            self.escalations_table.setCellWidget(row, 3, investment_edit)
            loot_edit = QLineEdit(f"{loot:.1f}")
            loot_edit.setAlignment(Qt.AlignmentFlag.AlignRight)
            loot_edit.editingFinished.connect(
                lambda item_id=entry_id, edit=loot_edit: self._commit_escalation_money(item_id, "loot_millions", edit)
            )
            self.escalations_table.setCellWidget(row, 4, loot_edit)
            profit = loot - investment
            profit_item = QTableWidgetItem(self._format_money(profit))
            profit_item.setForeground(Qt.GlobalColor.green if profit >= 0 else Qt.GlobalColor.red)
            self.escalations_table.setItem(row, 5, profit_item)
            participants = [str(value) for value in entry.get("participants", []) if str(value) in member_names]
            participant_button = QPushButton(self.tr("teamwork_participant_count", count=len(participants)))
            participant_button.setToolTip(", ".join(member_names[value] for value in participants))
            participant_button.clicked.connect(
                lambda _checked=False, item_id=entry_id: self.edit_participants(item_id)
            )
            self.escalations_table.setCellWidget(row, 6, participant_button)
            remove = QPushButton(self.tr("remove"))
            remove.clicked.connect(lambda _checked=False, item_id=entry_id: self.remove_escalation(item_id))
            self.escalations_table.setCellWidget(row, 7, remove)
        self._loading = False

    def _unsynced_open_investments(self) -> list[float]:
        synced = {str(entry.get("source_escalation_id", "")) for entry in self._escalations()}
        values: list[float] = []
        for entry in self.get_my_escalations():
            if str(entry.get("status", "purchased")) != "purchased":
                continue
            if str(entry.get("id", "")) in synced:
                continue
            paid = float(entry.get("price_paid_millions", 0.0) or 0.0)
            fuel = float(entry.get("fuel_spent_cost_isk", 0.0) or 0.0) / 1_000_000.0
            values.append(max(0.0, paid + fuel))
        return values

    def refresh_summary(self) -> None:
        minimum_loot = float(self.config.get("teamwork_minimum_loot_millions", 220.0) or 220.0)
        self.minimum_loot_edit.blockSignals(True)
        self.minimum_loot_edit.setText(f"{minimum_loot:.1f}")
        self.minimum_loot_edit.blockSignals(False)
        result = calculate_teamwork(
            self._members(),
            self._escalations(),
            remaining_investments_millions=self._unsynced_open_investments(),
            minimum_loot_millions=minimum_loot,
        )
        self._last_teamwork_result = result
        total_investment = float(result["total_investment"])
        total_loot = float(result["total_loot"])
        total_profit = float(result["total_profit"])
        minimum_total = float(result["projected_minimum_total_loot"])
        self.teamwork_investment_card.setText(
            f"{self.tr('investment_label')}: {self._format_money(total_investment)}"
        )
        self.teamwork_loot_card.setText(
            f"{self.tr('loot_label')}: {self._format_money(total_loot)}"
        )
        self.teamwork_profit_card.setText(
            f"{self.tr('profit_label')}: {self._format_money(total_profit)}"
        )
        self.teamwork_minimum_card.setText(
            f"{self.tr('teamwork_minimum_projection_short')}: {self._format_money(minimum_total)}"
        )

        participating_ids = {
            str(member_id)
            for entry in self._escalations()
            for member_id in entry.get("participants", [])
            if str(member_id)
        }
        visible_members = [
            member for member in result["members"]
            if str(member.get("member_id", "") or "") in participating_ids
        ]
        self.summary_table.setRowCount(0)
        for row, member in enumerate(visible_members):
            self.summary_table.insertRow(row)
            values = (
                str(member["name"]),
                self._format_money(float(member["pay_now"])),
                self._format_money(float(member["receive_reimbursement"])),
                self._format_money(float(member["loot_share"])),
                self._format_money(float(member["final_participation_cost"])),
                self._format_money(float(member["minimum_run_result"])),
            )
            for column, value in enumerate(values):
                item = QTableWidgetItem(value)
                if column == 5:
                    item.setForeground(
                        Qt.GlobalColor.green if float(member["minimum_run_result"]) >= 0 else Qt.GlobalColor.red
                    )
                self.summary_table.setItem(row, column, item)

        visible_transfers = [
            transfer for transfer in result["transfers"]
            if str(transfer.get("from_member_id", "") or "") in participating_ids
            or str(transfer.get("to_member_id", "") or "") in participating_ids
        ]
        self.payments_table.setRowCount(0)
        for row, transfer in enumerate(visible_transfers):
            self.payments_table.insertRow(row)
            self.payments_table.setItem(row, 0, QTableWidgetItem(str(transfer["from_name"])))
            self.payments_table.setItem(row, 1, QTableWidgetItem(str(transfer["to_name"])))
            self.payments_table.setItem(row, 2, QTableWidgetItem(self._format_money(float(transfer["amount_millions"]))))

    def refresh_all(self) -> None:
        self.refresh_esi_characters()
        self.refresh_members()
        self.refresh_escalations()
        self.refresh_summary()

    def retranslate_ui(self) -> None:
        self.configuration_dialog.setWindowTitle(self.tr("teamwork_configure_members_title"))
        self.history_dialog.setWindowTitle(self.tr("teamwork_history_title"))
        self.configure_members_button.setText(self.tr("teamwork_configure_members"))
        self.add_escalation_button.setText(self.tr("teamwork_add_escalation"))
        self.add_active_escalation_button.setText(self.tr("teamwork_add_active_escalations"))
<<<<<<< HEAD
        self.bulk_participants_button.setText(self.tr("teamwork_bulk_participants"))
=======
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
        self.finish_run_button.setText(self.tr("teamwork_finish_run"))
        self.history_button.setText(self.tr("teamwork_history"))
        self.history_refresh_button.setText(self.tr("teamwork_history_refresh"))
        self.history_export_button.setText(self.tr("teamwork_export_history"))
        self.history_import_button.setText(self.tr("teamwork_import_history"))
        self.history_copy_receipt_button.setText(self.tr("teamwork_copy_receipt"))
        self.history_clear_button.setText(self.tr("teamwork_clear_history"))
        self.history_delete_selected_button.setText(self.tr("teamwork_delete_selected_runs"))
        self.sale_group.setTitle(self.tr("teamwork_sale_group"))
        self.net_sale_label.setText(self.tr("teamwork_net_sale"))
        self.calculate_sale_button.setText(self.tr("teamwork_calculate_sale"))
        self.copy_sale_button.setText(self.tr("teamwork_copy_sale"))
        self.settle_sale_button.setText(self.tr("teamwork_settle_all_runs"))
        self.settle_selected_button.setText(self.tr("teamwork_settle_selected_runs"))
        self.history_runs_table.setHeaderLabels([
            self.tr("teamwork_history_date"),
            self.tr("teamwork_history_run"),
            self.tr("teamwork_person"),
            self.tr("teamwork_history_escalations"),
            self.tr("teamwork_history_member_investment"),
            self.tr("teamwork_history_member_credit"),
            self.tr("teamwork_history_member_profit"),
            self.tr("teamwork_history_status"),
            self.tr("teamwork_history_sale"),
            self.tr("teamwork_history_settlement_payment"),
        ])
        self.sale_payouts_table.setHorizontalHeaderLabels([
            self.tr("teamwork_person"),
            self.tr("teamwork_sale_estimated_loot"),
            self.tr("teamwork_sale_percent"),
            self.tr("teamwork_sale_gross_credit"),
            self.tr("teamwork_sale_tax_deduction"),
            self.tr("teamwork_sale_reimbursement"),
            self.tr("teamwork_sale_payout"),
            self.tr("teamwork_sale_actual_profit"),
        ])
        self.close_configuration_button.setText(self.tr("close"))
        self.copy_payments_button.setText(self.tr("teamwork_copy_payments"))
        self.members_group.setTitle(self.tr("teamwork_members_group"))
        self.member_name_edit.setPlaceholderText(self.tr("teamwork_member_name_placeholder"))
        self.member_aliases_edit.setPlaceholderText(self.tr("teamwork_aliases_placeholder"))
        self.add_member_button.setText(self.tr("teamwork_add_member"))
        self.import_fleet_button.setText(self.tr("teamwork_import_fleet"))
        self.remove_selected_members_button.setText(self.tr("teamwork_remove_selected_members"))
        self.remove_all_members_button.setText(self.tr("teamwork_remove_all_members"))
        self.members_table.setHorizontalHeaderLabels([
            self.tr("teamwork_active"),
            self.tr("teamwork_person"),
            self.tr("teamwork_characters_aliases"),
            self.tr("history_actions"),
        ])
        self.settings_group.setTitle(self.tr("teamwork_settings"))
        self.minimum_loot_label.setText(self.tr("teamwork_minimum_loot"))
        self.default_payer_label.setText(self.tr("teamwork_default_payer"))
        self.sync_escalations_button.setText(self.tr("teamwork_sync_escalations"))
        self.teamwork_hint_label.setText(self.tr("teamwork_hint"))
        self.receipt_auto_send.setText(self.tr("teamwork_receipt_auto_send"))
        self.receipt_sender_label.setText(self.tr("teamwork_receipt_sender"))
        self.receipt_include_members.setText(self.tr("teamwork_receipt_include_members"))
        self.receipt_extra_label.setText(self.tr("teamwork_receipt_extra_recipients"))
        self.receipt_extra_edit.setPlaceholderText(self.tr("teamwork_receipt_extra_placeholder"))
        self.receipt_subject_label.setText(self.tr("teamwork_receipt_subject"))
        self.receipt_subject_edit.setPlaceholderText(self.tr("teamwork_receipt_default_subject"))
        self.receipt_intro_label.setText(self.tr("teamwork_receipt_intro"))
        self.receipt_footer_label.setText(self.tr("teamwork_receipt_footer"))
        self.receipt_footer_edit.setPlaceholderText(self.tr("teamwork_receipt_default_footer"))
        self.receipt_colors_label.setText(self.tr("teamwork_receipt_colors"))
        self.escalations_group.setTitle(self.tr("teamwork_escalations_group"))
        self.remove_selected_escalations_button.setText(self.tr("teamwork_remove_selected_escalations"))
        self.remove_all_escalations_button.setText(self.tr("teamwork_remove_all_escalations"))
        self.escalations_table.setHorizontalHeaderLabels([
            self.tr("my_status"),
            self.tr("history_system"),
            self.tr("teamwork_payer"),
            self.tr("investment_label"),
            self.tr("loot_label"),
            self.tr("profit_label"),
            self.tr("teamwork_participants"),
            self.tr("history_actions"),
        ])
        self.member_summary_group.setTitle(self.tr("teamwork_member_summary"))
        self.summary_table.setHorizontalHeaderLabels([
            self.tr("teamwork_person"),
            self.tr("teamwork_pay_now"),
            self.tr("teamwork_receive_reimbursement"),
            self.tr("teamwork_loot_share"),
            self.tr("teamwork_final_participation"),
            self.tr("teamwork_minimum_result"),
        ])
        self.payments_group.setTitle(self.tr("teamwork_payments"))
        self.payments_table.setHorizontalHeaderLabels([
            self.tr("teamwork_from"),
            self.tr("teamwork_to"),
            self.tr("teamwork_value"),
        ])
