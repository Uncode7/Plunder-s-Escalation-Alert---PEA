from __future__ import annotations

from datetime import datetime
import copy
import time
from typing import Callable, Iterable

from PySide6.QtCore import QTimer, Qt, Signal
from PySide6.QtGui import QBrush, QColor
from PySide6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QDoubleSpinBox,
    QGridLayout,
    QGroupBox,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QPushButton,
    QProgressBar,
    QScrollArea,
    QSizePolicy,
    QSpinBox,
    QTabWidget,
    QTableWidget,
    QTableWidgetItem,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from .ui_widgets import NoWheelComboBox
from .background_tasks import BackgroundTaskHub
from .config import ConfigStore
from .esi import EsiClient
from .esi_settings import (
    ASSET_ESI_SCOPE,
    BLUEPRINT_ESI_SCOPE,
    DEFAULT_ESI_CLIENT_ID,
    INDUSTRY_JOBS_ESI_SCOPE,
    SKILL_ESI_SCOPE,
)
from .industry_inventory import aggregate_all_locations, build_location_quantities
from .industry_market import JitaMarketQuote, fetch_jita_quotes
from .industry_cost import NPC_FACILITY_TAX_PCT, industry_job_installation_fee
from .industry_data import (
    MANUFACTURING_ACTIVITY_ID,
    REACTION_ACTIVITY_ID,
    IndustryDatabase,
    ProductionPlan,
    ProductionPlanRow,
    refresh_industry_database,
)




from .industry_profiles import (
    RIG_PRESETS,
    STRUCTURE_PRESETS,
    activity_reductions,
    compatible_rig_presets,
    default_station_profile,
    default_station_profiles,
    normalize_station_profiles,
    official_structure_bonus,
    structure_bonus,
)


