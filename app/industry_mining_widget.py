from __future__ import annotations

import math
from typing import Callable

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QApplication,
    QAbstractItemView,
    QDialog,
    QDialogButtonBox,
    QFrame,
    QGroupBox,
    QGridLayout,
    QHeaderView,
    QLabel,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from .config import ConfigStore
from .industry_data import ProductionPlan, ReprocessingSource
from .industry_mining_logic import (
    AUTO_AVOID_FAMILIES,
    MiningPlan,
    MiningPlanRow,
    build_mining_plan,
    classify_source,
    effective_outputs,
    gas_decompression_efficiency,
    processing_skill_name,
    reprocessing_yield,
    source_availability,
    spaces_for_source,
    variants_by_family,
)
from .industry_profiles import reprocessing_parameters
from .industry_widget import IndustryProductionWidget, NoWheelComboBox


class IndustryMiningWidget(QWidget):
    """Convert Production's missing refined materials into sane raw mining targets."""

    RESOURCE_ORDER = ("asteroid", "moon", "ice", "gas")
    COLUMNS = (
        "industrial_mining_col_item",
        "industrial_mining_col_stock",
        "industrial_mining_col_stock_used",
        "industrial_mining_col_to_mine",
        "industrial_mining_col_batches",
        "industrial_mining_col_yield",
        "industrial_mining_col_outputs",
    )
    SPACE_CODES = ("all", "high", "low", "null", "wormhole", "pochven")

    def __init__(
        self,
        config: ConfigStore,
        tr: Callable[..., str],
        production: IndustryProductionWidget,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.config = config
        self.tr = tr
        self.production = production
        self.background_tasks = production.background_tasks
        self._plan: MiningPlan | None = None
        self._material_names: dict[int, str] = {}
        self._family_variants: dict[str, tuple[ReprocessingSource, ...]] = {}
        self._source_yields: dict[int, float] = {}
        self._mining_product_cache: dict[int, tuple[str, str]] = {}
        self._storage_buttons: dict[str, QPushButton] = {}
        self._refresh_pending = False
        self._generation = 0

        root = QVBoxLayout(self)
        root.setContentsMargins(8, 8, 8, 8)
        root.setSpacing(6)

        top = QGroupBox(self)
        top_layout = QGridLayout(top)
        top_layout.setContentsMargins(7, 6, 7, 6)
        top_layout.setHorizontalSpacing(7)
        top_layout.setVerticalSpacing(5)
        self.settings_button = QPushButton()
        self.settings_button.clicked.connect(self.production.open_settings)
        top_layout.addWidget(self.settings_button, 0, 0)
        self.selected_item_label = QLabel()
        self.selected_item_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        top_layout.addWidget(self.selected_item_label, 0, 1, 1, 3)
        self.copy_button = QPushButton()
        self.copy_button.clicked.connect(self._copy_plan)
        top_layout.addWidget(self.copy_button, 0, 4)

        self.space_label = QLabel()
        top_layout.addWidget(self.space_label, 1, 0)
        self.space_combo = NoWheelComboBox()
        self.space_combo.setMinimumWidth(330)
        self.space_combo.setMinimumContentsLength(22)
        self.space_combo.setSizePolicy(QSizePolicy.Policy.MinimumExpanding, QSizePolicy.Policy.Fixed)
        self.space_combo.currentIndexChanged.connect(self._space_changed)
        top_layout.addWidget(self.space_combo, 1, 1)

        self.reprocessing_station_label = QLabel()
        top_layout.addWidget(self.reprocessing_station_label, 1, 2)
        self.reprocessing_station_combo = NoWheelComboBox()
        self.reprocessing_station_combo.setMinimumWidth(380)
        self.reprocessing_station_combo.setMinimumContentsLength(28)
        self.reprocessing_station_combo.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.reprocessing_station_combo.currentIndexChanged.connect(self._station_changed)
        top_layout.addWidget(self.reprocessing_station_combo, 1, 3, 1, 2)
        top_layout.setColumnStretch(1, 2)
        top_layout.setColumnStretch(3, 3)
        root.addWidget(top)

        self.storage_group = QGroupBox(self)
        storage_layout = QGridLayout(self.storage_group)
        storage_layout.setContentsMargins(7, 6, 7, 6)
        storage_layout.setHorizontalSpacing(7)
        storage_layout.setVerticalSpacing(5)
        self.storage_hint_label = QLabel()
        self.storage_hint_label.setWordWrap(True)
        storage_layout.addWidget(self.storage_hint_label, 0, 0, 1, 4)
        for column, code in enumerate(self.RESOURCE_ORDER):
            button = QPushButton()
            button.clicked.connect(lambda _checked=False, kind=code: self._open_storage_locations(kind))
            storage_layout.addWidget(button, 1, column)
            self._storage_buttons[code] = button
        root.addWidget(self.storage_group)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setTextVisible(True)
        self.progress_bar.hide()
        root.addWidget(self.progress_bar)

        self.status_label = QLabel()
        self.status_label.setWordWrap(True)
        root.addWidget(self.status_label)

        self.tabs = QTabWidget(self)
        root.addWidget(self.tabs, 1)

        plan_page = QWidget()
        plan_root = QVBoxLayout(plan_page)
        plan_root.setContentsMargins(0, 0, 0, 0)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        content = QWidget()
        self.content_layout = QVBoxLayout(content)
        self.content_layout.setContentsMargins(0, 0, 0, 0)
        self.content_layout.setSpacing(6)
        self.groups: dict[str, tuple[QGroupBox, QTableWidget]] = {}
        for code in self.RESOURCE_ORDER:
            box = QGroupBox()
            box_layout = QVBoxLayout(box)
            box_layout.setContentsMargins(7, 7, 7, 7)
            table = QTableWidget(0, len(self.COLUMNS))
            table.verticalHeader().setVisible(False)
            table.setAlternatingRowColors(False)
            table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
            table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
            table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
            table.setMinimumHeight(460)
            table.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.MinimumExpanding)
            table.cellDoubleClicked.connect(lambda row, column, kind=code: self._mining_cell_double_clicked(kind, row, column))
            box_layout.addWidget(table)
            self.content_layout.addWidget(box)
            self.groups[code] = (box, table)
        self.content_layout.addStretch(1)
        scroll.setWidget(content)
        plan_root.addWidget(scroll, 1)
        self.tabs.addTab(plan_page, "")
        self.plan_page = plan_page

        source_page = QWidget()
        source_root = QVBoxLayout(source_page)
        source_root.setContentsMargins(6, 6, 6, 6)
        self.acquisition_table = QTableWidget(0, 4)
        self.acquisition_table.verticalHeader().setVisible(False)
        self.acquisition_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.acquisition_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.acquisition_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Interactive)
        self.acquisition_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Interactive)
        self.acquisition_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.acquisition_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        source_root.addWidget(self.acquisition_table, 1)
        self.tabs.addTab(source_page, "")
        self.source_page = source_page

        self.production.planChanged.connect(self._production_plan_changed)
        # Automatic ESI/asset refreshes recalculate silently. Visible progress is
        # reserved for explicit user actions so periodic refresh cannot make the
        # Industrial Works layout jump.
        self.production.inventoryChanged.connect(self._background_inventory_changed)
        self.production.stationProfilesChanged.connect(self._profiles_changed)
        self._refresh_profiles()
        self.retranslate_ui()
        self.refresh_from_production()

    def retranslate_ui(self) -> None:
        self.settings_button.setText("⚙ " + self.tr("industrial_settings_button"))
        self.space_label.setText(self.tr("industrial_mining_space"))
        remembered_space = str(self.config.get("industry_mining_space", "all") or "all")
        self.space_combo.blockSignals(True)
        self.space_combo.clear()
        selected = 0
        for code in self.SPACE_CODES:
            self.space_combo.addItem(self.tr(f"industrial_mining_space_{code}"), code)
            if code == remembered_space:
                selected = self.space_combo.count() - 1
        self.space_combo.setCurrentIndex(selected)
        self.space_combo.blockSignals(False)
        self.reprocessing_station_label.setText(self.tr("industrial_mining_reprocessing_station"))
        self.copy_button.setText(self.tr("industrial_mining_copy"))
        self.storage_group.setTitle(self.tr("industrial_mining_storage_group"))
        self.storage_hint_label.setText(self.tr("industrial_mining_storage_hint"))
        self._refresh_storage_buttons()
        self.tabs.setTabText(self.tabs.indexOf(self.plan_page), self.tr("industrial_mining_plan_tab"))
        self.tabs.setTabText(self.tabs.indexOf(self.source_page), self.tr("industrial_mining_acquisition_tab"))
        self.acquisition_table.setHorizontalHeaderLabels([
            self.tr("industrial_mining_acq_material"),
            self.tr("industrial_mining_acq_missing"),
            self.tr("industrial_mining_acq_source"),
            self.tr("industrial_mining_acq_note"),
        ])
        labels = {
            "asteroid": "industrial_mining_asteroid",
            "moon": "industrial_mining_moon",
            "ice": "industrial_mining_ice",
            "gas": "industrial_mining_gas",
        }
        first_headers = {
            "asteroid": "industrial_mining_col_asteroid",
            "moon": "industrial_mining_col_moon",
            "ice": "industrial_mining_col_ice",
            "gas": "industrial_mining_col_gas",
        }
        for code, (box, table) in self.groups.items():
            box.setTitle(self.tr(labels[code]))
            keys = list(self.COLUMNS)
            keys[0] = first_headers[code]
            if code == "gas":
                keys[6] = "industrial_mining_col_gas_output"
            table.setHorizontalHeaderLabels([self.tr(key) for key in keys])
            header = table.horizontalHeader()
            for column in range(len(self.COLUMNS)):
                header.setSectionResizeMode(column, QHeaderView.ResizeMode.Interactive)
            table.setColumnWidth(0, 225)
            table.setColumnWidth(1, 100)
            table.setColumnWidth(2, 105)
            table.setColumnWidth(3, 115)
            table.setColumnWidth(4, 80)
            table.setColumnWidth(5, 82)
            table.setColumnWidth(6, 360)
        self._refresh_profiles()
        self._render()

    def _refresh_profiles(self) -> None:
        profiles = self.production.station_profiles()
        remembered = str(self.config.get("industry_station_profile_reprocessing", "tatara-t1") or "tatara-t1")
        self.reprocessing_station_combo.blockSignals(True)
        self.reprocessing_station_combo.clear()
        selected = 0
        for profile in profiles:
            profile_id = str(profile.get("id") or "")
            self.reprocessing_station_combo.addItem(str(profile.get("name") or profile_id), profile_id)
            if profile_id == remembered:
                selected = self.reprocessing_station_combo.count() - 1
        self.reprocessing_station_combo.setCurrentIndex(selected)
        self.reprocessing_station_combo.blockSignals(False)
        if self.reprocessing_station_combo.count() > 0:
            self.config.set("industry_station_profile_reprocessing", str(self.reprocessing_station_combo.currentData() or ""))

    @staticmethod
    def _storage_key(kind: str) -> str:
        return f"industry_mining_storage_locations_{str(kind)}"

    def _selected_storage_locations(self, kind: str) -> tuple[int, ...]:
        raw = self.config.get(self._storage_key(kind), [])
        if not isinstance(raw, list):
            return ()
        values: list[int] = []
        for value in raw:
            try:
                location_id = int(value or 0)
            except (TypeError, ValueError):
                continue
            if location_id > 0 and location_id not in values:
                values.append(location_id)
        return tuple(values)

    def _refresh_storage_buttons(self) -> None:
        labels = {
            "asteroid": "industrial_mining_storage_asteroid",
            "moon": "industrial_mining_storage_moon",
            "ice": "industrial_mining_storage_ice",
            "gas": "industrial_mining_storage_gas",
        }
        names = self.production.inventory_location_names()
        for kind, button in self._storage_buttons.items():
            selected = self._selected_storage_locations(kind)
            if selected:
                button.setText(self.tr(labels[kind], count=len(selected)))
                button.setToolTip("\n".join(names.get(location_id, str(location_id)) for location_id in selected))
            else:
                button.setText(self.tr("industrial_mining_storage_auto", category=self.tr(f"industrial_mining_{kind}")))
                button.setToolTip(self.tr("industrial_mining_storage_auto_tooltip"))

    def _mining_product_catalog(self) -> dict[int, tuple[str, str]]:
        if self._mining_product_cache or not self.production.database.is_ready():
            return self._mining_product_cache
        catalog: dict[int, tuple[str, str]] = {}
        for product in self.production.database.mining_products():
            pseudo = ReprocessingSource(
                type_id=int(product.type_id), name=str(product.name),
                group_name=str(product.group_name), category_name=str(product.category_name),
                market_path=str(product.market_path), portion_size=1, volume=0.0, outputs=(),
            )
            kind = classify_source(pseudo)
            if kind:
                catalog[int(product.type_id)] = (kind, str(product.name))
        self._mining_product_cache = catalog
        return catalog

    def _gas_asset_catalog(self) -> dict[int, str]:
        result: dict[int, str] = {}
        plan = self.production.current_plan()
        requirements, kinds = self._requirements(plan)
        for type_id, kind in kinds.items():
            if kind != "gas":
                continue
            product = self.production.database.product(int(type_id))
            name = str(product.name if product is not None else type_id)
            result[int(type_id)] = name
            compressed = self.production.database.type_id_by_name(f"Compressed {name}")
            if compressed:
                result[int(compressed)] = f"Compressed {name}"
        return result

    def _location_category_summary(self, kind: str, quantities: dict[int, int]) -> tuple[int, str]:
        items: list[tuple[str, int]] = []
        if kind == "gas":
            catalog = {type_id: ("gas", name) for type_id, name in self._gas_asset_catalog().items()}
        else:
            catalog = self._mining_product_catalog()
        total = 0
        for type_id, quantity in quantities.items():
            entry = catalog.get(int(type_id))
            if entry is None or entry[0] != kind or int(quantity) <= 0:
                continue
            total += int(quantity)
            items.append((entry[1], int(quantity)))
        items.sort(key=lambda item: item[0].casefold())
        summary = "; ".join(f"{name}: {self._number(quantity)}" for name, quantity in items[:8])
        if len(items) > 8:
            summary += self.tr("industrial_mining_storage_more", count=len(items) - 8)
        return total, summary

    def _open_storage_locations(self, kind: str) -> None:
        inventory = self.production.inventory_by_location()
        names = self.production.inventory_location_names()
        dialog = QDialog(self)
        dialog.setModal(False)
        dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, True)
        dialog.setWindowTitle(self.tr("industrial_mining_storage_title", category=self.tr(f"industrial_mining_{kind}")))
        dialog.resize(900, 560)
        layout = QVBoxLayout(dialog)
        hint = QLabel(self.tr("industrial_mining_storage_dialog_hint"))
        hint.setWordWrap(True)
        layout.addWidget(hint)
        selected = set(self._selected_storage_locations(kind))
        # Show every physical Industrialist location we know about, not only
        # locations that currently contain assets.  Asset-bearing locations are
        # still sorted first below, which makes the useful mining depots obvious
        # while retaining zero-stock configured stations as valid choices.
        available_ids = set(int(value) for value in inventory)
        for profile in self.production.station_profiles():
            try:
                location_id = int(profile.get("location_id", 0) or 0)
            except (TypeError, ValueError):
                location_id = 0
            if location_id <= 0:
                continue
            available_ids.add(location_id)
            profile_name = str(profile.get("name", "") or "").strip()
            if profile_name:
                names.setdefault(location_id, profile_name)
        rows: list[tuple[int, str, int, str]] = []
        for location_id in available_ids:
            quantities = inventory.get(int(location_id), {})
            total, summary = self._location_category_summary(kind, quantities)
            rows.append((int(location_id), names.get(int(location_id), str(location_id)), total, summary))
        rows.sort(key=lambda row: (0 if row[2] > 0 else 1, row[1].casefold()))
        table = QTableWidget(len(rows), 3)
        table.verticalHeader().setVisible(False)
        table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        table.setHorizontalHeaderLabels([
            self.tr("industrial_mining_storage_use"),
            self.tr("industrial_mining_storage_location"),
            self.tr("industrial_mining_storage_detected"),
        ])
        table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Interactive)
        table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        for row_index, (location_id, name, total, summary) in enumerate(rows):
            check = QTableWidgetItem()
            check.setFlags(Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsUserCheckable | Qt.ItemFlag.ItemIsSelectable)
            check.setCheckState(Qt.CheckState.Checked if location_id in selected else Qt.CheckState.Unchecked)
            check.setData(Qt.ItemDataRole.UserRole, location_id)
            location_item = QTableWidgetItem(name)
            detected = summary or self.tr("industrial_mining_storage_none")
            detected_item = QTableWidgetItem(detected)
            detected_item.setToolTip(detected)
            if total > 0:
                for item in (check, location_item, detected_item):
                    item.setBackground(QColor("#173d2a"))
                location_item.setForeground(QColor("#b7f5cb"))
            table.setItem(row_index, 0, check)
            table.setItem(row_index, 1, location_item)
            table.setItem(row_index, 2, detected_item)
        layout.addWidget(table, 1)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)

        def apply() -> None:
            values: list[int] = []
            for row_index in range(table.rowCount()):
                item = table.item(row_index, 0)
                if item is not None and item.checkState() == Qt.CheckState.Checked:
                    values.append(int(item.data(Qt.ItemDataRole.UserRole) or 0))
            self.config.set(self._storage_key(kind), [value for value in values if value > 0])
            self._refresh_storage_buttons()
            self.refresh_from_production(show_progress=True)
            dialog.accept()

        buttons.accepted.connect(apply)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        dialog.show()
        dialog.raise_()

    def _inventory_for_sources(
        self, sources: list[ReprocessingSource], legacy_owned: dict[int, int],
        by_location: dict[int, dict[int, int]] | None = None,
        selections: dict[str, tuple[int, ...]] | None = None,
    ) -> dict[int, int]:
        by_location = by_location if by_location is not None else self.production.inventory_by_location()
        selections = selections or {}
        result: dict[int, int] = {}
        for source in sources:
            kind = classify_source(source)
            selected = selections.get(kind, self._selected_storage_locations(kind)) if kind else ()
            if selected:
                result[int(source.type_id)] = sum(
                    max(0, int(by_location.get(location_id, {}).get(int(source.type_id), 0) or 0))
                    for location_id in selected
                )
            else:
                result[int(source.type_id)] = max(0, int(legacy_owned.get(int(source.type_id), 0) or 0))
        return result

    def _gas_inventory(
        self, gas_requirements: dict[int, int], legacy_owned: dict[int, int],
        by_location: dict[int, dict[int, int]] | None = None,
        selected: tuple[int, ...] | None = None,
    ) -> dict[int, int]:
        selected = self._selected_storage_locations("gas") if selected is None else selected
        if not selected:
            return dict(legacy_owned)
        by_location = by_location if by_location is not None else self.production.inventory_by_location()
        result: dict[int, int] = {}
        for type_id in gas_requirements:
            product = self.production.database.product(int(type_id))
            name = str(product.name if product is not None else type_id)
            ids = [int(type_id)]
            compressed = self.production.database.type_id_by_name(f"Compressed {name}")
            if compressed:
                ids.append(int(compressed))
            for asset_id in ids:
                result[asset_id] = sum(
                    max(0, int(by_location.get(location_id, {}).get(asset_id, 0) or 0))
                    for location_id in selected
                )
        return result

    def _selected_profile(self) -> dict[str, object]:
        profile_id = str(self.reprocessing_station_combo.currentData() or "")
        profiles = self.production.station_profiles()
        return next((profile for profile in profiles if str(profile.get("id")) == profile_id), profiles[0] if profiles else {})

    def _profiles_changed(self) -> None:
        self._refresh_profiles()
        self.refresh_from_production(show_progress=False)

    def _station_changed(self, _index: int) -> None:
        self.config.set("industry_station_profile_reprocessing", str(self.reprocessing_station_combo.currentData() or ""))
        self.refresh_from_production(show_progress=True)

    def _space_changed(self, _index: int) -> None:
        self.config.set("industry_mining_space", str(self.space_combo.currentData() or "all"))
        self.refresh_from_production(show_progress=True)

    def _production_plan_changed(self, _plan: object) -> None:
        # A new Production plan exists because the user explicitly pressed
        # Calculate chain (or changed an acquired branch). Showing mining
        # progress here is useful feedback.
        self.refresh_from_production(show_progress=self.production.last_plan_update_user_visible())

    def _background_inventory_changed(self) -> None:
        self._refresh_storage_buttons()
        self.refresh_from_production(show_progress=False)

    def _skill_level_from(self, skill_levels: dict[int, int], name: str | None) -> int:
        if not name:
            return 0
        type_id = self.production.database.type_id_by_name(name)
        if type_id is None:
            return 0
        return int(skill_levels.get(type_id, 0) or 0)

    def _yield_for_source_with(self, source: ReprocessingSource, profile: dict[str, object], skill_levels: dict[int, int]) -> float:
        params = reprocessing_parameters(profile)
        return reprocessing_yield(
            base_pct=float(params.get("base_pct", 50.0) or 50.0),
            rig_modifier_pct=float(params.get("rig_modifier_pct", 0.0) or 0.0),
            security_multiplier=float(params.get("security_multiplier", 1.0) or 1.0),
            structure_modifier=float(params.get("structure_modifier", 0.0) or 0.0),
            reprocessing_level=self._skill_level_from(skill_levels, "Reprocessing"),
            efficiency_level=self._skill_level_from(skill_levels, "Reprocessing Efficiency"),
            ore_processing_level=self._skill_level_from(skill_levels, processing_skill_name(source)),
            implant_modifier=float(params.get("implant_modifier", 0.0) or 0.0),
        )

    def _yield_for_source(self, source: ReprocessingSource) -> float:
        cached = self._source_yields.get(int(source.type_id))
        if cached is not None:
            return float(cached)
        return self._yield_for_source_with(source, self._selected_profile(), self.production.current_skill_levels())

    def _requirements(self, plan: ProductionPlan | None) -> tuple[dict[int, int], dict[int, str]]:
        if plan is None:
            return {}, {}
        values: dict[int, int] = {}
        kinds: dict[int, str] = {}
        for row in plan.rows:
            if row.runs is not None or row.process_code not in {"mineral", "moon", "ice", "gas"} or int(row.build_quantity) <= 0:
                continue
            values[int(row.type_id)] = int(row.build_quantity)
            kinds[int(row.type_id)] = str(row.process_code)
        return values, kinds

    def _variant_overrides(self) -> dict[str, int]:
        raw = self.config.get("industry_mining_variant_overrides", {})
        if not isinstance(raw, dict):
            return {}
        result: dict[str, int] = {}
        for key, value in raw.items():
            try:
                result[str(key)] = int(value)
            except (TypeError, ValueError):
                continue
        return result

    def _set_busy(self, busy: bool, *, visible: bool = False) -> None:
        # Silent background refreshes never hide/show controls or the progress
        # widget. That keeps the layout geometrically stable while ESI updates.
        if visible:
            for widget in (self.space_combo, self.reprocessing_station_combo, self.copy_button, self.tabs):
                widget.setEnabled(not busy)
            if busy:
                self.progress_bar.setValue(2)
                self.progress_bar.show()
        elif not busy:
            for widget in (self.space_combo, self.reprocessing_station_combo, self.copy_button, self.tabs):
                widget.setEnabled(True)

    def _progress(self, generation: int, value: int) -> None:
        if generation != self._generation or not getattr(self, "_visible_progress_generation", 0) == generation:
            return
        self.progress_bar.setValue(max(self.progress_bar.value(), min(96, int(value))))

    @staticmethod
    def _gas_availability(name: str, selected_space: str) -> tuple[str, str]:
        space = str(selected_space or "all").casefold()
        text = str(name or "").casefold()
        if space in {"", "all"}:
            return "common", ""
        if "fullerite" in text:
            return ("common", "") if space == "wormhole" else ("external", "outside-selected-space")
        if "mykoserocin" in text:
            return ("common", "") if space in {"high", "low", "null"} else ("external", "outside-selected-space")
        if "cytoserocin" in text:
            return ("common", "") if space in {"low", "null"} else ("external", "outside-selected-space")
        return "external", "outside-selected-space"

    def _gas_rows(
        self, gas_requirements: dict[int, int], owned: dict[int, int], profile: dict[str, object],
        skill_levels: dict[int, int], selected_space: str, *, deduct_raw_owned: bool = False,
    ) -> tuple[MiningPlanRow, ...]:
        if not gas_requirements:
            return ()
        gas_skill_id = self.production.database.type_id_by_name("Gas Decompression Efficiency")
        gas_skill = int(skill_levels.get(int(gas_skill_id or 0), 0) or 0)
        efficiency = gas_decompression_efficiency(str(profile.get("structure_type") or ""), gas_skill)
        values: list[MiningPlanRow] = []
        for type_id, required in sorted(gas_requirements.items()):
            product = self.production.database.product(int(type_id))
            name = product.name if product is not None else str(type_id)
            raw_owned = max(0, int(owned.get(int(type_id), 0) or 0))
            compressed_id = self.production.database.type_id_by_name(f"Compressed {name}")
            compressed_owned = max(0, int(owned.get(int(compressed_id or 0), 0) or 0))
            raw_credit = raw_owned if deduct_raw_owned else 0
            after_raw = max(0, int(required) - raw_credit)
            compressed_usable = int(math.floor(compressed_owned * efficiency + 1e-12))
            # Production's normal material warehouse has already deducted raw
            # gas. Explicit Mining gas locations are an additional stock scope,
            # so their raw gas is deducted here before compressed gas is
            # converted through the real decompression efficiency.
            after_compressed = max(0, after_raw - compressed_usable)
            usable_compressed_credit = min(after_raw, compressed_usable)
            # If newly harvested gas will be compressed for transport, mine
            # enough to survive decompression loss at the selected refinery.
            to_collect = int(math.ceil(after_compressed / max(0.01, efficiency) - 1e-12)) if after_compressed else 0
            availability, note = self._gas_availability(name, selected_space)
            values.append(MiningPlanRow(
                source_type_id=int(type_id), name=name, variant_name=name, resource_kind="gas",
                availability=availability, availability_note=note, portion_size=1,
                volume=float(product and 0.0 or 0.0), yield_fraction=efficiency,
                # Gas stock is displayed in usable raw-equivalent units.  A
                # compressed unit therefore contributes only what decompression
                # yields at the selected structure/skill, unlike ore/ice/moon.
                owned_units=raw_owned + compressed_usable,
                used_owned_units=min(int(required), raw_credit + usable_compressed_credit),
                mine_units=to_collect, owned_batches=0, mine_batches=to_collect,
                outputs=((int(type_id), 1),),
                # Keep the raw requirement here so an out-of-region gas also
                # appears in Where to obtain even when no compressed stock exists.
                satisfied_outputs=((int(type_id), int(required)),),
            ))
        return tuple(values)

    def refresh_from_production(self, *, show_progress: bool = False) -> None:
        self.selected_item_label.setText(self.production.selected_item_text())
        requirements, material_kinds = self._requirements(self.production.current_plan())
        if not requirements or not self.production.database.is_ready():
            self._plan = None
            self._family_variants = {}
            self.status_label.setText(self.tr("industrial_mining_no_requirements"))
            self._render()
            return
        if self.background_tasks.is_active("industry_mining_plan"):
            self._refresh_pending = True
            self._refresh_pending_visible = bool(getattr(self, "_refresh_pending_visible", False) or show_progress)
            return

        selected_space = str(self.space_combo.currentData() or "all")
        profile = dict(self._selected_profile())
        skill_levels = self.production.current_skill_levels()
        legacy_owned = self.production.current_inventory_quantities()
        inventory_snapshot = self.production.inventory_by_location()
        storage_selections = {kind: self._selected_storage_locations(kind) for kind in self.RESOURCE_ORDER}
        overrides = self._variant_overrides()
        self._material_names = {}
        for material_id in requirements:
            product = self.production.database.product(material_id)
            self._material_names[material_id] = product.name if product is not None else str(material_id)
        self._generation += 1
        generation = self._generation
        self._visible_progress_generation = generation if show_progress else 0
        self._set_busy(True, visible=show_progress)
        if show_progress:
            self.status_label.setText(self.tr("industrial_mining_calculating"))

        gas_requirements = {mid: qty for mid, qty in requirements.items() if material_kinds.get(mid) == "gas"}
        ore_requirements = {mid: qty for mid, qty in requirements.items() if material_kinds.get(mid) != "gas"}
        ore_kinds = {mid: kind for mid, kind in material_kinds.items() if kind != "gas"}

        def work() -> tuple[int, MiningPlan, dict[str, tuple[ReprocessingSource, ...]], dict[int, float]]:
            sources = self.production.database.reprocessing_sources_for_materials(ore_requirements)
            owned = self._inventory_for_sources(
                sources, legacy_owned, inventory_snapshot, storage_selections
            )
            gas_owned = self._gas_inventory(
                gas_requirements, legacy_owned, inventory_snapshot, storage_selections.get("gas", ())
            )
            family_variants = variants_by_family(sources)
            source_yields: dict[int, float] = {}

            def yield_for(source: ReprocessingSource) -> float:
                type_id = int(source.type_id)
                if type_id not in source_yields:
                    source_yields[type_id] = self._yield_for_source_with(source, profile, skill_levels)
                return source_yields[type_id]

            def report(value: int) -> None:
                if show_progress:
                    self.background_tasks.post(self._progress, generation, int(value))

            plan = build_mining_plan(
                ore_requirements, sources, owned, yield_for, material_kinds=ore_kinds,
                selected_space=selected_space, variant_overrides=overrides, progress=report,
            )
            gas_rows = self._gas_rows(
                gas_requirements, gas_owned, profile, skill_levels, selected_space,
                deduct_raw_owned=bool(storage_selections.get("gas")),
            )
            plan = MiningPlan(rows=tuple(plan.rows) + tuple(gas_rows), remaining_materials=plan.remaining_materials)
            for values in family_variants.values():
                for source in values:
                    yield_for(source)
            return generation, plan, family_variants, source_yields

        started = self.background_tasks.start(
            "industry_mining_plan", work, on_success=self._mining_complete,
            on_error=self._mining_failed, on_done=self._mining_done,
        )
        if not started:
            self._refresh_pending = True
            self._refresh_pending_visible = bool(getattr(self, "_refresh_pending_visible", False) or show_progress)
            self._set_busy(False, visible=show_progress)

    def _mining_complete(self, payload: object) -> None:
        if not isinstance(payload, tuple) or len(payload) != 4:
            return
        generation, plan, family_variants, source_yields = payload
        if int(generation) != self._generation or not isinstance(plan, MiningPlan):
            return
        self._plan = plan
        self._family_variants = family_variants if isinstance(family_variants, dict) else {}
        self._source_yields = {int(key): float(value) for key, value in source_yields.items()} if isinstance(source_yields, dict) else {}
        unresolved = sum(quantity for _material_id, quantity in plan.remaining_materials)
        if unresolved:
            names = ", ".join(
                f"{self._material_names.get(material_id, material_id)}: {quantity:,}".replace(",", ".")
                for material_id, quantity in plan.remaining_materials
            )
            self.status_label.setText(self.tr("industrial_mining_unresolved", items=names))
        else:
            self.status_label.setText(self.tr("industrial_mining_ready", rows=len(plan.rows)))
        if getattr(self, "_visible_progress_generation", 0) == int(generation):
            self.progress_bar.setValue(100)
        self._render()
        self._render_acquisition()

    def _mining_failed(self, error: str) -> None:
        self.status_label.setText(self.tr("industrial_mining_failed", error=str(error)))

    def _mining_done(self) -> None:
        visible = bool(getattr(self, "_visible_progress_generation", 0))
        self._set_busy(False, visible=visible)
        if visible and self.progress_bar.value() >= 100:
            self.progress_bar.hide()
        self._visible_progress_generation = 0
        if self._refresh_pending:
            self._refresh_pending = False
            pending_visible = bool(getattr(self, "_refresh_pending_visible", False))
            self._refresh_pending_visible = False
            self.refresh_from_production(show_progress=pending_visible)

    @staticmethod
    def _number(value: int) -> str:
        return f"{max(0, int(value)):,}".replace(",", ".")

    def _outputs_text(self, outputs: tuple[tuple[int, int], ...], batches: int) -> str:
        values: list[str] = []
        for material_id, per_batch in outputs:
            name = self._material_names.get(material_id)
            if not name:
                product = self.production.database.product(material_id)
                name = product.name if product is not None else str(material_id)
                self._material_names[material_id] = name
            values.append(f"{name}: {self._number(per_batch * max(1, batches))}")
        return ", ".join(values)

    def _availability_tooltip(self, row: MiningPlanRow) -> str:
        if row.availability == "external":
            return self.tr(
                "industrial_mining_region_incompatible",
                ore=row.name,
                region=self.space_combo.currentText(),
            )
        if row.availability == "special":
            return self.tr("industrial_mining_region_special", ore=row.name, region=self.space_combo.currentText())
        return row.variant_name if row.variant_name != row.name else ""

    def _render(self) -> None:
        rows = self._plan.rows if self._plan is not None else ()
        for code, (box, table) in self.groups.items():
            values = [row for row in rows if row.resource_kind == code]
            table.setRowCount(len(values))
            for row_index, row in enumerate(values):
                total_batches = row.owned_batches + row.mine_batches
                outputs_text = (
                    self.tr("industrial_mining_gas_usable", amount=self._number(int(math.floor(row.mine_units * row.yield_fraction + 1e-12))))
                    if row.resource_kind == "gas" else self._outputs_text(row.outputs, total_batches)
                )
                name = row.variant_name or row.name
                if row.availability == "external":
                    name = f"! {name}"
                elif row.availability == "special":
                    name = f"◇ {name}"
                cells = (
                    name,
                    self._number(row.owned_units),
                    self._number(row.used_owned_units),
                    self._number(row.mine_units),
                    self._number(row.mine_batches),
                    f"{row.yield_fraction * 100.0:.2f}%",
                    outputs_text,
                )
                for column, text in enumerate(cells):
                    item = QTableWidgetItem(text)
                    item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                    if column == 0:
                        tooltip = self._availability_tooltip(row)
                        if row.variant_name != row.name:
                            tooltip = (tooltip + "\n" if tooltip else "") + self.tr("industrial_mining_selected_variant", variant=row.variant_name)
                        item.setToolTip(tooltip)
                        item.setData(Qt.ItemDataRole.UserRole, row.name)
                        if row.availability == "external":
                            item.setForeground(QColor("#ff6b6b"))
                        elif row.availability == "special":
                            item.setForeground(QColor("#e0b74f"))
                    elif column == 6:
                        item.setToolTip(text)
                    else:
                        item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                    table.setItem(row_index, column, item)
            box.setVisible(bool(values))
        self.copy_button.setEnabled(bool(rows) and not self.background_tasks.is_active("industry_mining_plan"))

    def _best_alternative(self, material_id: int, selected_space: str) -> tuple[str, str]:
        material_name = self._material_names.get(int(material_id), "")
        lowered = material_name.casefold()
        if "fullerite" in lowered:
            return self.tr("industrial_mining_acq_source_format", region=self.tr("industrial_mining_space_wormhole"), ore=material_name), self.tr("industrial_mining_gas_decompression_note")
        if "mykoserocin" in lowered:
            return self.tr("industrial_mining_acq_gas_kspace", ore=material_name), self.tr("industrial_mining_gas_decompression_note")
        if "cytoserocin" in lowered:
            return self.tr("industrial_mining_acq_gas_low_null", ore=material_name), self.tr("industrial_mining_gas_decompression_note")
        candidates: list[tuple[float, str, str, str]] = []
        for family, values in self._family_variants.items():
            if family in AUTO_AVOID_FAMILIES:
                continue
            for source in values:
                produced = effective_outputs(source, self._yield_for_source(source)).get(int(material_id), 0)
                if produced <= 0 or "compressed" in source.name.casefold():
                    continue
                batch_volume = max(0.001, source.volume * max(1, source.portion_size))
                for space in spaces_for_source(source):
                    if space == selected_space:
                        continue
                    status, note = source_availability(source, space)
                    if status not in {"common", "special"}:
                        continue
                    score = produced / batch_volume * (1.0 if status == "common" else 0.8)
                    candidates.append((score, family, space, note))
        if not candidates:
            return self.tr("industrial_mining_acq_unknown"), ""
        _score, family, space, note = max(candidates, key=lambda item: item[0])
        source_text = self.tr("industrial_mining_acq_source_format", region=self.tr(f"industrial_mining_space_{space}"), ore=family)
        note_text = self.tr("industrial_mining_acq_special") if note else ""
        if selected_space == "null" and material_name.casefold() == "tritanium":
            loot_note = self.tr("industrial_mining_acq_ratting_loot")
            note_text = f"{note_text}; {loot_note}" if note_text else loot_note
        return source_text, note_text

    def _render_acquisition(self) -> None:
        if self._plan is None:
            self.acquisition_table.setRowCount(0)
            return
        selected_space = str(self.space_combo.currentData() or "all")
        rows: list[tuple[int, int, str]] = []
        # Any material supplied by an outside-region ore deserves an alternative
        # line even if the planner could technically finish the chain with it.
        for row in self._plan.rows:
            if row.availability != "external":
                continue
            for material_id, quantity in row.satisfied_outputs:
                rows.append((material_id, quantity, row.name))
        rows.extend((material_id, quantity, "") for material_id, quantity in self._plan.remaining_materials)
        merged: dict[int, int] = {}
        for material_id, quantity, _family in rows:
            merged[material_id] = merged.get(material_id, 0) + int(quantity)
        self.acquisition_table.setRowCount(len(merged))
        for row_index, (material_id, quantity) in enumerate(sorted(merged.items(), key=lambda item: self._material_names.get(item[0], str(item[0])).casefold())):
            material_name = self._material_names.get(material_id, str(material_id))
            source, note = self._best_alternative(material_id, selected_space)
            values = (material_name, self._number(quantity), source, note)
            for column, text in enumerate(values):
                item = QTableWidgetItem(text)
                item.setToolTip(text)
                if column == 1:
                    item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                self.acquisition_table.setItem(row_index, column, item)

    def _row_for_table(self, kind: str, row_index: int) -> MiningPlanRow | None:
        if self._plan is None:
            return None
        values = [row for row in self._plan.rows if row.resource_kind == kind]
        return values[row_index] if 0 <= row_index < len(values) else None

    def _mining_cell_double_clicked(self, kind: str, row_index: int, column: int) -> None:
        if column != 0 or self.background_tasks.is_active("industry_mining_plan"):
            return
        row = self._row_for_table(kind, row_index)
        if row is None or kind == "gas":
            return
        self._open_variant_dialog(row)

    def _open_variant_dialog(self, row: MiningPlanRow) -> None:
        variants = [source for source in self._family_variants.get(row.name, ()) if "compressed" not in source.name.casefold()]
        if not variants:
            return
        dialog = QDialog(self)
        dialog.setWindowTitle(self.tr("industrial_mining_variant_title", ore=row.name))
        dialog.setModal(False)
        dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, True)
        dialog.resize(760, 420)
        layout = QVBoxLayout(dialog)
        hint = QLabel(self.tr("industrial_mining_variant_hint"))
        hint.setWordWrap(True)
        layout.addWidget(hint)
        table = QTableWidget(len(variants), 4)
        table.verticalHeader().setVisible(False)
        table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        table.setHorizontalHeaderLabels([
            self.tr("industrial_mining_variant_name"),
            self.tr("industrial_mining_variant_yield"),
            self.tr("industrial_mining_variant_needed"),
            self.tr("industrial_mining_col_outputs"),
        ])
        table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Interactive)
        table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Interactive)
        table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        selected_row = 0
        target = dict(row.satisfied_outputs)
        for index, source in enumerate(variants):
            fraction = self._yield_for_source(source)
            outputs = effective_outputs(source, fraction)
            impossible = any(quantity > 0 and outputs.get(material_id, 0) <= 0 for material_id, quantity in target.items())
            if impossible or not target:
                batches = row.mine_batches
            else:
                batches = max(1, max(int(math.ceil(quantity / outputs[material_id])) for material_id, quantity in target.items() if quantity > 0))
            needed = max(0, batches * max(1, source.portion_size))
            output_text = self._outputs_text(tuple(sorted(outputs.items())), max(1, batches))
            for column, text in enumerate((source.name, f"{fraction * 100.0:.2f}%", self._number(needed), output_text)):
                item = QTableWidgetItem(text)
                item.setToolTip(text)
                table.setItem(index, column, item)
            table.item(index, 0).setData(Qt.ItemDataRole.UserRole, int(source.type_id))
            if int(source.type_id) == int(row.source_type_id):
                selected_row = index
        table.selectRow(selected_row)
        layout.addWidget(table, 1)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)

        def apply_variant() -> None:
            selected = table.currentRow()
            item = table.item(selected, 0) if selected >= 0 else None
            if item is None:
                return
            type_id = int(item.data(Qt.ItemDataRole.UserRole) or 0)
            values = self._variant_overrides()
            values[row.name] = type_id
            self.config.set("industry_mining_variant_overrides", values)
            self.refresh_from_production(show_progress=True)
            dialog.accept()

        table.doubleClicked.connect(lambda _index: apply_variant())
        buttons.accepted.connect(apply_variant)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        dialog.show()
        dialog.raise_()

    def _copy_plan(self) -> None:
        if self._plan is None or not self._plan.rows:
            return
        # First two fields are exactly Item<TAB>Quantity. This pastes as two
        # clean Excel columns and is accepted by EVE Multi-Buy without section
        # headings/localised thousands separators confusing the parser.
        lines: list[str] = []
        for code in self.RESOURCE_ORDER:
            for row in self._plan.rows:
                if row.resource_kind != code or row.mine_units <= 0:
                    continue
                lines.append(f"{row.variant_name or row.name}\t{int(row.mine_units)}")
        QApplication.clipboard().setText("\n".join(lines))