class IndustryProductionWidget(QWidget):
    """Recursive production planner split into base-resource and construction views."""

    planChanged = Signal(object)
    inventoryChanged = Signal()
    stationProfilesChanged = Signal()

    TYPE_ROLE = int(Qt.ItemDataRole.UserRole)
    ACTIVITY_ROLE = TYPE_ROLE + 1
    RESOURCE_ORDER = ("mineral", "moon", "ice", "gas", "pi", "exploration", "base")
    CONSTRUCTION_ORDER = ("manufacturing", "reaction")
    RESOURCE_COLUMNS = (
        "industrial_col_acquired",
        "industrial_col_item",
        "industrial_col_required",
        "industrial_col_owned",
        "industrial_col_missing",
    )
    CONSTRUCTION_COLUMNS = (
        "industrial_col_acquired",
        "industrial_col_level",
        "industrial_col_item",
        "industrial_col_used_by",
        "industrial_col_required",
        "industrial_col_runs",
        "industrial_col_output_run",
        "industrial_col_produced",
        "industrial_col_surplus",
        "industrial_col_me_te",
        "industrial_col_time",
        "industrial_col_owned",
        "industrial_col_missing",
    )
    RESOURCE_ACQUIRED_COLUMN = 0
    CONSTRUCTION_ACQUIRED_COLUMN = 0
    CONSTRUCTION_USED_BY_COLUMN = 3
    CONSTRUCTION_ME_TE_COLUMN = 9
    INDUSTRY_SKILL_ID = 3380
    ADVANCED_INDUSTRY_SKILL_ID = 3388
    REACTIONS_SKILL_ID = 45746

    def __init__(
        self,
        config: ConfigStore,
        tr: Callable[..., str],
        background_tasks: BackgroundTaskHub,
        esi_client: EsiClient | None = None,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.config = config
        self.tr = tr
        self.background_tasks = background_tasks
        self.esi_client = esi_client
        self._inventory_by_location: dict[int, dict[int, int]] = {}
        self._inventory_location_names: dict[int, str] = {}
        self._inventory_location_types: dict[int, str] = {}
        self._inventory_structure_info: dict[int, dict[str, object]] = {}
        self._inventory_loaded_character_id = 0
        self._calculation_generation = 0
        self._calculation_pending = False
        self._pending_sde_calculation: dict[str, object] | None = None
        self._sde_selection_snapshot: dict[str, object] | None = None
        self._skill_levels: dict[int, int] = {}
        self._character_blueprints: list[dict[str, object]] = []
        self._industry_jobs: list[dict[str, object]] = []
        self._incoming_by_location: dict[int, dict[int, int]] = {}
        self._jita_quotes: dict[int, JitaMarketQuote] = {}
        self._jita_quotes_updated_at = 0.0
        self._jita_quote_signature: tuple[int, ...] = ()
        self._industry_job_fee_signature: tuple[object, ...] = ()
        self._industry_job_fee_total = 0.0
        self._industry_job_fee_complete = False
        self._station_profiles_dialog: QDialog | None = None
        self.database = IndustryDatabase()
        self._refreshing_table = False
        self._current_plan: ProductionPlan | None = None
        self._current_products: dict[int, str] = {}
        self._last_logistics_rows: list[tuple[str, int, str, str, str, float]] = []
        self._last_plan_inventory_snapshot: dict[int, dict[int, int]] = {}
        self._last_plan_incoming_snapshot: dict[int, dict[int, int]] = {}
        self._last_plan_scope_locations: set[int] = set()
        self._last_plan_station_locations: dict[str, int] = {}
        self._search_timer = QTimer(self)
        self._search_timer.setSingleShot(True)
        self._search_timer.setInterval(220)
        self._search_timer.timeout.connect(self._apply_search)
        self._calculate_timer = QTimer(self)
        self._calculate_timer.setSingleShot(True)
        self._calculate_timer.setInterval(100)
        self._calculate_timer.timeout.connect(lambda: self.calculate_plan(show_progress=False))

        root = QVBoxLayout(self)
        root.setContentsMargins(8, 8, 8, 8)
        root.setSpacing(5)

        # Item, ESI inventory and station configuration live in one detached
        # dialog. The production workspace itself keeps only the selected item
        # and the production tables.
        self.selection_dialog = QDialog(self)
        self.selection_dialog.setModal(False)
        self.selection_dialog.resize(920, 600)
        selection_dialog_root = QVBoxLayout(self.selection_dialog)
        selection_dialog_root.setContentsMargins(8, 8, 8, 8)
        selection_dialog_root.setSpacing(6)

        self.selection_group = QGroupBox(self.selection_dialog)
        selection = QGridLayout(self.selection_group)
        selection.setContentsMargins(8, 8, 8, 8)
        selection.setHorizontalSpacing(6)
        selection.setVerticalSpacing(5)

        self.data_status_label = QLabel()
        self.data_status_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self.refresh_data_button = QPushButton()
        self.refresh_data_button.clicked.connect(self.refresh_sde)
        selection.addWidget(self.data_status_label, 0, 0, 1, 5)
        selection.addWidget(self.refresh_data_button, 0, 5)

        self.search_label = QLabel()
        self.search_edit = QLineEdit()
        self.search_edit.setClearButtonEnabled(True)
        self.search_edit.textChanged.connect(lambda _text: self._search_timer.start())
        selection.addWidget(self.search_label, 1, 0)
        selection.addWidget(self.search_edit, 1, 1, 1, 5)

        self.category_label = QLabel()
        self.category_combo = NoWheelComboBox()
        self.category_combo.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.category_combo.setMinimumContentsLength(28)
        self.category_combo.currentIndexChanged.connect(self._category_changed)
        selection.addWidget(self.category_label, 2, 0)
        selection.addWidget(self.category_combo, 2, 1, 1, 2)

        self.item_label = QLabel()
        self.item_combo = NoWheelComboBox()
        self.item_combo.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.item_combo.setMinimumContentsLength(24)
        self.item_combo.currentIndexChanged.connect(self._item_changed)
        selection.addWidget(self.item_label, 2, 3)
        selection.addWidget(self.item_combo, 2, 4, 1, 2)

        self.quantity_label = QLabel()
        self.quantity_spin = QSpinBox()
        self.quantity_spin.setRange(1, 10_000_000)
        self.quantity_spin.setValue(max(1, int(self.config.get("industry_target_quantity", 1) or 1)))
        self.quantity_spin.valueChanged.connect(self._target_quantity_changed)
        selection.addWidget(self.quantity_label, 3, 0)
        selection.addWidget(self.quantity_spin, 3, 1)

        self.default_me_label = QLabel()
        self.default_me_spin = QSpinBox()
        self.default_me_spin.setRange(0, 10)
        self.default_me_spin.setValue(min(10, max(0, int(self.config.get("industry_default_me", 10) or 10))))
        self.default_me_spin.valueChanged.connect(self._default_me_changed)
        selection.addWidget(self.default_me_label, 3, 2)
        selection.addWidget(self.default_me_spin, 3, 3)

        self.default_te_label = QLabel()
        self.default_te_spin = QSpinBox()
        self.default_te_spin.setRange(0, 20)
        self.default_te_spin.setValue(min(20, max(0, int(self.config.get("industry_default_te", 20) or 20))))
        self.default_te_spin.valueChanged.connect(self._default_te_changed)
        selection.addWidget(self.default_te_label, 3, 4)
        selection.addWidget(self.default_te_spin, 3, 5)

        self.selection_calculation_progress = QProgressBar()
        self.selection_calculation_progress.setRange(0, 100)
        self.selection_calculation_progress.setTextVisible(True)
        self.selection_calculation_progress.hide()
        selection.addWidget(self.selection_calculation_progress, 4, 0, 1, 4)
        self.calculate_button = QPushButton()
        self.calculate_button.clicked.connect(self._calculate_requested)
        selection.addWidget(self.calculate_button, 4, 4, 1, 2)
        selection.setColumnStretch(1, 1)
        selection.setColumnStretch(4, 1)
        selection_dialog_root.addWidget(self.selection_group)

        self.esi_industry_group = QGroupBox(self.selection_dialog)
        esi_grid = QGridLayout(self.esi_industry_group)
        esi_grid.setContentsMargins(8, 8, 8, 8)
        esi_grid.setHorizontalSpacing(7)
        esi_grid.setVerticalSpacing(5)

        self.manufacturing_character_label = QLabel()
        esi_grid.addWidget(self.manufacturing_character_label, 0, 0)
        self.manufacturing_character_combo = NoWheelComboBox()
        self.manufacturing_character_combo.setMinimumWidth(520)
        self.manufacturing_character_combo.setMinimumContentsLength(36)
        self.manufacturing_character_combo.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.manufacturing_character_combo.currentIndexChanged.connect(self._manufacturing_character_changed)
        esi_grid.addWidget(self.manufacturing_character_combo, 0, 1, 1, 3)

        self.inventory_location_label = QLabel()
        esi_grid.addWidget(self.inventory_location_label, 1, 0)
        self.inventory_location_combo = NoWheelComboBox()
        self.inventory_location_combo.setMinimumWidth(360)
        self.inventory_location_combo.setMinimumContentsLength(30)
        self.inventory_location_combo.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.inventory_location_combo.currentIndexChanged.connect(self._inventory_location_changed)
        esi_grid.addWidget(self.inventory_location_combo, 1, 1, 1, 2)
        self.favorite_location_button = QToolButton()
        self.favorite_location_button.clicked.connect(self._toggle_favorite_location)
        esi_grid.addWidget(self.favorite_location_button, 1, 3)
        self.refresh_inventory_button = QPushButton()
        self.refresh_inventory_button.clicked.connect(lambda: self.refresh_inventory(user_visible=True))
        esi_grid.addWidget(self.refresh_inventory_button, 1, 4)

        self.favorite_location_label = QLabel()
        esi_grid.addWidget(self.favorite_location_label, 2, 0)
        self.favorite_location_combo = NoWheelComboBox()
        self.favorite_location_combo.setMinimumWidth(420)
        self.favorite_location_combo.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.favorite_location_combo.currentIndexChanged.connect(self._favorite_location_selected)
        esi_grid.addWidget(self.favorite_location_combo, 2, 1, 1, 4)

        self.default_station_label = QLabel()
        esi_grid.addWidget(self.default_station_label, 3, 0)
        self.default_station_combo = NoWheelComboBox()
        self.default_station_combo.setMinimumWidth(360)
        self.default_station_combo.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.default_station_combo.currentIndexChanged.connect(self._default_station_changed)
        esi_grid.addWidget(self.default_station_combo, 3, 1, 1, 2)
        self.station_profiles_button = QPushButton()
        self.station_profiles_button.clicked.connect(self._open_station_profiles_dialog)
        esi_grid.addWidget(self.station_profiles_button, 3, 3, 1, 2)

        self.skill_status_label = QLabel()
        self.skill_status_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        esi_grid.addWidget(self.skill_status_label, 4, 1, 1, 4)
        self.inventory_status_label = QLabel()
        self.inventory_status_label.setWordWrap(False)
        esi_grid.addWidget(self.inventory_status_label, 5, 1, 1, 4)
        esi_grid.setColumnStretch(1, 3)
        esi_grid.setColumnStretch(2, 2)
        selection_dialog_root.addWidget(self.esi_industry_group)

        self.summary_label = QLabel()
        self.summary_label.setWordWrap(True)
        selection_dialog_root.addWidget(self.summary_label)

        top_group = QGroupBox(self)
        top_grid = QGridLayout(top_group)
        top_grid.setContentsMargins(7, 6, 7, 6)
        top_grid.setHorizontalSpacing(6)
        top_grid.setVerticalSpacing(4)

        self.select_item_button = QPushButton()
        self.select_item_button.clicked.connect(self._show_selection_dialog)
        top_grid.addWidget(self.select_item_button, 0, 0)
        self.selected_item_label = QLabel()
        self.selected_item_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        top_grid.addWidget(self.selected_item_label, 0, 1)
        self.copy_base_button = QPushButton()
        self.copy_base_button.clicked.connect(self._copy_all_base_resources)
        top_grid.addWidget(self.copy_base_button, 0, 2)
        self.copy_resource_window_button = QPushButton()
        self.copy_resource_window_button.clicked.connect(self._copy_full_production_chain)
        top_grid.addWidget(self.copy_resource_window_button, 0, 3)
        self.market_estimate_label = QLabel()
        self.market_estimate_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self.market_estimate_label.setToolTip("")
        top_grid.addWidget(self.market_estimate_label, 1, 0, 1, 3)
        self.calculation_progress = QProgressBar()
        self.calculation_progress.setRange(0, 100)
        self.calculation_progress.setValue(0)
        self.calculation_progress.setTextVisible(True)
        self.calculation_progress.setFixedWidth(180)
        self.calculation_progress.hide()
        top_grid.addWidget(self.calculation_progress, 1, 3, 1, 1)
        top_grid.setColumnStretch(1, 1)
        root.addWidget(top_group, 0)

        self.result_tabs = QTabWidget(self)
        root.addWidget(self.result_tabs, 1)

        self.resource_page = QWidget()
        resource_root = QVBoxLayout(self.resource_page)
        resource_root.setContentsMargins(6, 6, 6, 6)
        resource_root.setSpacing(6)

        self.resource_scroll = QScrollArea()
        self.resource_scroll.setWidgetResizable(True)
        self.resource_scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.resource_content = QWidget()
        self.resource_content_layout = QVBoxLayout(self.resource_content)
        self.resource_content_layout.setContentsMargins(0, 0, 0, 0)
        self.resource_content_layout.setSpacing(6)
        self.resource_groups: dict[str, tuple[QGroupBox, QTableWidget, QPushButton]] = {}
        self.resource_clear_buttons: dict[str, QPushButton] = {}
        for code in self.RESOURCE_ORDER:
            box = QGroupBox()
            box_layout = QVBoxLayout(box)
            box_layout.setContentsMargins(7, 7, 7, 7)
            box_layout.setSpacing(4)
            button_row = QHBoxLayout()
            button_row.addStretch(1)
            clear_button = QPushButton()
            clear_button.setEnabled(False)
            clear_button.clicked.connect(lambda _checked=False, value=code: self._clear_acquired_category(value, construction=False))
            button_row.addWidget(clear_button)
            copy_button = QPushButton()
            copy_button.clicked.connect(lambda _checked=False, value=code: self._copy_resource_category(value))
            button_row.addWidget(copy_button)
            box_layout.addLayout(button_row)
            table = self._make_table(len(self.RESOURCE_COLUMNS))
            table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
            box_layout.addWidget(table)
            self.resource_content_layout.addWidget(box)
            self.resource_groups[code] = (box, table, copy_button)
            self.resource_clear_buttons[code] = clear_button
        self.resource_content_layout.addStretch(1)
        self.resource_scroll.setWidget(self.resource_content)
        resource_root.addWidget(self.resource_scroll, 1)
        self.result_tabs.addTab(self.resource_page, "")

        self.construction_page = QWidget()
        construction_root = QVBoxLayout(self.construction_page)
        construction_root.setContentsMargins(6, 6, 6, 6)
        construction_root.setSpacing(6)

        self.construction_scroll = QScrollArea()
        self.construction_scroll.setWidgetResizable(True)
        self.construction_scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.construction_content = QWidget()
        self.construction_content_layout = QVBoxLayout(self.construction_content)
        self.construction_content_layout.setContentsMargins(0, 0, 0, 0)
        self.construction_content_layout.setSpacing(6)
        self.construction_groups: dict[str, tuple[QGroupBox, QTableWidget, QPushButton, QComboBox]] = {}
        self.construction_clear_buttons: dict[str, QPushButton] = {}
        for code in self.CONSTRUCTION_ORDER:
            box = QGroupBox()
            box_layout = QVBoxLayout(box)
            box_layout.setContentsMargins(7, 7, 7, 7)
            box_layout.setSpacing(4)
            button_row = QHBoxLayout()
            station_label = QLabel()
            station_label.setProperty("industrialStationLabel", True)
            button_row.addWidget(station_label)
            station_combo = NoWheelComboBox()
            station_combo.setMinimumWidth(520)
            station_combo.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            station_combo.currentIndexChanged.connect(lambda _index, value=code: self._category_station_changed(value))
            button_row.addWidget(station_combo, 1)
            clear_button = QPushButton()
            clear_button.setEnabled(False)
            clear_button.clicked.connect(lambda _checked=False, value=code: self._clear_acquired_category(value, construction=True))
            button_row.addWidget(clear_button)
            copy_button = QPushButton()
            copy_button.clicked.connect(lambda _checked=False, value=code: self._copy_construction_category(value))
            button_row.addWidget(copy_button)
            box_layout.addLayout(button_row)
            table = self._make_table(len(self.CONSTRUCTION_COLUMNS))
            table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
            table.cellDoubleClicked.connect(lambda row, column, value=code: self._construction_cell_double_clicked(value, row, column))
            box_layout.addWidget(table)
            self.construction_content_layout.addWidget(box)
            self.construction_groups[code] = (box, table, copy_button, station_combo)
            self.construction_clear_buttons[code] = clear_button
        self.construction_content_layout.addStretch(1)
        self.construction_scroll.setWidget(self.construction_content)
        construction_root.addWidget(self.construction_scroll, 1)
        self.result_tabs.addTab(self.construction_page, "")

        self.logistics_page = QWidget()
        logistics_root = QVBoxLayout(self.logistics_page)
        logistics_root.setContentsMargins(6, 6, 6, 6)
        logistics_root.setSpacing(6)
        logistics_actions = QHBoxLayout()
        self.logistics_summary_label = QLabel()
        self.logistics_summary_label.setWordWrap(True)
        logistics_actions.addWidget(self.logistics_summary_label, 1)
        self.copy_logistics_button = QPushButton()
        self.copy_logistics_button.clicked.connect(self._copy_logistics)
        logistics_actions.addWidget(self.copy_logistics_button)
        logistics_root.addLayout(logistics_actions)
        self.logistics_table = self._make_table(6)
        self.logistics_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        logistics_root.addWidget(self.logistics_table, 1)
        self.result_tabs.addTab(self.logistics_page, "")

        self._seed_default_station_profiles()
        self._refresh_station_profile_combos()
        self.retranslate_ui()
        self._set_controls_enabled(self.database.is_ready())
        self._set_copy_enabled(False)
        if self.database.is_ready():
            self._load_catalog()
        else:
            self._update_data_status()
            QTimer.singleShot(0, self.refresh_sde)

    def _make_table(self, columns: int, *, stretch_columns: Iterable[int] = ()) -> QTableWidget:
        table = QTableWidget(0, columns, self)
        table.setAlternatingRowColors(True)
        table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        table.verticalHeader().setVisible(False)
        table.verticalHeader().setDefaultSectionSize(24)
        header = table.horizontalHeader()
        header.setStretchLastSection(False)
        for column in range(columns):
            header.setSectionResizeMode(column, QHeaderView.ResizeMode.ResizeToContents)
        for column in stretch_columns:
            header.setSectionResizeMode(int(column), QHeaderView.ResizeMode.Stretch)
        # Header + at least eight rows. The previous 115 px minimum made each
        # group look like a two/three-row strip on normal Windows DPI.
        table.setMinimumHeight(460)
        return table

    def retranslate_ui(self) -> None:
        self.selection_dialog.setWindowTitle(self.tr("industrial_settings_title"))
        self.selection_group.setTitle(self.tr("industrial_production_selection_group"))
        self.select_item_button.setText("⚙ " + self.tr("industrial_settings_button"))
        self.search_label.setText(self.tr("industrial_search"))
        self.search_edit.setPlaceholderText(self.tr("industrial_search_placeholder"))
        self.category_label.setText(self.tr("industrial_category"))
        self.item_label.setText(self.tr("industrial_item"))
        self.quantity_label.setText(self.tr("industrial_quantity"))
        self.default_me_label.setText(self.tr("industrial_default_me"))
        self.default_me_spin.setToolTip(self.tr("industrial_default_me_tooltip"))
        self.default_te_label.setText(self.tr("industrial_default_te"))
        self.default_te_spin.setToolTip(self.tr("industrial_default_te_tooltip"))
        self.refresh_data_button.setText(self.tr("industrial_refresh_data"))
        self.refresh_data_button.setToolTip(self.tr("industrial_refresh_data_tooltip"))
        self.calculate_button.setText(self.tr("industrial_calculate"))
        self.copy_base_button.setText(self.tr("industrial_copy_base_line"))
        self.copy_resource_window_button.setText(self.tr("industrial_copy_window"))
        self.copy_logistics_button.setText(self.tr("industrial_copy_logistics"))
        self.result_tabs.setTabText(self.result_tabs.indexOf(self.logistics_page), self.tr("industrial_logistics"))
        self.logistics_table.setHorizontalHeaderLabels([
            self.tr("industrial_logistics_item"),
            self.tr("industrial_logistics_quantity"),
            self.tr("industrial_logistics_from"),
            self.tr("industrial_logistics_to"),
            self.tr("industrial_logistics_source"),
            self.tr("industrial_logistics_volume"),
        ])
        if self._current_plan is None:
            self.market_estimate_label.setText(self.tr("industrial_market_waiting"))
        self.manufacturing_character_label.setText(self.tr("industrial_manufacturing_character"))
        self.inventory_location_label.setText(self.tr("industrial_inventory_location"))
        self.favorite_location_label.setText(self.tr("industrial_favorite_locations_quick"))
        self.default_station_label.setText(self.tr("industrial_default_station"))
        self.esi_industry_group.setTitle(self.tr("industrial_character_station_settings"))
        self.station_profiles_button.setText("⚙ " + self.tr("industrial_station_profiles"))
        self.station_profiles_button.setToolTip(self.tr("industrial_station_profiles"))
        self.favorite_location_button.setToolTip(self.tr("industrial_favorite_location"))
        self.refresh_inventory_button.setText("↻ " + self.tr("industrial_refresh_assets_short"))
        self.refresh_inventory_button.setToolTip(self.tr("industrial_refresh_assets_cache_tooltip"))
        self.result_tabs.setTabText(self.result_tabs.indexOf(self.resource_page), self.tr("industrial_resources_tab"))
        self.result_tabs.setTabText(self.result_tabs.indexOf(self.construction_page), self.tr("industrial_construction_tab"))
        for code, (box, table, copy_button) in self.resource_groups.items():
            box.setTitle(self._resource_group_text(code))
            table.setHorizontalHeaderLabels([self.tr(key) for key in self.RESOURCE_COLUMNS])
            resource_header = table.horizontalHeader()
            resource_header.setSectionResizeMode(self.RESOURCE_ACQUIRED_COLUMN, QHeaderView.ResizeMode.Fixed)
            for column in range(1, len(self.RESOURCE_COLUMNS)):
                resource_header.setSectionResizeMode(column, QHeaderView.ResizeMode.Interactive)
            table.setColumnWidth(self.RESOURCE_ACQUIRED_COLUMN, 34)
            table.setColumnWidth(1, 190)
            table.setColumnWidth(2, 100)
            table.setColumnWidth(3, 100)
            table.setColumnWidth(4, 100)
            copy_button.setText(self.tr("industrial_copy_category"))
            self.resource_clear_buttons[code].setText(self.tr("industrial_clear_acquired_category"))
        for code, (box, table, copy_button, station_combo) in self.construction_groups.items():
            box.setTitle(self._construction_group_text(code))
            station_label = box.findChild(QLabel)
            if station_label is not None and station_label.property("industrialStationLabel"):
                station_label.setText(self.tr("industrial_category_station_warehouse"))
            table.setHorizontalHeaderLabels([self.tr(key) for key in self.CONSTRUCTION_COLUMNS])
            construction_header = table.horizontalHeader()
            construction_header.setSectionResizeMode(self.CONSTRUCTION_ACQUIRED_COLUMN, QHeaderView.ResizeMode.Fixed)
            for column in range(1, len(self.CONSTRUCTION_COLUMNS)):
                construction_header.setSectionResizeMode(column, QHeaderView.ResizeMode.Interactive)
            table.setColumnWidth(self.CONSTRUCTION_ACQUIRED_COLUMN, 34)
            table.setColumnWidth(1, 48)
            table.setColumnWidth(2, 135)
            table.setColumnWidth(3, 230)
            table.setColumnWidth(4, 92)
            table.setColumnWidth(5, 68)
            table.setColumnWidth(6, 78)
            table.setColumnWidth(7, 84)
            table.setColumnWidth(8, 78)
            table.setColumnWidth(9, 66)
            table.setColumnWidth(10, 96)
            table.setColumnWidth(11, 88)
            table.setColumnWidth(12, 88)
            header_item = table.horizontalHeaderItem(self.CONSTRUCTION_ME_TE_COLUMN)
            if header_item is not None:
                header_item.setToolTip(self.tr("industrial_me_te_column_tooltip"))
            copy_button.setText(self.tr("industrial_copy_category"))
            self.construction_clear_buttons[code].setText(self.tr("industrial_clear_acquired_category"))
        self._refresh_station_profile_combos()
        self._update_data_status()
        self.refresh_esi_characters()
        self._update_selected_item_label()
        if self._current_plan is not None:
            self._render_plan(self._current_plan)

    def _set_controls_enabled(self, ready: bool) -> None:
        for widget in (
            self.search_edit,
            self.category_combo,
            self.item_combo,
            self.quantity_spin,
            self.default_me_spin,
            self.default_te_spin,
        ):
            widget.setEnabled(bool(ready))
        try:
            remembered_type = int(self.config.get("industry_selected_product_type_id", 0) or 0)
        except (TypeError, ValueError):
            remembered_type = 0
        # If the SDE cache needs to be rebuilt, Calculate remains a valid user
        # action for a previously selected product: it queues the exact current
        # selection, downloads/rebuilds the SDE and resumes the calculation.
        self.calculate_button.setEnabled(bool(ready) or remembered_type > 0)

    def _set_copy_enabled(self, enabled: bool) -> None:
        self.copy_base_button.setEnabled(enabled)
        self.copy_resource_window_button.setEnabled(enabled)
        self.copy_logistics_button.setEnabled(bool(enabled and self._last_logistics_rows))
        for _box, _table, button in self.resource_groups.values():
            button.setEnabled(enabled)
        for _box, _table, button, _station in self.construction_groups.values():
            button.setEnabled(enabled)

    def _show_selection_dialog(self) -> None:
        self.selection_dialog.show()
        self.selection_dialog.raise_()
        self.selection_dialog.activateWindow()

    def _update_selected_item_label(self) -> None:
        type_id = self.item_combo.currentData()
        name = self.item_combo.currentText().strip() if type_id is not None else ""
        if not name:
            name = self.tr("industrial_no_item_selected")
        quantity = max(1, int(self.quantity_spin.value()))
        self.selected_item_label.setText(self.tr("industrial_selected_item_display", item=name, quantity=quantity))
        self.selected_item_label.setToolTip(name)

    def _esi_characters(self) -> list[dict[str, object]]:
        values = self.config.get("esi_characters", [])
        if not isinstance(values, list):
            return []
        return [dict(item) for item in values if isinstance(item, dict)]

    def _character_by_id(self, character_id: object) -> dict[str, object] | None:
        try:
            target = int(character_id or 0)
        except (TypeError, ValueError):
            return None
        for character in self._esi_characters():
            if int(character.get("character_id", 0) or 0) == target:
                return character
        return None

    def _persist_character_record(self, updated: dict[str, object]) -> None:
        target = int(updated.get("character_id", 0) or 0)
        if target <= 0:
            return
        values = self._esi_characters()
        changed = False
        for index, character in enumerate(values):
            if int(character.get("character_id", 0) or 0) == target:
                values[index] = dict(updated)
                changed = True
                break
        if changed:
            self.config.set("esi_characters", values)

    def refresh_esi_characters(self) -> None:
        remembered = int(self.config.get("industry_manufacturing_character_id", 0) or 0)
        current = self.manufacturing_character_combo.currentData()
        if current is not None:
            try:
                remembered = int(current or remembered)
            except (TypeError, ValueError):
                pass
        self.manufacturing_character_combo.blockSignals(True)
        self.manufacturing_character_combo.clear()
        self.manufacturing_character_combo.addItem(self.tr("industrial_select_character"), 0)
        selected_index = 0
        for character in self._esi_characters():
            character_id = int(character.get("character_id", 0) or 0)
            if character_id <= 0:
                continue
            name = str(character.get("name", character_id) or character_id)
            self.manufacturing_character_combo.addItem(name, character_id)
            if character_id == remembered:
                selected_index = self.manufacturing_character_combo.count() - 1
        self.manufacturing_character_combo.setCurrentIndex(selected_index)
        self.manufacturing_character_combo.blockSignals(False)
        self.refresh_inventory_button.setEnabled(self.esi_client is not None and selected_index > 0)
        if self.inventory_location_combo.count() == 0:
            self.inventory_location_combo.addItem(self.tr("industrial_inventory_all_locations"), 0)
        if selected_index <= 0:
            self._clear_inventory_snapshot(self.tr("industrial_inventory_choose_character"))
        elif self._inventory_loaded_character_id != int(self.manufacturing_character_combo.currentData() or 0):
            self.inventory_status_label.setText(self.tr("industrial_inventory_ready_to_refresh"))
        self._update_skill_status()
        self._update_favorite_location_button()

    def _manufacturing_character_changed(self, _index: int) -> None:
        character_id = int(self.manufacturing_character_combo.currentData() or 0)
        self.config.set("industry_manufacturing_character_id", character_id)
        self.refresh_inventory_button.setEnabled(self.esi_client is not None and character_id > 0)
        self._skill_levels = {}
        self._update_skill_status()
        self._clear_inventory_snapshot(
            self.tr("industrial_inventory_ready_to_refresh") if character_id > 0 else self.tr("industrial_inventory_choose_character")
        )

    def _inventory_location_changed(self, _index: int) -> None:
        location_id = int(self.inventory_location_combo.currentData() or 0)
        self.config.set("industry_inventory_location_id", location_id)
        self._update_favorite_location_button()
        self._select_location_station_profile(location_id)
        if self._current_plan is not None:
            self._queue_calculation()

    def _clear_inventory_snapshot(self, status: str = "") -> None:
        self._inventory_by_location = {}
        self._inventory_location_names = {}
        self._inventory_location_types = {}
        self._inventory_structure_info = {}
        self._inventory_loaded_character_id = 0
        self._skill_levels: dict[int, int] = {}
        self._character_blueprints = []
        self._industry_jobs = []
        self._incoming_by_location = {}
        self.inventory_location_combo.blockSignals(True)
        self.inventory_location_combo.clear()
        self.inventory_location_combo.addItem(self.tr("industrial_inventory_all_locations"), 0)
        self.inventory_location_combo.blockSignals(False)
        self._refresh_favorite_location_combo()
        self.inventory_status_label.setText(status)
        if self._current_plan is not None:
            self._queue_calculation()

    def on_industrial_works_activated(self) -> None:
        """Refresh the Industrial Works ESI snapshot once when the workspace is entered."""
        self.refresh_esi_characters()
        QTimer.singleShot(80, lambda: self.refresh_inventory(user_visible=False))

    def open_settings(self) -> None:
        self._show_selection_dialog()

    def current_plan(self) -> ProductionPlan | None:
        return self._current_plan

    def current_inventory_quantities(self) -> dict[int, int]:
        return dict(self._owned_quantities() or {})

    def inventory_by_location(self) -> dict[int, dict[int, int]]:
        """Return a detached ESI asset snapshot keyed by physical location."""
        return {
            int(location_id): {int(type_id): int(quantity) for type_id, quantity in values.items()}
            for location_id, values in self._inventory_by_location.items()
        }

    def inventory_location_names(self) -> dict[int, str]:
        return {int(location_id): str(name) for location_id, name in self._inventory_location_names.items()}

    def current_skill_levels(self) -> dict[int, int]:
        return dict(self._skill_levels)

    def last_plan_update_user_visible(self) -> bool:
        return bool(getattr(self, "_last_plan_update_user_visible", True))

    def station_profiles(self) -> list[dict[str, object]]:
        return self._station_profiles()

    def selected_item_text(self) -> str:
        return self.selected_item_label.text()

    def refresh_inventory(self, *, user_visible: bool = True) -> None:
        if self.esi_client is None or self.background_tasks.is_active("industry_assets"):
            return
        character_id = int(self.manufacturing_character_combo.currentData() or 0)
        character = self._character_by_id(character_id)
        if character is None:
            self._clear_inventory_snapshot(self.tr("industrial_inventory_choose_character"))
            return
        if not EsiClient.record_has_scopes(character, (ASSET_ESI_SCOPE,)):
            self._clear_inventory_snapshot(self.tr("industrial_inventory_relogin_required"))
            return

        self.refresh_inventory_button.setEnabled(False)
        self.inventory_status_label.setText(self.tr("industrial_inventory_refreshing"))
        fallback_location_label = self.tr("industrial_inventory_location_fallback")

        def work() -> dict[str, object]:
            assert self.esi_client is not None
            record = dict(character)
            assets = self.esi_client.character_assets(record, DEFAULT_ESI_CLIENT_ID)
            skills = self.esi_client.character_skills(record, DEFAULT_ESI_CLIENT_ID) if EsiClient.record_has_scopes(record, (SKILL_ESI_SCOPE,)) else {}
            blueprints = self.esi_client.character_blueprints(record, DEFAULT_ESI_CLIENT_ID) if EsiClient.record_has_scopes(record, (BLUEPRINT_ESI_SCOPE,)) else []
            jobs = self.esi_client.character_industry_jobs(record, DEFAULT_ESI_CLIENT_ID) if EsiClient.record_has_scopes(record, (INDUSTRY_JOBS_ESI_SCOPE,)) else []
            quantities, location_types = build_location_quantities(assets)
            extra_location_ids: set[int] = set()
            for blueprint in blueprints:
                try:
                    extra_location_ids.add(int(blueprint.get("location_id", 0) or 0))
                except (TypeError, ValueError):
                    pass
            for job in jobs:
                for key in ("output_location_id", "facility_id", "station_id"):
                    try:
                        value = int(job.get(key, 0) or 0)
                    except (TypeError, ValueError):
                        value = 0
                    if value > 0:
                        extra_location_ids.add(value)
            all_location_ids = set(quantities) | {value for value in extra_location_ids if value > 0}
            low_ids = [location_id for location_id in all_location_ids if location_id < 1_000_000_000_000]
            names = self.esi_client.resolve_names(low_ids)
            resolved: dict[int, str] = {int(key): str(value) for key, value in names.items()}
            structures: dict[int, dict[str, object]] = {}
            # NPC stations have a public station endpoint; keep their system id
            # too so 1.0 can calculate system cost indices for physical sites.
            for location_id in all_location_ids:
                location_type = str(location_types.get(location_id, "other"))
                if location_id < 1_000_000_000_000 and location_type.casefold() == "station":
                    try:
                        station_info = self.esi_client.universe_station_info(location_id)
                        if isinstance(station_info, dict):
                            station_info = dict(station_info)
                            if station_info.get("system_id") and not station_info.get("solar_system_id"):
                                station_info["solar_system_id"] = station_info.get("system_id")
                            structures[int(location_id)] = station_info
                    except Exception:
                        pass
                if location_id in resolved:
                    continue
                if location_id >= 1_000_000_000_000:
                    try:
                        info = self.esi_client.accessible_structure_info(record, DEFAULT_ESI_CLIENT_ID, location_id)
                        if isinstance(info, dict):
                            structures[int(location_id)] = dict(info)
                        name = str(info.get("name", "") or "").strip() if isinstance(info, dict) else ""
                        if name:
                            resolved[location_id] = name
                            continue
                    except Exception:
                        pass
                prefix = fallback_location_label
                resolved[location_id] = f"{prefix} {location_id}"
            # Structure ESI gives solar_system_id but not security status. Resolve
            # each unique system through the public endpoint so rig multipliers
            # cannot silently default a null/low structure to high-sec.
            system_cache: dict[int, dict[str, object]] = {}
            for info in structures.values():
                try:
                    system_id = int(info.get("solar_system_id", 0) or 0)
                except (TypeError, ValueError):
                    system_id = 0
                if system_id <= 0:
                    continue
                if system_id not in system_cache:
                    try:
                        system_cache[system_id] = self.esi_client.universe_system_info(system_id)
                    except Exception:
                        system_cache[system_id] = {}
                system_info = system_cache.get(system_id, {})
                try:
                    info["security_status"] = float(system_info.get("security_status"))
                except (TypeError, ValueError):
                    pass
            return {
                "character": record,
                "user_visible": bool(user_visible),
                "character_id": character_id,
                "quantities": quantities,
                "names": resolved,
                "location_types": location_types,
                "structures": structures,
                "skills": skills,
                "blueprints": blueprints,
                "jobs": jobs,
            }

        self.background_tasks.start(
            "industry_assets",
            work,
            on_success=self._inventory_refresh_complete,
            on_error=self._inventory_refresh_failed,
            on_done=lambda: self.refresh_inventory_button.setEnabled(
                int(self.manufacturing_character_combo.currentData() or 0) > 0
            ),
        )

    def _inventory_refresh_complete(self, payload: object) -> None:
        if not isinstance(payload, dict):
            self._inventory_refresh_failed("—")
            return
        character_id = int(payload.get("character_id", 0) or 0)
        if character_id != int(self.manufacturing_character_combo.currentData() or 0):
            return
        record = payload.get("character")
        if isinstance(record, dict):
            self._persist_character_record(record)
        raw_quantities = payload.get("quantities", {})
        raw_names = payload.get("names", {})
        self._inventory_by_location = {
            int(location_id): {int(type_id): int(quantity) for type_id, quantity in items.items()}
            for location_id, items in raw_quantities.items()
            if isinstance(items, dict)
        } if isinstance(raw_quantities, dict) else {}
        self._inventory_location_names = {
            int(location_id): str(name)
            for location_id, name in raw_names.items()
        } if isinstance(raw_names, dict) else {}
        raw_types = payload.get("location_types", {})
        self._inventory_location_types = {int(key): str(value) for key, value in raw_types.items()} if isinstance(raw_types, dict) else {}
        raw_structures = payload.get("structures", {})
        self._inventory_structure_info = {int(key): dict(value) for key, value in raw_structures.items() if isinstance(value, dict)} if isinstance(raw_structures, dict) else {}
        self._inventory_loaded_character_id = character_id
        raw_skills = payload.get("skills", {})
        self._skill_levels = {int(key): int(value) for key, value in raw_skills.items()} if isinstance(raw_skills, dict) else {}
        raw_blueprints = payload.get("blueprints", [])
        self._character_blueprints = [dict(value) for value in raw_blueprints if isinstance(value, dict)] if isinstance(raw_blueprints, list) else []
        raw_jobs = payload.get("jobs", [])
        self._industry_jobs = [dict(value) for value in raw_jobs if isinstance(value, dict)] if isinstance(raw_jobs, list) else []
        self._incoming_by_location = self._build_incoming_job_quantities(self._industry_jobs)
        self._update_skill_status()
        self._ensure_location_station_profiles()

        remembered_location = int(self.config.get("industry_inventory_location_id", 0) or 0)
        self._repopulate_inventory_locations(remembered_location)
        self.inventory_status_label.setText(
            self.tr("industrial_inventory_loaded_cache_notice", locations=len(self._inventory_by_location))
        )
        self.inventoryChanged.emit()
        if self._current_plan is not None:
            # Background ESI refreshes must not pop progress bars or make the
            # layout jump. Keep the old plan visible until the silent worker
            # replaces it. Manual asset refresh may still show progress.
            self.calculate_plan(show_progress=bool(payload.get("user_visible", False)))

    def _inventory_refresh_failed(self, error: str) -> None:
        self.inventory_status_label.setText(self.tr("industrial_inventory_failed", error=error))

    def _build_incoming_job_quantities(self, jobs: list[dict[str, object]]) -> dict[int, dict[int, int]]:
        incoming: dict[int, dict[int, int]] = {}
        for job in jobs:
            status = str(job.get("status") or "").casefold()
            if status not in {"active", "paused", "ready"}:
                continue
            try:
                activity_id = int(job.get("activity_id", 0) or 0)
                product_type_id = int(job.get("product_type_id", 0) or 0)
                runs = max(0, int(job.get("runs", 0) or 0))
                location_id = int(job.get("output_location_id", 0) or job.get("facility_id", 0) or 0)
            except (TypeError, ValueError):
                continue
            if activity_id not in {MANUFACTURING_ACTIVITY_ID, REACTION_ACTIVITY_ID} or product_type_id <= 0 or location_id <= 0 or runs <= 0:
                continue
            recipe = self.database.recipe_for_product(product_type_id) if self.database.is_ready() else None
            output_per_run = max(1, int(recipe.output_quantity)) if recipe is not None else 1
            bucket = incoming.setdefault(location_id, {})
            bucket[product_type_id] = int(bucket.get(product_type_id, 0)) + runs * output_per_run
        return incoming

    def _owned_quantities(self) -> dict[int, int] | None:
        if self._inventory_loaded_character_id <= 0:
            return None
        location_id = int(self.inventory_location_combo.currentData() or 0)
        if location_id > 0:
            return dict(self._inventory_by_location.get(location_id, {}))
        return aggregate_all_locations(self._inventory_by_location)

    def _acquired_key(self, type_id: int) -> str:
        if self._current_plan is None:
            return str(int(type_id))
        return f"{self._current_plan.root_type_id}:{self._current_plan.target_quantity}:{int(type_id)}"

    def _is_manually_acquired(self, type_id: int) -> bool:
        raw = self.config.get("industry_acquired_items", {})
        return bool(raw.get(self._acquired_key(type_id), False)) if isinstance(raw, dict) else False

    def _set_manually_acquired(self, type_id: int, checked: bool) -> None:
        raw = self.config.get("industry_acquired_items", {})
        values = dict(raw) if isinstance(raw, dict) else {}
        key = self._acquired_key(type_id)
        if checked:
            values[key] = True
        else:
            values.pop(key, None)
        self.config.set("industry_acquired_items", values)
        self._queue_calculation()

    def _clear_acquired_category(self, code: str, *, construction: bool) -> None:
        if self._current_plan is None:
            return
        rows = self._rows_for_construction(code) if construction else self._rows_for_resource(code)
        if not rows:
            return
        raw = self.config.get("industry_acquired_items", {})
        values = dict(raw) if isinstance(raw, dict) else {}
        changed = False
        for row in rows:
            key = self._acquired_key(int(row.type_id))
            if key in values:
                values.pop(key, None)
                changed = True
        if not changed:
            return
        self.config.set("industry_acquired_items", values)
        self._queue_calculation()

    def _make_acquired_button(self, type_id: int, *, satisfied: bool = False) -> QToolButton:
        button = QToolButton()
        button.setCheckable(True)
        manual = self._is_manually_acquired(type_id)
        button.setText("✓" if (manual or satisfied) else "+")
        button.setFixedWidth(28)
        button.setChecked(manual)
        button.setToolTip(self.tr("industrial_mark_acquired"))
        if manual or satisfied:
            button.setStyleSheet("QToolButton { background:#235b3c; border:1px solid #68c78a; font-weight:700; }")
        button.toggled.connect(lambda checked, value=int(type_id): self._set_manually_acquired(value, checked))
        return button

    def _favorite_location_ids(self) -> set[int]:
        raw = self.config.get("industry_favorite_locations", [])
        if not isinstance(raw, list):
            return set()
        result: set[int] = set()
        for value in raw:
            try:
                location_id = int(value)
            except (TypeError, ValueError):
                continue
            if location_id > 0:
                result.add(location_id)
        return result

    def _update_favorite_location_button(self) -> None:
        location_id = int(self.inventory_location_combo.currentData() or 0)
        favorite = location_id > 0 and location_id in self._favorite_location_ids()
        self.favorite_location_button.setText("★" if favorite else "☆")
        self.favorite_location_button.setEnabled(location_id > 0)

    def _toggle_favorite_location(self) -> None:
        location_id = int(self.inventory_location_combo.currentData() or 0)
        if location_id <= 0:
            return
        values = self._favorite_location_ids()
        if location_id in values:
            values.remove(location_id)
        else:
            values.add(location_id)
        self.config.set("industry_favorite_locations", sorted(values))
        current = location_id
        # Rebuild the current list so favorites move to the top immediately.
        if self._inventory_by_location:
            self._repopulate_inventory_locations(current)
        self._update_favorite_location_button()

    def _repopulate_inventory_locations(self, remembered_location: int = 0) -> None:
        favorites = self._favorite_location_ids()
        self.inventory_location_combo.blockSignals(True)
        self.inventory_location_combo.clear()
        self.inventory_location_combo.addItem(self.tr("industrial_inventory_all_locations"), 0)
        selected_index = 0
        for location_id in sorted(
            self._inventory_by_location,
            key=lambda value: (0 if value in favorites else 1, self._inventory_location_names.get(value, str(value)).casefold()),
        ):
            name = self._inventory_location_names.get(location_id, str(location_id))
            display = f"★ {name}" if location_id in favorites else name
            self.inventory_location_combo.addItem(display, location_id)
            self.inventory_location_combo.setItemData(self.inventory_location_combo.count() - 1, name, Qt.ItemDataRole.ToolTipRole)
            if location_id == int(remembered_location):
                selected_index = self.inventory_location_combo.count() - 1
        self.inventory_location_combo.setCurrentIndex(selected_index)
        self.inventory_location_combo.blockSignals(False)
        current_location = int(self.inventory_location_combo.currentData() or 0)
        self.config.set("industry_inventory_location_id", current_location)
        self._update_favorite_location_button()
        self._refresh_favorite_location_combo()
        self._select_location_station_profile(current_location)

    def _refresh_favorite_location_combo(self) -> None:
        if not hasattr(self, "favorite_location_combo"):
            return
        favorites = self._favorite_location_ids()
        current_location = int(self.inventory_location_combo.currentData() or 0) if hasattr(self, "inventory_location_combo") else 0
        self.favorite_location_combo.blockSignals(True)
        self.favorite_location_combo.clear()
        self.favorite_location_combo.addItem(self.tr("industrial_favorite_locations_choose"), 0)
        selected = 0
        for location_id in sorted(favorites, key=lambda value: self._inventory_location_names.get(value, str(value)).casefold()):
            name = self._inventory_location_names.get(location_id, str(location_id))
            self.favorite_location_combo.addItem(name, location_id)
            self.favorite_location_combo.setItemData(self.favorite_location_combo.count() - 1, name, Qt.ItemDataRole.ToolTipRole)
            if location_id == current_location:
                selected = self.favorite_location_combo.count() - 1
        self.favorite_location_combo.setCurrentIndex(selected)
        self.favorite_location_combo.blockSignals(False)

    def _favorite_location_selected(self, _index: int) -> None:
        location_id = int(self.favorite_location_combo.currentData() or 0)
        if location_id <= 0:
            return
        index = self.inventory_location_combo.findData(location_id)
        if index >= 0 and index != self.inventory_location_combo.currentIndex():
            self.inventory_location_combo.setCurrentIndex(index)

    def _detect_location_structure_type(self, location_id: int) -> str:
        info = self._inventory_structure_info.get(int(location_id), {})
        type_id = int(info.get("type_id", 0) or 0) if isinstance(info, dict) else 0
        type_name = ""
        if type_id > 0 and self.database.is_ready():
            product = self.database.product(type_id)
            type_name = str(product.name if product is not None else "")
        text = f"{type_name} {self._inventory_location_names.get(int(location_id), '')}".casefold()
        for value in ("sotiyo", "azbel", "raitaru", "tatara", "athanor", "keepstar", "fortizar", "astrahus"):
            if value in text:
                return value
        if int(location_id) < 1_000_000_000_000 and self._inventory_location_types.get(int(location_id), "").casefold() == "station":
            return "npc"
        return "custom"

    def _ensure_location_station_profiles(self) -> None:
        profiles = self._station_profiles()
        by_location = {int(profile.get("location_id", 0) or 0): profile for profile in profiles if int(profile.get("location_id", 0) or 0) > 0}
        changed = False
        for location_id, name in self._inventory_location_names.items():
            location_type = self._inventory_location_types.get(location_id, "").casefold()
            if location_id < 1_000_000_000_000 and location_type != "station":
                continue
            detected = self._detect_location_structure_type(location_id)
            info = self._inventory_structure_info.get(int(location_id), {})
            detected_security = ""
            if isinstance(info, dict):
                try:
                    security_status = float(info.get("security_status"))
                    detected_security = "high" if security_status >= 0.45 else "low" if security_status > 0.0 else "null"
                except (TypeError, ValueError):
                    detected_security = ""
            profile = by_location.get(location_id)
            if profile is None:
                profile = default_station_profile(f"location-{location_id}")
                try:
                    solar_system_id = int(info.get("solar_system_id", 0) or 0) if isinstance(info, dict) else 0
                except (TypeError, ValueError):
                    solar_system_id = 0
                profile.update({
                    "id": f"location-{location_id}",
                    "name": name,
                    "structure_type": detected,
                    "security_band": detected_security or "high",
                    "location_id": int(location_id),
                    "solar_system_id": solar_system_id,
                    # Rigs on alliance/public structures are intentionally manual.
                    "rigs": [],
                })
                profiles.append(profile)
                by_location[location_id] = profile
                changed = True
            else:
                if str(profile.get("name") or "") != name:
                    profile["name"] = name
                    changed = True
                current_type = str(profile.get("structure_type") or "custom")
                if detected != "custom" and current_type in {"custom", "npc"} and current_type != detected:
                    profile["structure_type"] = detected
                    changed = True
                if detected_security and str(profile.get("security_band") or "") != detected_security:
                    profile["security_band"] = detected_security
                    changed = True
                try:
                    solar_system_id = int(info.get("solar_system_id", 0) or 0) if isinstance(info, dict) else 0
                except (TypeError, ValueError):
                    solar_system_id = 0
                if solar_system_id > 0 and int(profile.get("solar_system_id", 0) or 0) != solar_system_id:
                    profile["solar_system_id"] = solar_system_id
                    changed = True
        if changed:
            self.config.set("industry_station_profiles", normalize_station_profiles(profiles))
            self._refresh_station_profile_combos()
            self.stationProfilesChanged.emit()

    def _select_location_station_profile(self, location_id: int) -> None:
        if int(location_id) <= 0:
            return
        profile_id = f"location-{int(location_id)}"
        index = self.default_station_combo.findData(profile_id) if hasattr(self, "default_station_combo") else -1
        if index >= 0 and index != self.default_station_combo.currentIndex():
            self.default_station_combo.setCurrentIndex(index)

    def _seed_default_station_profiles(self) -> None:
        if bool(self.config.get("industry_station_presets_v096_seeded", False)):
            return
        raw = self.config.get("industry_station_profiles", [])
        legacy_zero = False
        if isinstance(raw, list) and len(raw) == 1 and isinstance(raw[0], dict):
            legacy = raw[0]
            legacy_zero = (
                str(legacy.get("id") or "default") == "default"
                and str(legacy.get("structure_type") or "npc") == "npc"
                and not legacy.get("rigs")
            )
        existing = [] if legacy_zero else normalize_station_profiles(raw) if isinstance(raw, list) and raw else []
        presets = normalize_station_profiles(default_station_profiles())
        if not existing:
            merged = presets
        else:
            merged = list(existing)
            known_ids = {str(profile.get("id")) for profile in merged}
            for preset in presets:
                if str(preset.get("id")) not in known_ids:
                    merged.append(preset)
        self.config.set("industry_station_profiles", merged, save=False)
        if legacy_zero or not str(self.config.get("industry_default_station_profile_id", "") or ""):
            self.config.set("industry_default_station_profile_id", "sotiyo-t1", save=False)
        if legacy_zero or not str(self.config.get("industry_station_profile_manufacturing", "") or ""):
            self.config.set("industry_station_profile_manufacturing", "sotiyo-t1", save=False)
        if legacy_zero or not str(self.config.get("industry_station_profile_reaction", "") or ""):
            self.config.set("industry_station_profile_reaction", "tatara-t1", save=False)
        if not str(self.config.get("industry_station_profile_reprocessing", "") or ""):
            self.config.set("industry_station_profile_reprocessing", "tatara-t1", save=False)
        self.config.set("industry_station_presets_v096_seeded", True)

    def _station_profiles(self) -> list[dict[str, object]]:
        return normalize_station_profiles(self.config.get("industry_station_profiles", []))

    def _profile_by_id(self, profile_id: object) -> dict[str, object]:
        profiles = self._station_profiles()
        wanted = str(profile_id or "")
        return next((profile for profile in profiles if str(profile.get("id")) == wanted), profiles[0])

    def _refresh_station_profile_combos(self) -> None:
        if not hasattr(self, "default_station_combo"):
            return
        profiles = self._station_profiles()
        profiles = sorted(
            profiles,
            key=lambda profile: (
                0 if int(profile.get("location_id", 0) or 0) > 0 else 1,
                str(profile.get("name") or profile.get("id") or "").casefold(),
            ),
        )
        default_id = str(self.config.get("industry_default_station_profile_id", profiles[0].get("id", "default")) or profiles[0].get("id", "default"))
        ids = {str(profile.get("id")) for profile in profiles}
        if default_id not in ids:
            default_id = str(profiles[0].get("id"))
            self.config.set("industry_default_station_profile_id", default_id)
        self.default_station_combo.blockSignals(True)
        self.default_station_combo.clear()
        default_index = 0
        for profile in profiles:
            profile_id = str(profile.get("id"))
            self.default_station_combo.addItem(str(profile.get("name") or profile_id), profile_id)
            if profile_id == default_id:
                default_index = self.default_station_combo.count() - 1
        self.default_station_combo.setCurrentIndex(default_index)
        self.default_station_combo.blockSignals(False)
        for code, (_box, _table, _copy, combo) in self.construction_groups.items():
            remembered = str(self.config.get(f"industry_station_profile_{code}", "") or "")
            combo.blockSignals(True)
            combo.clear()
            combo.addItem(self.tr("industrial_station_use_default"), "")
            selected = 0
            for profile in profiles:
                profile_id = str(profile.get("id"))
                combo.addItem(str(profile.get("name") or profile_id), profile_id)
                if profile_id == remembered:
                    selected = combo.count() - 1
            combo.setCurrentIndex(selected)
            combo.blockSignals(False)

    def _selected_station_profile(self, code: str) -> dict[str, object]:
        selected_id = ""
        entry = self.construction_groups.get(str(code))
        if entry is not None:
            selected_id = str(entry[3].currentData() or "")
        if not selected_id:
            selected_id = str(self.default_station_combo.currentData() or "")
        return self._profile_by_id(selected_id)

    def _station_location_id(self, code: str) -> int:
        profile = self._selected_station_profile(str(code))
        try:
            location_id = int(profile.get("location_id", 0) or 0)
        except (TypeError, ValueError):
            location_id = 0
        if location_id > 0:
            return location_id
        # Compatibility for generic presets: until a physical ESI station is
        # selected, the explicit material warehouse is the only real location
        # PEARL can safely associate with that production category.
        try:
            return int(self.inventory_location_combo.currentData() or 0)
        except (TypeError, ValueError):
            return 0

    def _location_name(self, location_id: int) -> str:
        location_id = int(location_id or 0)
        if location_id <= 0:
            return self.tr("industrial_inventory_all_locations")
        return str(self._inventory_location_names.get(location_id) or f"{location_id}")

    def _default_station_changed(self, _index: int) -> None:
        profile_id = str(self.default_station_combo.currentData() or "")
        if profile_id:
            self.config.set("industry_default_station_profile_id", profile_id)
            self._queue_calculation()

    def _category_station_changed(self, code: str) -> None:
        entry = self.construction_groups.get(str(code))
        if entry is None:
            return
        self.config.set(f"industry_station_profile_{code}", str(entry[3].currentData() or ""))
        self._queue_calculation()

    def _update_skill_status(self) -> None:
        character_id = int(self.manufacturing_character_combo.currentData() or 0)
        character = self._character_by_id(character_id)
        if character_id <= 0 or character is None:
            self.skill_status_label.setText("")
            return
        if not EsiClient.record_has_scopes(character, (SKILL_ESI_SCOPE,)):
            self.skill_status_label.setText(self.tr("industrial_skills_relogin_required"))
            return
        summary = self.tr(
            "industrial_skill_summary",
            industry=int(self._skill_levels.get(self.INDUSTRY_SKILL_ID, 0)),
            advanced=int(self._skill_levels.get(self.ADVANCED_INDUSTRY_SKILL_ID, 0)),
            reactions=int(self._skill_levels.get(self.REACTIONS_SKILL_ID, 0)),
        )
        missing_industry_scopes = []
        if not EsiClient.record_has_scopes(character, (BLUEPRINT_ESI_SCOPE,)):
            missing_industry_scopes.append("BP")
        if not EsiClient.record_has_scopes(character, (INDUSTRY_JOBS_ESI_SCOPE,)):
            missing_industry_scopes.append("Jobs")
        if missing_industry_scopes:
            summary += " · " + self.tr("industrial_scope_industry_relogin", scopes=", ".join(missing_industry_scopes))
        else:
            summary += " · " + self.tr(
                "industrial_scope_industry_ready",
                blueprints=len(self._character_blueprints),
                jobs=len(self._industry_jobs),
            )
        self.skill_status_label.setText(summary)

    def _open_station_profiles_dialog(self) -> None:
        # Keep this window modeless: Preview thumbnails are separate PEARL
        # top-level windows and must remain usable while an industrialist edits
        # station/rig data. QDialog.exec() previously created an application
        # modal loop that blocked those previews.
        existing = self._station_profiles_dialog
        if existing is not None and existing.isVisible():
            existing.raise_()
            existing.activateWindow()
            return
        working = copy.deepcopy(self._station_profiles())
        dialog = QDialog(self)
        dialog.setModal(False)
        dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, True)
        self._station_profiles_dialog = dialog
        dialog.setWindowTitle(self.tr("industrial_station_profiles"))
        dialog.resize(1100, 735)
        root = QVBoxLayout(dialog)

        chooser = QHBoxLayout()
        profile_combo = NoWheelComboBox()
        profile_combo.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        add_button = QPushButton(self.tr("industrial_profile_add"))
        delete_button = QPushButton(self.tr("industrial_profile_delete"))
        chooser.addWidget(profile_combo, 1)
        chooser.addWidget(add_button)
        chooser.addWidget(delete_button)
        root.addLayout(chooser)

        form = QGridLayout()
        name_edit = QLineEdit()
        structure_combo = NoWheelComboBox()
        for code, preset in STRUCTURE_PRESETS.items():
            structure_combo.addItem(str(preset.get("label") or code), code)
        security_combo = NoWheelComboBox()
        security_combo.addItem(self.tr("industrial_security_high"), "high")
        security_combo.addItem(self.tr("industrial_security_low"), "low")
        security_combo.addItem(self.tr("industrial_security_null"), "null")
        form.addWidget(QLabel(self.tr("industrial_profile_name")), 0, 0)
        form.addWidget(name_edit, 0, 1, 1, 5)
        form.addWidget(QLabel(self.tr("industrial_structure_type")), 1, 0)
        form.addWidget(structure_combo, 1, 1)
        form.addWidget(QLabel(self.tr("industrial_security_band")), 1, 2)
        form.addWidget(security_combo, 1, 3)
        role_summary = QLabel()
        role_summary.setWordWrap(True)
        form.addWidget(role_summary, 1, 4, 1, 2)

        custom_labels = (
            ("custom_manufacturing_material_pct", "industrial_profile_material_bonus"),
            ("custom_manufacturing_time_pct", "industrial_profile_manufacturing_time"),
            ("custom_reaction_time_pct", "industrial_profile_reaction_time"),
            ("custom_reprocessing_role_pct", "industrial_profile_reprocessing_role"),
        )
        custom_spins: dict[str, QDoubleSpinBox] = {}
        for row, (key, label_key) in enumerate(custom_labels, start=2):
            spin = QDoubleSpinBox()
            spin.setRange(0.0, 99.0)
            spin.setDecimals(3)
            spin.setSuffix(" %")
            custom_spins[key] = spin
            form.addWidget(QLabel(self.tr(label_key)), row, 0)
            form.addWidget(spin, row, 1)

        manual_override_check = QCheckBox(self.tr("industrial_profile_manual_override"))
        manual_override_check.setToolTip(self.tr("industrial_profile_manual_override_tooltip"))
        restore_official_button = QPushButton(self.tr("industrial_profile_restore_official"))
        facility_tax_spin = QDoubleSpinBox()
        facility_tax_spin.setRange(0.0, 100.0)
        facility_tax_spin.setDecimals(3)
        facility_tax_spin.setSuffix(" %")
        facility_tax_spin.setToolTip(self.tr("industrial_profile_facility_tax_tooltip"))
        form.addWidget(manual_override_check, 2, 2, 1, 2)
        form.addWidget(restore_official_button, 2, 4, 1, 2)
        form.addWidget(QLabel(self.tr("industrial_profile_facility_tax")), 3, 2)
        form.addWidget(facility_tax_spin, 3, 3)
        root.addLayout(form)

        implant_box = QGroupBox(self.tr("industrial_profile_implants"))
        implant_grid = QGridLayout(implant_box)
        implant_spins: dict[str, QDoubleSpinBox] = {}
        implant_specs = (
            ("implant_manufacturing_time_pct", "industrial_profile_manufacturing_time"),
            ("implant_reaction_time_pct", "industrial_profile_reaction_time"),
            ("implant_reprocessing_yield_pct", "industrial_profile_reprocessing_yield"),
        )
        for column, (key, label_key) in enumerate(implant_specs):
            spin = QDoubleSpinBox()
            spin.setRange(0.0, 99.0)
            spin.setDecimals(3)
            spin.setSuffix(" %")
            implant_spins[key] = spin
            implant_grid.addWidget(QLabel(self.tr(label_key)), 0, column)
            implant_grid.addWidget(spin, 1, column)
        root.addWidget(implant_box)

        rig_box = QGroupBox(self.tr("industrial_profile_rigs"))
        rig_layout = QVBoxLayout(rig_box)
        rigs_table = QTableWidget(3, 6)
        rigs_table.verticalHeader().setVisible(False)
        rigs_table.setHorizontalHeaderLabels([
            self.tr("industrial_rig_preset"),
            self.tr("industrial_rig_material"),
            self.tr("industrial_rig_manufacturing_time"),
            self.tr("industrial_rig_reaction_material"),
            self.tr("industrial_rig_reaction_time"),
            self.tr("industrial_rig_reprocessing"),
        ])
        rigs_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        for column in range(1, 6):
            rigs_table.horizontalHeader().setSectionResizeMode(column, QHeaderView.ResizeMode.Interactive)
            rigs_table.setColumnWidth(column, 125)
        rig_edits: list[tuple[QComboBox, QDoubleSpinBox, QDoubleSpinBox, QDoubleSpinBox, QDoubleSpinBox, QDoubleSpinBox]] = []
        for row in range(3):
            preset_combo = NoWheelComboBox()
            preset_combo.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
            spins: list[QDoubleSpinBox] = []
            rigs_table.setCellWidget(row, 0, preset_combo)
            for column in range(1, 6):
                spin = QDoubleSpinBox()
                spin.setRange(0.0, 99.0)
                spin.setDecimals(3)
                spin.setSuffix(" %")
                rigs_table.setCellWidget(row, column, spin)
                spins.append(spin)
            rig_edits.append((preset_combo, *spins))
        rig_layout.addWidget(rigs_table)
        root.addWidget(rig_box, 1)

        current_index = {"value": 0}
        reading_form = {"value": False}

        def update_role_summary() -> None:
            structure = str(structure_combo.currentData() or "npc")
            manual = bool(manual_override_check.isChecked()) or structure == "custom"
            for spin in custom_spins.values():
                spin.setEnabled(manual)
            restore_official_button.setEnabled(structure != "custom")
            temp: dict[str, object] = {
                "structure_type": structure,
                "security_band": str(security_combo.currentData() or "high"),
                "manual_bonus_override": manual_override_check.isChecked(),
            }
            for key, spin in custom_spins.items():
                temp[key] = spin.value()
            role_summary.setText(self.tr(
                "industrial_station_role_summary",
                material=structure_bonus(temp, "manufacturing_material_pct"),
                manufacturing=structure_bonus(temp, "manufacturing_time_pct"),
                reaction=structure_bonus(temp, "reaction_time_pct"),
                reprocess=structure_bonus(temp, "reprocessing_role_pct"),
            ))

        def load_official_structure_values() -> None:
            structure = str(structure_combo.currentData() or "npc")
            temp = {"structure_type": structure}
            mapping = {
                "custom_manufacturing_material_pct": "manufacturing_material_pct",
                "custom_manufacturing_time_pct": "manufacturing_time_pct",
                "custom_reaction_time_pct": "reaction_time_pct",
                "custom_reprocessing_role_pct": "reprocessing_role_pct",
            }
            for custom_key, bonus_key in mapping.items():
                custom_spins[custom_key].setValue(official_structure_bonus(temp, bonus_key))

        def restore_official() -> None:
            manual_override_check.setChecked(False)
            load_official_structure_values()
            update_role_summary()

        def populate_preset_combo(combo: QComboBox, selected: str = "") -> None:
            combo.blockSignals(True)
            combo.clear()
            combo.addItem(self.tr("industrial_rig_none"), "")
            for preset_id, preset in compatible_rig_presets(structure_combo.currentData()):
                combo.addItem(str(preset.get("name") or preset_id), preset_id)
            combo.addItem(self.tr("industrial_rig_custom"), "custom")
            index = combo.findData(selected)
            combo.setCurrentIndex(index if index >= 0 else 0)
            combo.blockSignals(False)

        def set_rig_values(row: int, preset_id: str, rig: dict[str, object] | None = None) -> None:
            combo, mat, mtime, rmat, rtime, reprocess = rig_edits[row]
            values = dict(RIG_PRESETS.get(preset_id, {}))
            if rig:
                values.update(rig)
            mat.setValue(float(values.get("manufacturing_material_pct", 0.0) or 0.0))
            mtime.setValue(float(values.get("manufacturing_time_pct", 0.0) or 0.0))
            rmat.setValue(float(values.get("reaction_material_pct", 0.0) or 0.0))
            rtime.setValue(float(values.get("reaction_time_pct", 0.0) or 0.0))
            reprocess.setValue(float(values.get("reprocessing_flat_pct", values.get("reprocessing_yield_pct", 0.0)) or 0.0))

        def rig_preset_changed(row: int) -> None:
            if reading_form["value"]:
                return
            preset_id = str(rig_edits[row][0].currentData() or "")
            if preset_id and preset_id != "custom":
                set_rig_values(row, preset_id)
            elif not preset_id:
                set_rig_values(row, "")

        for row, widgets in enumerate(rig_edits):
            widgets[0].currentIndexChanged.connect(lambda _index, r=row: rig_preset_changed(r))

        def repopulate_rig_presets(preserve: bool = True) -> None:
            for row, widgets in enumerate(rig_edits):
                previous = str(widgets[0].currentData() or "") if preserve else ""
                populate_preset_combo(widgets[0], previous)
                if widgets[0].currentData() in (None, "") and not preserve:
                    set_rig_values(row, "")

        def write_form(index: int) -> None:
            if not (0 <= index < len(working)):
                return
            profile = working[index]
            profile["name"] = name_edit.text().strip() or self.tr("industrial_profile_default_name")
            profile["structure_type"] = str(structure_combo.currentData() or "npc")
            profile["security_band"] = str(security_combo.currentData() or "high")
            profile["manual_bonus_override"] = bool(manual_override_check.isChecked())
            profile["facility_tax_pct"] = float(facility_tax_spin.value())
            for key, spin in custom_spins.items():
                profile[key] = float(spin.value())
            for key, spin in implant_spins.items():
                profile[key] = float(spin.value())
            rigs: list[dict[str, object]] = []
            for slot, (combo, mat, mtime, rmat, rtime, reprocess) in enumerate(rig_edits, start=1):
                preset_id = str(combo.currentData() or "")
                if not preset_id and all(spin.value() <= 0 for spin in (mat, mtime, rmat, rtime, reprocess)):
                    continue
                preset = dict(RIG_PRESETS.get(preset_id, {})) if preset_id not in {"", "custom"} else {}
                family = str(preset.get("security_family") or ("reprocessing" if reprocess.value() > 0 else "reaction" if (rmat.value() > 0 or rtime.value() > 0) else "manufacturing"))
                scope = str(preset.get("scope") or ("reprocessing" if reprocess.value() > 0 else "reaction" if (rmat.value() > 0 or rtime.value() > 0) else "all"))
                rigs.append({
                    "preset_id": "" if preset_id == "custom" else preset_id,
                    "name": str(preset.get("name") or self.tr("industrial_custom_rig_name", slot=slot)),
                    "size": str(preset.get("size") or "any"),
                    "scope": scope,
                    "security_family": family,
                    "manufacturing_material_pct": float(mat.value()),
                    "manufacturing_time_pct": float(mtime.value()),
                    "reaction_material_pct": float(rmat.value()),
                    "reaction_time_pct": float(rtime.value()),
                    "reprocessing_flat_pct": float(reprocess.value()),
                })
            profile["rigs"] = rigs

        def read_form(index: int) -> None:
            if not (0 <= index < len(working)):
                return
            reading_form["value"] = True
            try:
                profile = normalize_station_profiles([working[index]])[0]
                working[index] = profile
                name_edit.setText(str(profile.get("name") or ""))
                structure = str(profile.get("structure_type") or "npc")
                structure_combo.setCurrentIndex(max(0, structure_combo.findData(structure)))
                security = str(profile.get("security_band") or "high")
                security_combo.setCurrentIndex(max(0, security_combo.findData(security)))
                manual_override_check.setChecked(bool(profile.get("manual_bonus_override", False)))
                facility_tax_spin.setValue(float(profile.get("facility_tax_pct", 0.0) or 0.0))
                if structure != "custom" and not manual_override_check.isChecked():
                    load_official_structure_values()
                else:
                    for key, spin in custom_spins.items():
                        spin.setValue(float(profile.get(key, 0.0) or 0.0))
                for key, spin in implant_spins.items():
                    spin.setValue(float(profile.get(key, 0.0) or 0.0))
                rigs = profile.get("rigs", []) if isinstance(profile.get("rigs"), list) else []
                for row, widgets in enumerate(rig_edits):
                    rig = rigs[row] if row < len(rigs) and isinstance(rigs[row], dict) else {}
                    preset_id = str(rig.get("preset_id") or ("custom" if rig else ""))
                    populate_preset_combo(widgets[0], preset_id)
                    set_rig_values(row, preset_id, rig)
                update_role_summary()
            finally:
                reading_form["value"] = False

        def rebuild_combo(select: int = 0) -> None:
            profile_combo.blockSignals(True)
            profile_combo.clear()
            for profile in working:
                profile_combo.addItem(str(profile.get("name") or profile.get("id")), str(profile.get("id")))
            profile_combo.setCurrentIndex(max(0, min(select, len(working) - 1)))
            profile_combo.blockSignals(False)
            current_index["value"] = profile_combo.currentIndex()
            read_form(current_index["value"])

        def change_profile(index: int) -> None:
            write_form(current_index["value"])
            current_index["value"] = int(index)
            read_form(current_index["value"])

        def add_profile() -> None:
            write_form(current_index["value"])
            existing = {str(profile.get("id")) for profile in working}
            number = len(working) + 1
            profile_id = f"profile-{number}"
            while profile_id in existing:
                number += 1
                profile_id = f"profile-{number}"
            profile = default_station_profile(profile_id)
            profile["name"] = self.tr("industrial_profile_new_name", number=number)
            working.append(profile)
            rebuild_combo(len(working) - 1)

        def delete_profile() -> None:
            if len(working) <= 1:
                return
            index = current_index["value"]
            working.pop(index)
            rebuild_combo(max(0, index - 1))

        def structure_changed(_index: int) -> None:
            if not reading_form["value"]:
                if not manual_override_check.isChecked():
                    load_official_structure_values()
                repopulate_rig_presets(preserve=False)
            update_role_summary()

        def manual_override_changed(_checked: bool) -> None:
            if not reading_form["value"] and not manual_override_check.isChecked():
                load_official_structure_values()
            update_role_summary()

        def save_profiles() -> None:
            write_form(current_index["value"])
            normalized = normalize_station_profiles(working)
            self.config.set("industry_station_profiles", normalized)
            valid_ids = {str(profile.get("id")) for profile in normalized}
            default_id = str(self.config.get("industry_default_station_profile_id", "") or "")
            if default_id not in valid_ids:
                self.config.set("industry_default_station_profile_id", str(normalized[0].get("id")))
            for code in self.CONSTRUCTION_ORDER:
                selected = str(self.config.get(f"industry_station_profile_{code}", "") or "")
                if selected and selected not in valid_ids:
                    self.config.set(f"industry_station_profile_{code}", "")
            reprocessing = str(self.config.get("industry_station_profile_reprocessing", "") or "")
            if reprocessing and reprocessing not in valid_ids:
                self.config.set("industry_station_profile_reprocessing", "")
            self._refresh_station_profile_combos()
            self.stationProfilesChanged.emit()
            self._queue_calculation()
            dialog.accept()

        def dialog_finished(_result: int) -> None:
            if self._station_profiles_dialog is dialog:
                self._station_profiles_dialog = None

        profile_combo.currentIndexChanged.connect(change_profile)
        add_button.clicked.connect(add_profile)
        delete_button.clicked.connect(delete_profile)
        structure_combo.currentIndexChanged.connect(structure_changed)
        security_combo.currentIndexChanged.connect(lambda _index: update_role_summary())
        manual_override_check.toggled.connect(manual_override_changed)
        restore_official_button.clicked.connect(restore_official)
        for spin in custom_spins.values():
            spin.valueChanged.connect(lambda _value: update_role_summary())
        rebuild_combo(0)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(save_profiles)
        buttons.rejected.connect(dialog.reject)
        dialog.finished.connect(dialog_finished)
        root.addWidget(buttons)
        dialog.show()
        dialog.raise_()
        dialog.activateWindow()

    @staticmethod
    def _duration(seconds: int | None) -> str:
        if seconds is None:
            return "—"
        total = max(0, int(seconds))
        if total <= 0:
            return "0m"
        days, rem = divmod(total, 86400)
        hours, rem = divmod(rem, 3600)
        minutes = max(1, (rem + 59) // 60) if not days and not hours else rem // 60
        parts: list[str] = []
        if days:
            parts.append(f"{days}d")
        if hours:
            parts.append(f"{hours}h")
        if minutes or not parts:
            parts.append(f"{minutes}m")
        return " ".join(parts)

    @staticmethod
    def _highlight_row(table: QTableWidget, row_index: int, *, satisfied: bool, partial: bool = False) -> None:
        if satisfied:
            brush = QBrush(QColor("#183d2a"))
        elif partial:
            brush = QBrush(QColor("#3a3218"))
        else:
            return
        for column in range(table.columnCount()):
            item = table.item(row_index, column)
            if item is not None:
                item.setBackground(brush)

    def _update_data_status(self, override: str = "") -> None:
        if override:
            self.data_status_label.setText(override)
            return
        if self.database.is_ready():
            stamp = self.database.downloaded_at()
            if stamp > 0:
                when = datetime.fromtimestamp(stamp).strftime("%Y-%m-%d %H:%M")
                self.data_status_label.setText(self.tr("industrial_data_ready", date=when))
            else:
                self.data_status_label.setText(self.tr("industrial_data_ready", date="—"))
        else:
            self.data_status_label.setText(self.tr("industrial_data_missing"))

    def _capture_sde_selection(self) -> dict[str, object]:
        try:
            type_id = int(self.item_combo.currentData() or self.config.get("industry_selected_product_type_id", 0) or 0)
        except (TypeError, ValueError):
            type_id = 0
        try:
            group_id = int(self.category_combo.currentData() or self.config.get("industry_selected_market_group_id", 0) or 0)
        except (TypeError, ValueError):
            group_id = 0
        return {
            "type_id": type_id,
            "group_id": group_id,
            "search": self.search_edit.text(),
            "quantity": int(self.quantity_spin.value()),
            "me": int(self.default_me_spin.value()),
            "te": int(self.default_te_spin.value()),
        }

    def _restore_sde_selection(self, snapshot: dict[str, object] | None) -> None:
        if not snapshot or not self.database.is_ready():
            return
        try:
            type_id = int(snapshot.get("type_id", 0) or 0)
        except (TypeError, ValueError):
            type_id = 0
        if type_id > 0:
            product = self.database.product(type_id)
            if product is not None and product.market_group_id is not None:
                index = self.category_combo.findData(int(product.market_group_id))
                if index >= 0:
                    self.category_combo.blockSignals(True)
                    self.category_combo.setCurrentIndex(index)
                    self.category_combo.blockSignals(False)
                    self._load_category_items()
            index = self.item_combo.findData(type_id)
            if index >= 0:
                self.item_combo.setCurrentIndex(index)
        # Preserve the visible filter text without allowing its textChanged
        # signal to rebuild the freshly restored exact type-id selection.
        search = str(snapshot.get("search", "") or "")
        self.search_edit.blockSignals(True)
        self.search_edit.setText(search)
        self.search_edit.blockSignals(False)
        try:
            self.quantity_spin.setValue(max(1, int(snapshot.get("quantity", self.quantity_spin.value()) or 1)))
            self.default_me_spin.setValue(min(10, max(0, int(snapshot.get("me", self.default_me_spin.value()) or 0))))
            self.default_te_spin.setValue(min(20, max(0, int(snapshot.get("te", self.default_te_spin.value()) or 0))))
        except (TypeError, ValueError):
            pass
        self._update_selected_item_label()

    def _calculate_requested(self, _checked: bool = False) -> None:
        if self.database.is_ready() and not self.background_tasks.is_active("industry_sde_refresh"):
            self.calculate_plan(show_progress=True)
            return
        snapshot = self._capture_sde_selection()
        snapshot["show_progress"] = True
        self._pending_sde_calculation = snapshot
        self._sde_selection_snapshot = dict(snapshot)
        if not self.background_tasks.is_active("industry_sde_refresh"):
            self.refresh_sde()

    def refresh_sde(self) -> None:
        if self.background_tasks.is_active("industry_sde_refresh"):
            return
        if self._sde_selection_snapshot is None:
            self._sde_selection_snapshot = self._capture_sde_selection()
        self.refresh_data_button.setEnabled(False)
        self._set_controls_enabled(False)
        self._update_data_status(self.tr("industrial_data_downloading"))

        def progress(value: str) -> None:
            self.background_tasks.post(self._download_progress, value)

        started = self.background_tasks.start(
            "industry_sde_refresh",
            lambda: refresh_industry_database(progress=progress),
            on_success=self._download_complete,
            on_error=self._download_failed,
            on_done=lambda: self.refresh_data_button.setEnabled(True),
        )
        if not started:
            self.refresh_data_button.setEnabled(True)
            self._set_controls_enabled(self.database.is_ready())

    def _download_progress(self, value: str) -> None:
        if value == "build":
            self._update_data_status(self.tr("industrial_data_building"))
            return
        parts = value.split(":")
        if len(parts) == 4 and parts[0] == "download":
            self._update_data_status(
                self.tr(
                    "industrial_data_downloading_progress",
                    current=parts[1],
                    total=parts[2],
                    table=parts[3],
                )
            )

    def _download_complete(self, _path: object) -> None:
        selection = self._sde_selection_snapshot
        pending = self._pending_sde_calculation
        self._sde_selection_snapshot = None
        self._pending_sde_calculation = None
        self.database = IndustryDatabase()
        self._set_controls_enabled(self.database.is_ready())
        self._update_data_status()
        self._load_catalog()
        self._restore_sde_selection(selection)
        if pending and self.database.is_ready():
            self._restore_sde_selection(pending)
            QTimer.singleShot(0, lambda: self.calculate_plan(show_progress=bool(pending.get("show_progress", True))))

    def _download_failed(self, error: str) -> None:
        self._sde_selection_snapshot = None
        self._pending_sde_calculation = None
        ready = self.database.is_ready()
        self._set_controls_enabled(ready)
        if ready:
            self._update_data_status(self.tr("industrial_data_refresh_failed_cached", error=error))
            self._load_catalog()
        else:
            self._update_data_status(self.tr("industrial_data_refresh_failed", error=error))

    def _load_catalog(self) -> None:
        if not self.database.is_ready():
            return
        remembered_group = int(self.config.get("industry_selected_market_group_id", 0) or 0)
        self.category_combo.blockSignals(True)
        self.category_combo.clear()
        groups = self.database.market_groups_with_products()
        selected_index = -1
        for index, (group_id, path, count) in enumerate(groups):
            self.category_combo.addItem(f"{path} ({count})", group_id)
            if group_id == remembered_group:
                selected_index = index
        self.category_combo.blockSignals(False)
        if self.category_combo.count() > 0:
            self.category_combo.setCurrentIndex(selected_index if selected_index >= 0 else 0)
            self._load_category_items()
        else:
            self.item_combo.clear()
            self.summary_label.setText(self.tr("industrial_no_products"))

    def _category_changed(self, _index: int) -> None:
        if self.search_edit.text().strip():
            return
        group_id = self.category_combo.currentData()
        if group_id is not None:
            self.config.set("industry_selected_market_group_id", int(group_id))
        self._load_category_items()

    def _load_category_items(self) -> None:
        group_id = self.category_combo.currentData()
        if group_id is None or not self.database.is_ready():
            return
        products = self.database.products_for_market_group(int(group_id))
        self._populate_items(products, remember=True)

    def _apply_search(self) -> None:
        text = self.search_edit.text().strip()
        if not self.database.is_ready():
            return
        if not text:
            self._load_category_items()
            return
        if len(text) < 2:
            self.item_combo.clear()
            self.item_combo.addItem(self.tr("industrial_search_more_chars"), None)
            return
        products = self.database.search_products(text, limit=80)
        self._populate_items(products, remember=False)
        if not products:
            self.summary_label.setText(self.tr("industrial_search_no_results", text=text))

    def _populate_items(self, products: list[object], *, remember: bool) -> None:
        remembered_type = int(self.config.get("industry_selected_product_type_id", 0) or 0)
        self.item_combo.blockSignals(True)
        self.item_combo.clear()
        self._current_products.clear()
        selected_index = -1
        for index, product in enumerate(products):
            type_id = int(product.type_id)
            self.item_combo.addItem(str(product.name), type_id)
            self.item_combo.setItemData(index, str(product.market_path), Qt.ItemDataRole.ToolTipRole)
            self._current_products[type_id] = str(product.name)
            if remember and type_id == remembered_type:
                selected_index = index
        self.item_combo.blockSignals(False)
        if self.item_combo.count() > 0:
            self.item_combo.setCurrentIndex(selected_index if selected_index >= 0 else 0)
            self._item_changed(self.item_combo.currentIndex())
        else:
            self._current_plan = None
            self._clear_results()

    def _item_changed(self, _index: int) -> None:
        type_id = self.item_combo.currentData()
        if type_id is None:
            self._update_selected_item_label()
            return
        self.config.set("industry_selected_product_type_id", int(type_id))
        self._mark_calculation_dirty()

    def _target_quantity_changed(self, value: int) -> None:
        # Quantity edits are deliberately cheap.  Large T2 chains used to be
        # rebuilt on every spin-box step, which could queue seconds of work.
        self.config.set("industry_target_quantity", max(1, int(value)), save=False)
        self._mark_calculation_dirty()

    def _default_me_changed(self, value: int) -> None:
        self.config.set("industry_default_me", int(value))
        self._mark_calculation_dirty()

    def _default_te_changed(self, value: int) -> None:
        self.config.set("industry_default_te", int(value))
        self._mark_calculation_dirty()

    def _mark_calculation_dirty(self) -> None:
        self.config.set("industry_target_quantity", int(self.quantity_spin.value()), save=False)
        self._update_selected_item_label()
        self.calculate_button.setProperty("attention", True)
        self.calculate_button.style().unpolish(self.calculate_button)
        self.calculate_button.style().polish(self.calculate_button)

    def _queue_calculation(self, _value: int | None = None) -> None:
        # State changes such as acquired items/assets should still refresh the
        # result, but are coalesced and executed by the background worker.
        self.config.set("industry_target_quantity", int(self.quantity_spin.value()), save=False)
        self._update_selected_item_label()
        self._calculate_timer.start()

    def _me_overrides(self) -> dict[int, int]:
        raw = self.config.get("industry_me_overrides", {})
        if not isinstance(raw, dict):
            return {}
        values: dict[int, int] = {}
        for key, value in raw.items():
            try:
                values[int(key)] = min(10, max(0, int(value)))
            except (TypeError, ValueError):
                continue
        return values

    def _te_overrides(self) -> dict[int, int]:
        raw = self.config.get("industry_te_overrides", {})
        if not isinstance(raw, dict):
            return {}
        values: dict[int, int] = {}
        for key, value in raw.items():
            try:
                values[int(key)] = min(20, max(0, int(value)))
            except (TypeError, ValueError):
                continue
        return values

    def _manual_acquired_type_ids(self, root_type_id: int, quantity: int) -> set[int]:
        raw = self.config.get("industry_acquired_items", {})
        if not isinstance(raw, dict):
            return set()
        prefix = f"{int(root_type_id)}:{int(quantity)}:"
        values: set[int] = set()
        for key, enabled in raw.items():
            if not enabled or not str(key).startswith(prefix):
                continue
            try:
                values.add(int(str(key)[len(prefix):]))
            except (TypeError, ValueError):
                continue
        return values

    def _set_calculation_busy(self, busy: bool, *, visible: bool = True) -> None:
        if visible:
            self.calculate_button.setEnabled(not busy and self.database.is_ready())
            self.item_combo.setEnabled(not busy and self.database.is_ready())
            self.quantity_spin.setEnabled(not busy and self.database.is_ready())
            self.default_me_spin.setEnabled(not busy and self.database.is_ready())
            self.default_te_spin.setEnabled(not busy and self.database.is_ready())
            self.result_tabs.setEnabled(not busy)
            if busy:
                for bar in (self.calculation_progress, self.selection_calculation_progress):
                    bar.setValue(2)
                    bar.show()
        elif not busy:
            self.calculate_button.setEnabled(self.database.is_ready())
            self.item_combo.setEnabled(self.database.is_ready())
            self.quantity_spin.setEnabled(self.database.is_ready())
            self.default_me_spin.setEnabled(self.database.is_ready())
            self.default_te_spin.setEnabled(self.database.is_ready())
            self.result_tabs.setEnabled(True)

    def _calculation_progress_update(self, generation: int, value: int) -> None:
        if generation != self._calculation_generation:
            return
        if not bool(getattr(self, "_active_calculation_visible", True)):
            return
        current = int(self.calculation_progress.value())
        new_value = max(current, min(95, max(2, int(value))))
        self.calculation_progress.setValue(new_value)
        self.selection_calculation_progress.setValue(new_value)

    def _calculation_complete(self, payload: object) -> None:
        if not isinstance(payload, tuple) or len(payload) != 2:
            return
        generation, plan = payload
        if int(generation) != self._calculation_generation or not isinstance(plan, ProductionPlan):
            return
        self._current_plan = plan
        self._render_plan(plan)
        self._last_plan_update_user_visible = bool(getattr(self, "_active_calculation_visible", True))
        self.planChanged.emit(plan)
        self._update_market_estimate(plan)
        if bool(getattr(self, "_active_calculation_visible", True)):
            self.calculation_progress.setValue(100)
            self.selection_calculation_progress.setValue(100)
        self.calculate_button.setProperty("attention", False)
        self.calculate_button.style().unpolish(self.calculate_button)
        self.calculate_button.style().polish(self.calculate_button)
        if bool(getattr(self, "_active_calculation_visible", True)):
            def hide_progress() -> None:
                if not self.background_tasks.is_active("industry_plan"):
                    self.calculation_progress.hide()
                    self.selection_calculation_progress.hide()
            QTimer.singleShot(650, hide_progress)

    def _calculation_failed(self, error: str) -> None:
        self.summary_label.setText(self.tr("industrial_calculation_failed", error=str(error)))

    def _calculation_done(self) -> None:
        visible = bool(getattr(self, "_active_calculation_visible", True))
        self._set_calculation_busy(False, visible=visible)
        if self._calculation_pending:
            self._calculation_pending = False
            pending_visible = bool(getattr(self, "_calculation_pending_visible", False))
            self._calculation_pending_visible = False
            QTimer.singleShot(20, lambda: self.calculate_plan(show_progress=pending_visible))

    def calculate_plan(self, _checked: bool = False, *, show_progress: bool = False) -> None:
        type_id = self.item_combo.currentData()
        if not self.database.is_ready():
            snapshot = self._capture_sde_selection()
            snapshot["show_progress"] = bool(show_progress)
            self._pending_sde_calculation = snapshot
            self._sde_selection_snapshot = dict(snapshot)
            if not self.background_tasks.is_active("industry_sde_refresh"):
                self.refresh_sde()
            return
        if type_id is None:
            try:
                remembered = int(self.config.get("industry_selected_product_type_id", 0) or 0)
            except (TypeError, ValueError):
                remembered = 0
            if remembered > 0:
                self._restore_sde_selection({"type_id": remembered})
                type_id = self.item_combo.currentData()
        if type_id is None:
            return
        if self.background_tasks.is_active("industry_plan"):
            self._calculation_pending = True
            self._calculation_pending_visible = bool(getattr(self, "_calculation_pending_visible", False) or show_progress)
            return

        quantity = int(self.quantity_spin.value())
        self.config.set("industry_target_quantity", quantity)
        root_type_id = int(type_id)
        me_overrides = self._me_overrides()
        te_overrides = self._te_overrides()
        default_me = int(self.default_me_spin.value())
        default_te = int(self.default_te_spin.value())
        # 1.0 Industrialist treats production stations as physical warehouses.
        # Snapshot every location before leaving the GUI thread so the worker can
        # decide what is local/remote without ever touching Qt widgets.
        inventory_snapshot = {
            int(location_id): {int(item_id): int(amount) for item_id, amount in values.items()}
            for location_id, values in self._inventory_by_location.items()
        }
        incoming_snapshot = {
            int(location_id): {int(item_id): int(amount) for item_id, amount in values.items()}
            for location_id, values in self._incoming_by_location.items()
        }
        global_inventory_location = int(self.inventory_location_combo.currentData() or 0)
        station_locations = {code: int(self._station_location_id(code)) for code in self.CONSTRUCTION_ORDER}
        if global_inventory_location > 0:
            scope_locations = {global_inventory_location} | {value for value in station_locations.values() if value > 0}
        else:
            scope_locations = set(inventory_snapshot) | set(incoming_snapshot)
        available = aggregate_all_locations({
            location_id: values for location_id, values in inventory_snapshot.items() if location_id in scope_locations
        })
        for location_id in scope_locations:
            for item_id, amount in incoming_snapshot.get(location_id, {}).items():
                available[item_id] = int(available.get(item_id, 0)) + int(amount)
        blueprints_snapshot = [dict(value) for value in self._character_blueprints]
        acquired = self._manual_acquired_type_ids(root_type_id, quantity)
        manufacturing_profile = copy.deepcopy(self._selected_station_profile("manufacturing"))
        reaction_profile = copy.deepcopy(self._selected_station_profile("reaction"))
        industry_level = int(self._skill_levels.get(self.INDUSTRY_SKILL_ID, 0))
        advanced_level = int(self._skill_levels.get(self.ADVANCED_INDUSTRY_SKILL_ID, 0))
        reactions_level = int(self._skill_levels.get(self.REACTIONS_SKILL_ID, 0))
        # Keep the exact stock/location snapshot used by this calculation.
        # Logistics must explain this plan, not a newer ESI refresh that may
        # finish while the worker is still calculating.
        self._last_plan_inventory_snapshot = copy.deepcopy(inventory_snapshot)
        self._last_plan_incoming_snapshot = copy.deepcopy(incoming_snapshot)
        self._last_plan_scope_locations = set(scope_locations)
        self._last_plan_station_locations = dict(station_locations)
        self._calculation_generation += 1
        generation = self._calculation_generation
        self._active_calculation_visible = bool(show_progress)
        self._set_calculation_busy(True, visible=show_progress)

        def work() -> tuple[int, ProductionPlan]:
            last_value = 2

            def report(processed: int, pending: int) -> None:
                nonlocal last_value
                total_hint = max(1, int(processed) + int(pending) + 1)
                value = min(92, max(last_value, int(8 + 82 * int(processed) / total_hint)))
                if value > last_value:
                    last_value = value
                    self.background_tasks.post(self._calculation_progress_update, generation, value)

            def activity_location(activity_id: int | None) -> int:
                return int(station_locations.get("reaction" if int(activity_id or 0) == REACTION_ACTIVITY_ID else "manufacturing", 0) or 0)

            def available_for(type_id: int, recipe, parent_ids: tuple[int, ...]) -> int:  # type: ignore[no-untyped-def]
                # In "Todos os locais" mode every owned copy can satisfy the
                # chain and Logistics tells the player what must be moved. With a
                # specific warehouse selected, only that warehouse plus the two
                # configured production locations are considered.
                relevant = set(scope_locations)
                if not relevant:
                    return 0
                total = 0
                for location_id in relevant:
                    total += int(inventory_snapshot.get(location_id, {}).get(int(type_id), 0) or 0)
                    total += int(incoming_snapshot.get(location_id, {}).get(int(type_id), 0) or 0)
                return total

            def blueprint_efficiency(type_id: int, recipe, required_runs: int):  # type: ignore[no-untyped-def]
                if int(getattr(recipe, "activity_id", 0) or 0) != MANUFACTURING_ACTIVITY_ID:
                    return None
                blueprint_type_id = int(getattr(recipe, "blueprint_type_id", 0) or 0)
                if blueprint_type_id <= 0:
                    return None
                preferred_location = activity_location(MANUFACTURING_ACTIVITY_ID)
                candidates: list[tuple[int, int, int, int, bool]] = []
                grouped_runs: dict[tuple[int, int, int], int] = {}
                for blueprint in blueprints_snapshot:
                    try:
                        if int(blueprint.get("type_id", 0) or 0) != blueprint_type_id:
                            continue
                        location_id = int(blueprint.get("location_id", 0) or 0)
                        me = min(10, max(0, int(blueprint.get("material_efficiency", 0) or 0)))
                        te = min(20, max(0, int(blueprint.get("time_efficiency", 0) or 0)))
                        runs = int(blueprint.get("runs", 0) or 0)
                        quantity_flag = int(blueprint.get("quantity", 0) or 0)
                    except (TypeError, ValueError):
                        continue
                    is_bpo = quantity_flag == -1 or runs == -1
                    if is_bpo:
                        candidates.append((1 if location_id == preferred_location else 0, me, te, 2_147_483_647, True))
                    elif runs > 0:
                        key = (location_id, me, te)
                        grouped_runs[key] = grouped_runs.get(key, 0) + runs
                for (location_id, me, te), runs in grouped_runs.items():
                    if runs >= max(1, int(required_runs)):
                        candidates.append((1 if location_id == preferred_location else 0, me, te, runs, False))
                if not candidates:
                    return None
                candidates.sort(key=lambda value: (value[0], value[1], value[2], value[4], value[3]), reverse=True)
                best = candidates[0]
                return int(best[1]), int(best[2])

            plan = self.database.build_plan(
                root_type_id,
                quantity,
                me_overrides=me_overrides,
                te_overrides=te_overrides,
                default_me=default_me,
                default_te=default_te,
                available_quantities=available,
                acquired_type_ids=acquired,
                manufacturing_time_reductions=(4.0 * industry_level, 3.0 * advanced_level),
                reaction_time_reductions=(4.0 * reactions_level,),
                manufacturing_material_reductions_for_product=lambda product: activity_reductions(
                    manufacturing_profile, "manufacturing_material", product
                ),
                manufacturing_time_reductions_for_product=lambda product: activity_reductions(
                    manufacturing_profile, "manufacturing_time", product
                ),
                reaction_material_reductions_for_product=lambda product: activity_reductions(
                    reaction_profile, "reaction_material", product
                ),
                reaction_time_reductions_for_product=lambda product: activity_reductions(
                    reaction_profile, "reaction_time", product
                ),
                available_quantity_resolver=available_for,
                blueprint_efficiency_resolver=blueprint_efficiency,
                progress=report,
            )
            return generation, plan

        started = self.background_tasks.start(
            "industry_plan",
            work,
            on_success=self._calculation_complete,
            on_error=self._calculation_failed,
            on_done=self._calculation_done,
        )
        if not started:
            self._calculation_pending = True
            self._calculation_pending_visible = bool(getattr(self, "_calculation_pending_visible", False) or show_progress)
            self._set_calculation_busy(False, visible=show_progress)

    def _market_cost_inputs(self, plan: ProductionPlan) -> dict[int, tuple[int, int]]:
        # Cost from zero is based on the leaf/base inputs of the current chain.
        # The second quantity is what is still missing after the selected stock
        # location and manual acquired flags are applied.
        values: dict[int, tuple[int, int]] = {}
        for row in plan.rows:
            if row.runs is not None:
                continue
            required = max(0, int(row.required_quantity))
            missing = max(0, int(row.build_quantity))
            if required <= 0 and missing <= 0:
                continue
            values[int(row.type_id)] = (required, missing)
        return values

    @staticmethod
    def _isk(value: float) -> str:
        amount = max(0.0, float(value))
        for divisor, suffix in ((1_000_000_000_000.0, "T"), (1_000_000_000.0, "B"), (1_000_000.0, "M"), (1_000.0, "K")):
            if amount >= divisor:
                return f"{amount / divisor:.2f} {suffix} ISK"
        return f"{amount:.0f} ISK"

    def _job_fee_signature(self, plan: ProductionPlan) -> tuple[object, ...]:
        values: list[object] = [int(plan.root_type_id), int(plan.target_quantity)]
        for code in self.CONSTRUCTION_ORDER:
            profile = self._selected_station_profile(code)
            values.extend((
                code,
                str(profile.get("id") or ""),
                int(profile.get("solar_system_id", 0) or 0),
                round(float(profile.get("facility_tax_pct", 0.0) or 0.0), 4),
                str(profile.get("structure_type") or ""),
            ))
        values.extend((int(row.type_id), int(row.runs or 0)) for row in plan.rows if row.runs is not None)
        return tuple(values)

    def _calculate_industry_job_fees(
        self,
        plan: ProductionPlan,
        adjusted_prices: dict[int, float],
        cost_indices: dict[int, dict[str, float]],
        manufacturing_profile: dict[str, object],
        reaction_profile: dict[str, object],
    ) -> tuple[float, bool, float, float]:
        """Estimate current EVE job installation fees from EIV + SCI + taxes.

        Formula: EIV * ((SCI * structure-cost multiplier) + facility tax +
        4% SCC surcharge). Alpha clone tax is deliberately not assumed.
        """
        total = 0.0
        manufacturing_total = 0.0
        reaction_total = 0.0
        complete = True
        for row in plan.rows:
            runs = int(row.runs or 0)
            if runs <= 0 or int(row.activity_id or 0) not in {MANUFACTURING_ACTIVITY_ID, REACTION_ACTIVITY_ID}:
                continue
            recipe = self.database.recipe_for_product(int(row.type_id))
            if recipe is None:
                complete = False
                continue
            eiv_per_run = 0.0
            for material_type_id, base_quantity in self.database.materials_for_recipe(recipe):
                adjusted = float(adjusted_prices.get(int(material_type_id), 0.0) or 0.0)
                if adjusted <= 0.0:
                    complete = False
                    continue
                eiv_per_run += adjusted * int(base_quantity)
            eiv = eiv_per_run * runs
            if eiv <= 0.0:
                complete = False
                continue
            profile = reaction_profile if int(row.activity_id or 0) == REACTION_ACTIVITY_ID else manufacturing_profile
            system_id = int(profile.get("solar_system_id", 0) or 0)
            activity_name = "reaction" if int(row.activity_id or 0) == REACTION_ACTIVITY_ID else "manufacturing"
            sci_values = cost_indices.get(system_id, {}) if system_id > 0 else {}
            sci = float(sci_values.get(activity_name, 0.0) or 0.0)
            if system_id <= 0 or activity_name not in sci_values:
                complete = False
            structure_cost_reduction_pct = (
                official_structure_bonus(profile, "manufacturing_cost_pct")
                if activity_name == "manufacturing"
                else 0.0
            )
            facility_tax_pct = float(profile.get("facility_tax_pct", 0.0) or 0.0)
            if str(profile.get("structure_type") or "").casefold() == "npc":
                facility_tax_pct = NPC_FACILITY_TAX_PCT
            fee_result = industry_job_installation_fee(
                eiv,
                sci,
                structure_cost_reduction_pct=structure_cost_reduction_pct,
                facility_tax_pct=facility_tax_pct,
            )
            fee = fee_result.total
            total += fee
            if activity_name == "reaction":
                reaction_total += fee
            else:
                manufacturing_total += fee
        return total, complete, manufacturing_total, reaction_total

    def _render_market_estimate(self, plan: ProductionPlan) -> None:
        costs = self._market_cost_inputs(plan)
        root_quote = self._jita_quotes.get(int(plan.root_type_id))
        if not self._jita_quotes:
            self.market_estimate_label.setText(self.tr("industrial_market_unavailable"))
            return
        base_cost = sum(
            float(self._jita_quotes[type_id].sell_price) * int(required)
            for type_id, (required, _missing) in costs.items()
            if type_id in self._jita_quotes and float(self._jita_quotes[type_id].sell_price) > 0
        )
        missing_cost = sum(
            float(self._jita_quotes[type_id].sell_price) * int(missing)
            for type_id, (_required, missing) in costs.items()
            if type_id in self._jita_quotes and float(self._jita_quotes[type_id].sell_price) > 0
        )
        sale_value = float(root_quote.sell_price) * int(plan.target_quantity) if root_quote is not None else 0.0
        job_fees = max(0.0, float(self._industry_job_fee_total))
        economic_cost = base_cost + job_fees
        cash_needed = missing_cost + job_fees
        margin = sale_value - economic_cost
        self.market_estimate_label.setText(self.tr(
            "industrial_market_summary",
            cost=self._isk(base_cost),
            cash=self._isk(cash_needed),
            jobs=self._isk(job_fees),
            sale=self._isk(sale_value),
            margin=self._isk(abs(margin)),
            sign="+" if margin >= 0 else "-",
        ))
        tooltip = self.tr("industrial_market_tooltip")
        if not self._industry_job_fee_complete:
            tooltip += "\n" + self.tr("industrial_market_job_fee_partial")
        self.market_estimate_label.setToolTip(tooltip)

    def _update_market_estimate(self, plan: ProductionPlan) -> None:
        costs = self._market_cost_inputs(plan)
        quote_signature = tuple(sorted({int(plan.root_type_id), *costs.keys()}))
        fee_signature = self._job_fee_signature(plan)
        self._jita_quote_signature = quote_signature
        self._industry_job_fee_signature = fee_signature
        now = time.monotonic()
        fresh_quotes = bool(quote_signature) and all(type_id in self._jita_quotes for type_id in quote_signature) and (now - self._jita_quotes_updated_at) < 300.0
        fresh_fee = bool(getattr(self, "_industry_job_fee_updated_at", 0.0)) and (now - float(getattr(self, "_industry_job_fee_updated_at", 0.0))) < 300.0 and getattr(self, "_industry_job_fee_rendered_signature", ()) == fee_signature
        if fresh_quotes and fresh_fee:
            self._render_market_estimate(plan)
            return
        self.market_estimate_label.setText(self.tr("industrial_market_loading"))
        if self.background_tasks.is_active("industry_jita_prices"):
            return

        manufacturing_profile = copy.deepcopy(self._selected_station_profile("manufacturing"))
        reaction_profile = copy.deepcopy(self._selected_station_profile("reaction"))
        plan_snapshot = plan

        def work() -> tuple[tuple[int, ...], tuple[object, ...], dict[int, JitaMarketQuote], float, bool, float, float]:
            quotes = fetch_jita_quotes(quote_signature)
            adjusted: dict[int, float] = {}
            indices: dict[int, dict[str, float]] = {}
            if self.esi_client is not None:
                try:
                    adjusted = self.esi_client.market_adjusted_prices()
                    indices = self.esi_client.industry_system_cost_indices()
                except Exception:
                    adjusted = {}
                    indices = {}
            fees, complete, manufacturing_fees, reaction_fees = self._calculate_industry_job_fees(
                plan_snapshot,
                adjusted,
                indices,
                manufacturing_profile,
                reaction_profile,
            )
            return quote_signature, fee_signature, quotes, fees, complete, manufacturing_fees, reaction_fees

        def complete(payload: object) -> None:
            if not isinstance(payload, tuple) or len(payload) != 7:
                return
            returned_quotes, returned_fees, quotes, fees, fee_complete, manufacturing_fees, reaction_fees = payload
            if not isinstance(quotes, dict):
                return
            self._jita_quotes.update({int(key): value for key, value in quotes.items() if isinstance(value, JitaMarketQuote)})
            self._jita_quotes_updated_at = time.monotonic()
            if tuple(returned_fees) == self._industry_job_fee_signature:
                self._industry_job_fee_total = max(0.0, float(fees or 0.0))
                self._industry_job_fee_complete = bool(fee_complete)
                self._industry_job_fee_updated_at = time.monotonic()
                self._industry_job_fee_rendered_signature = tuple(returned_fees)
                self._industry_job_fee_breakdown = (float(manufacturing_fees or 0.0), float(reaction_fees or 0.0))
            if tuple(returned_quotes) == self._jita_quote_signature and self._current_plan is not None:
                self._render_market_estimate(self._current_plan)
            elif self._current_plan is not None:
                QTimer.singleShot(0, lambda: self._update_market_estimate(self._current_plan) if self._current_plan is not None else None)

        def failed(_error: str) -> None:
            if self._current_plan is not None:
                self.market_estimate_label.setText(self.tr("industrial_market_unavailable"))

        self.background_tasks.start(
            "industry_jita_prices",
            work,
            on_success=complete,
            on_error=failed,
        )

    def _resource_group_text(self, code: str) -> str:
        return self.tr(
            {
                "mineral": "industrial_resource_asteroid",
                "moon": "industrial_resource_moon",
                "ice": "industrial_resource_ice",
                "gas": "industrial_resource_gas",
                "pi": "industrial_resource_pi",
                "exploration": "industrial_resource_exploration",
                "base": "industrial_resource_other",
            }.get(code, "industrial_resource_other")
        )

    def _construction_group_text(self, code: str) -> str:
        return self.tr(
            "industrial_construction_reactions" if code == "reaction" else "industrial_construction_manufacturing"
        )

    @staticmethod
    def _number(value: int | None) -> str:
        if value is None:
            return "—"
        return f"{int(value):,}".replace(",", ".")

    def _rows_for_resource(self, code: str) -> list[ProductionPlanRow]:
        if self._current_plan is None:
            return []
        return sorted(
            (row for row in self._current_plan.rows if row.runs is None and row.process_code == code),
            key=lambda row: row.name.casefold(),
        )

    def _rows_for_construction(self, code: str) -> list[ProductionPlanRow]:
        if self._current_plan is None:
            return []
        return sorted(
            (row for row in self._current_plan.rows if row.runs is not None and row.process_code == code),
            key=lambda row: (row.depth, row.name.casefold()),
        )

    def _clear_results(self) -> None:
        self._refreshing_table = True
        try:
            for box, table, _button in self.resource_groups.values():
                table.setRowCount(0)
                box.setVisible(False)
            for box, table, _button, _station in self.construction_groups.values():
                table.setRowCount(0)
                box.setVisible(False)
        finally:
            self._refreshing_table = False
        self._last_logistics_rows = []
        if hasattr(self, "logistics_table"):
            self.logistics_table.setRowCount(0)
        if hasattr(self, "logistics_summary_label"):
            self.logistics_summary_label.setText(self.tr("industrial_logistics_empty"))
        self._set_copy_enabled(False)
        self.market_estimate_label.setText(self.tr("industrial_market_waiting"))
        for button in self.resource_clear_buttons.values():
            button.setEnabled(False)
        for button in self.construction_clear_buttons.values():
            button.setEnabled(False)

    def _render_logistics(self, plan: ProductionPlan) -> None:
        """Explain which already-owned/planned materials must move between sites.

        This allocator intentionally works from the exact inventory/job snapshot
        used by build_plan(). It never invents hauling for materials that still
        need to be bought or mined.
        """
        row_by_type = {int(row.type_id): row for row in plan.rows}
        stock = {
            int(location_id): {int(type_id): max(0, int(quantity)) for type_id, quantity in values.items()}
            for location_id, values in self._last_plan_inventory_snapshot.items()
            if int(location_id) in self._last_plan_scope_locations
        }
        incoming = {
            int(location_id): {int(type_id): max(0, int(quantity)) for type_id, quantity in values.items()}
            for location_id, values in self._last_plan_incoming_snapshot.items()
            if int(location_id) in self._last_plan_scope_locations
        }
        planned: dict[tuple[int, int], int] = {}
        for row in plan.rows:
            if row.runs is None or int(row.produced_quantity) <= 0:
                continue
            code = "reaction" if int(row.activity_id or 0) == REACTION_ACTIVITY_ID else "manufacturing"
            location_id = int(self._last_plan_station_locations.get(code, 0) or 0)
            if location_id > 0:
                planned[(location_id, int(row.type_id))] = max(0, int(row.produced_quantity))

        transfers: dict[tuple[int, int, int, str], int] = {}

        def consume(pool: dict[int, dict[int, int]], location_id: int, type_id: int, quantity: int) -> int:
            if quantity <= 0 or location_id <= 0:
                return 0
            available = max(0, int(pool.get(location_id, {}).get(type_id, 0) or 0))
            used = min(available, quantity)
            if used:
                pool.setdefault(location_id, {})[type_id] = available - used
            return used

        def add_transfer(type_id: int, quantity: int, source: int, target: int, source_kind: str) -> None:
            if quantity <= 0 or source <= 0 or target <= 0 or source == target:
                return
            key = (int(type_id), int(source), int(target), str(source_kind))
            transfers[key] = transfers.get(key, 0) + int(quantity)

        def remote_locations(type_id: int, target: int, pool: dict[int, dict[int, int]]) -> list[int]:
            return sorted(
                (
                    location_id for location_id in self._last_plan_scope_locations
                    if location_id != target and int(pool.get(location_id, {}).get(type_id, 0) or 0) > 0
                ),
                key=lambda location_id: self._location_name(location_id).casefold(),
            )

        # Process parents from deepest construction stage toward the final item.
        # This makes each stage reserve the inputs it actually consumes before a
        # later edge can reuse the same stock on paper.
        edges = sorted(
            plan.edges,
            key=lambda edge: int(row_by_type.get(int(edge.parent_type_id)).depth if row_by_type.get(int(edge.parent_type_id)) else 0),
            reverse=True,
        )
        for edge in edges:
            parent = row_by_type.get(int(edge.parent_type_id))
            if parent is None or parent.runs is None or int(parent.runs) <= 0:
                continue
            parent_code = "reaction" if int(parent.activity_id or 0) == REACTION_ACTIVITY_ID else "manufacturing"
            target = int(self._last_plan_station_locations.get(parent_code, 0) or 0)
            if target <= 0:
                continue
            type_id = int(edge.material_type_id)
            need = max(0, int(edge.quantity))
            if need <= 0:
                continue

            # 1) Inventory and active-job output already at the consuming site.
            need -= consume(stock, target, type_id, need)
            need -= consume(incoming, target, type_id, need)

            # 2) Remote owned inventory and remote active-job output.
            for source in remote_locations(type_id, target, stock):
                if need <= 0:
                    break
                used = consume(stock, source, type_id, need)
                add_transfer(type_id, used, source, target, self.tr("industrial_logistics_source_stock"))
                need -= used
            for source in remote_locations(type_id, target, incoming):
                if need <= 0:
                    break
                used = consume(incoming, source, type_id, need)
                add_transfer(type_id, used, source, target, self.tr("industrial_logistics_source_job"))
                need -= used

            # 3) Output PEARL plans to manufacture/react at another production site.
            if need > 0:
                child = row_by_type.get(type_id)
                if child is not None and child.runs is not None and int(child.runs) > 0:
                    child_code = "reaction" if int(child.activity_id or 0) == REACTION_ACTIVITY_ID else "manufacturing"
                    source = int(self._last_plan_station_locations.get(child_code, 0) or 0)
                    key = (source, type_id)
                    available = max(0, int(planned.get(key, 0) or 0))
                    used = min(available, need)
                    if used:
                        planned[key] = available - used
                        add_transfer(type_id, used, source, target, self.tr("industrial_logistics_source_planned"))
                        need -= used

        rows: list[tuple[str, int, str, str, str, float]] = []
        for (type_id, source, target, source_kind), quantity in transfers.items():
            product = self.database.product(type_id)
            name = product.name if product is not None else str(type_id)
            volume = max(0.0, float(self.database.type_volume(type_id))) * int(quantity)
            rows.append((name, int(quantity), self._location_name(source), self._location_name(target), source_kind, volume))
        rows.sort(key=lambda value: (value[3].casefold(), value[2].casefold(), value[0].casefold(), value[4].casefold()))
        self._last_logistics_rows = rows
        self.logistics_table.setRowCount(len(rows))
        total_volume = 0.0
        for row_index, values in enumerate(rows):
            total_volume += float(values[5])
            display = (
                values[0],
                self._number(values[1]),
                values[2],
                values[3],
                values[4],
                f"{float(values[5]):,.2f} m³".replace(",", "X").replace(".", ",").replace("X", "."),
            )
            for column, text in enumerate(display):
                item = QTableWidgetItem(str(text))
                item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                if column in {1, 5}:
                    item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                else:
                    item.setToolTip(str(text))
                self.logistics_table.setItem(row_index, column, item)
        if rows:
            self.logistics_summary_label.setText(self.tr(
                "industrial_logistics_summary",
                transfers=len(rows),
                volume=f"{total_volume:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."),
            ))
        else:
            self.logistics_summary_label.setText(self.tr("industrial_logistics_empty"))
        self.copy_logistics_button.setEnabled(bool(rows))

    def _copy_logistics(self) -> None:
        if not self._last_logistics_rows:
            return
        lines = ["\t".join((
            self.tr("industrial_logistics_item"),
            self.tr("industrial_logistics_quantity"),
            self.tr("industrial_logistics_from"),
            self.tr("industrial_logistics_to"),
            self.tr("industrial_logistics_source"),
            self.tr("industrial_logistics_volume"),
        ))]
        for name, quantity, source, target, source_kind, volume in self._last_logistics_rows:
            lines.append(f"{name}\t{int(quantity)}\t{source}\t{target}\t{source_kind}\t{float(volume):.2f}")
        self._copy_to_clipboard("\n".join(lines))

    def _render_plan(self, plan: ProductionPlan) -> None:
        self._refreshing_table = True
        try:
            max_depth = max((int(row.depth) for row in plan.rows), default=0)
            leaf_count = sum(1 for row in plan.rows if row.runs is None)
            construction_count = sum(1 for row in plan.rows if row.runs is not None)

            for code in self.RESOURCE_ORDER:
                box, table, copy_button = self.resource_groups[code]
                rows = self._rows_for_resource(code)
                table.setRowCount(len(rows))
                for row_index, row in enumerate(rows):
                    owned = int(row.available_quantity)
                    satisfied = int(row.build_quantity) <= 0
                    partial = not satisfied and owned is not None and owned > 0
                    table.setCellWidget(
                        row_index,
                        self.RESOURCE_ACQUIRED_COLUMN,
                        self._make_acquired_button(row.type_id, satisfied=satisfied),
                    )
                    values = (
                        row.name,
                        self._number(row.required_quantity),
                        self._number(owned),
                        self._number(row.build_quantity),
                    )
                    for column, text in enumerate(values, start=1):
                        item = QTableWidgetItem(text)
                        item.setData(self.TYPE_ROLE, row.type_id)
                        item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                        if column == 1:
                            item.setToolTip(row.name)
                        else:
                            item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                        table.setItem(row_index, column, item)
                    self._highlight_row(table, row_index, satisfied=satisfied, partial=partial)
                box.setVisible(bool(rows))
                copy_button.setEnabled(bool(rows))
                self.resource_clear_buttons[code].setEnabled(any(self._is_manually_acquired(row.type_id) for row in rows))

            for code in self.CONSTRUCTION_ORDER:
                box, table, copy_button, _station_combo = self.construction_groups[code]
                rows = self._rows_for_construction(code)
                table.setRowCount(len(rows))
                for row_index, row in enumerate(rows):
                    owned = int(row.available_quantity)
                    satisfied = int(row.build_quantity) <= 0
                    partial = not satisfied and owned is not None and owned > 0
                    table.setCellWidget(
                        row_index,
                        self.CONSTRUCTION_ACQUIRED_COLUMN,
                        self._make_acquired_button(row.type_id, satisfied=satisfied),
                    )
                    used_by = ", ".join(row.parents) if row.parents else self.tr("industrial_final_product")
                    me_te = "—"
                    if row.material_efficiency is not None or row.time_efficiency is not None:
                        me_te = f"{int(row.material_efficiency or 0)}/{int(row.time_efficiency or 0)}"
                    values = [
                        str(row.depth),
                        row.name,
                        used_by,
                        self._number(row.required_quantity),
                        self._number(row.runs),
                        self._number(row.output_per_run),
                        self._number(row.produced_quantity),
                        self._number(row.surplus_quantity),
                        me_te,
                        self._duration(row.effective_time_seconds),
                        self._number(owned),
                        self._number(row.build_quantity),
                    ]
                    for column, text in enumerate(values, start=1):
                        item = QTableWidgetItem(text)
                        item.setData(self.TYPE_ROLE, row.type_id)
                        item.setData(self.ACTIVITY_ROLE, row.activity_id)
                        item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                        if column == self.CONSTRUCTION_USED_BY_COLUMN:
                            item.setToolTip(used_by)
                        elif column == 2:
                            item.setToolTip(row.name)
                        elif column == self.CONSTRUCTION_ME_TE_COLUMN:
                            if row.activity_id == MANUFACTURING_ACTIVITY_ID:
                                item.setToolTip(self.tr("industrial_me_te_edit_tooltip"))
                            else:
                                item.setToolTip(self.tr("industrial_me_te_reaction_tooltip"))
                        if column in {1, 4, 5, 6, 7, 8, 9, 10, 11, 12}:
                            item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                        table.setItem(row_index, column, item)
                    self._highlight_row(table, row_index, satisfied=satisfied, partial=partial)
                box.setVisible(bool(rows))
                copy_button.setEnabled(bool(rows))
                self.construction_clear_buttons[code].setEnabled(any(self._is_manually_acquired(row.type_id) for row in rows))

            self.summary_label.setText(
                self.tr(
                    "industrial_plan_summary_grouped",
                    resources=leaf_count,
                    construction=construction_count,
                    levels=max_depth + 1,
                )
            )
            self._render_logistics(plan)
            self._set_copy_enabled(bool(plan.rows))
            for code, (_box, _table, button) in self.resource_groups.items():
                button.setEnabled(bool(self._rows_for_resource(code)))
            for code, (_box, _table, button, _station) in self.construction_groups.items():
                button.setEnabled(bool(self._rows_for_construction(code)))
        finally:
            self._refreshing_table = False

    def _construction_cell_double_clicked(self, code: str, row_index: int, column: int) -> None:
        if column != self.CONSTRUCTION_ME_TE_COLUMN:
            return
        entry = self.construction_groups.get(str(code))
        if entry is None:
            return
        table = entry[1]
        item = table.item(int(row_index), int(column))
        if item is None or int(item.data(self.ACTIVITY_ROLE) or 0) != MANUFACTURING_ACTIVITY_ID:
            return
        type_id = int(item.data(self.TYPE_ROLE) or 0)
        if type_id <= 0:
            return
        plan_row = next((value for value in self._rows_for_construction(code) if value.type_id == type_id), None)
        if plan_row is None:
            return
        dialog = QDialog(self)
        dialog.setWindowTitle(self.tr("industrial_me_te_dialog_title", item=plan_row.name))
        dialog.setModal(False)
        dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, True)
        layout = QGridLayout(dialog)
        me_spin = QSpinBox()
        me_spin.setRange(0, 10)
        me_spin.setValue(int(plan_row.material_efficiency or 0))
        te_spin = QSpinBox()
        te_spin.setRange(0, 20)
        te_spin.setValue(int(plan_row.time_efficiency or 0))
        layout.addWidget(QLabel(self.tr("industrial_me_label")), 0, 0)
        layout.addWidget(me_spin, 0, 1)
        layout.addWidget(QLabel(self.tr("industrial_te_label")), 1, 0)
        layout.addWidget(te_spin, 1, 1)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)

        def save_efficiency() -> None:
            for config_key, value in (("industry_me_overrides", me_spin.value()), ("industry_te_overrides", te_spin.value())):
                raw = self.config.get(config_key, {})
                overrides = dict(raw) if isinstance(raw, dict) else {}
                overrides[str(type_id)] = int(value)
                self.config.set(config_key, overrides, save=False)
            self.config.save()
            self._queue_calculation()
            dialog.accept()

        buttons.accepted.connect(save_efficiency)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons, 2, 0, 1, 2)
        dialog.show()
        dialog.raise_()

    def _resource_copy_text(self, codes: Iterable[str]) -> str:
        lines: list[str] = []
        for code in codes:
            for row in self._rows_for_resource(code):
                if row.build_quantity > 0:
                    lines.append(f"{row.name}\t{int(row.build_quantity)}")
        return "\n".join(lines)

    def _construction_copy_text(self, codes: Iterable[str]) -> str:
        lines: list[str] = []
        for code in codes:
            for row in self._rows_for_construction(code):
                if int(row.build_quantity) > 0:
                    lines.append(f"{row.name}\t{int(row.build_quantity)}")
        return "\n".join(lines)

    @staticmethod
    def _copy_to_clipboard(text: str) -> None:
        if text:
            QApplication.clipboard().setText(text)

    def _copy_all_base_resources(self) -> None:
        self._copy_to_clipboard(self._resource_copy_text(self.RESOURCE_ORDER))

    def _copy_full_production_chain(self) -> None:
        parts = [
            self._resource_copy_text(self.RESOURCE_ORDER),
            self._construction_copy_text(self.CONSTRUCTION_ORDER),
        ]
        self._copy_to_clipboard("\n".join(part for part in parts if part))

    def _copy_resource_category(self, code: str) -> None:
        self._copy_to_clipboard(self._resource_copy_text((code,)))

    def _copy_construction_category(self, code: str) -> None:
        self._copy_to_clipboard(self._construction_copy_text((code,)))
