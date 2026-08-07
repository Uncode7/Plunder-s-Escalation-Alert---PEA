from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def test_context_menu_cancellation_resets_stuck_map_drag() -> None:
    widget = source("app/map_tool/widget.py")
    assert "def _reset_scroll_hand_drag" in widget
    assert "QGraphicsView.DragMode.NoDrag" in widget
    assert "QGraphicsView.DragMode.ScrollHandDrag" in widget
    assert "def _schedule_context_menu_drag_reset" in widget
    assert "for delay in (0, 40, 140, 320)" in widget
    assert "finally:\n            self._schedule_context_menu_drag_reset()" in widget


def test_map_context_menu_can_toggle_escalation_monitoring() -> None:
    widget = source("app/map_tool/widget.py")
    main = source("app/main_window.py")
    translations = source("app/translations.py")
    assert "toggleEscalationMonitoringRequested = Signal(str)" in widget
    assert "label_add_escalation_monitor" in widget
    assert "label_remove_escalation_monitor" in widget
    assert "def map_toggle_escalation_monitoring" in main
    assert "self.extra_systems_edit.setPlainText" in main
    assert "self.ignored_systems_edit.setPlainText" in main
    assert '"map_add_escalation_monitor"' in translations
    assert '"map_remove_escalation_monitor"' in translations


def test_danger_auto_expansion_is_filtered_by_focused_region_owner() -> None:
    widget = source("app/map_tool/widget.py")
    data = source("app/map_tool/data.py")
    assert "def relevant_danger_systems_for_region" in data
    assert "regional_owners" in data
    assert "visible_layout" in data
    assert "self.data.relevant_danger_systems_for_region" in widget
    assert "danger.keys() if self.auto_expand_danger.isChecked()" not in widget


def test_escalation_monitor_toggle_runtime_updates_extra_and_ignored_lists() -> None:
    main = source("app/main_window.py")
    start = main.index("    def map_toggle_escalation_monitoring")
    end = main.index("\n    def ", start + 10)

    def split_lines(value: str) -> list[str]:
        return [item.strip() for item in value.replace(",", "\n").splitlines() if item.strip()]

    namespace: dict[str, object] = {"split_lines": split_lines}
    exec("class Probe:\n" + main[start:end], namespace)
    probe = namespace["Probe"]()

    class Edit:
        def __init__(self, value: str = "") -> None:
            self.value = value

        def toPlainText(self) -> str:
            return self.value

        def setPlainText(self, value: str) -> None:
            self.value = value

    class Status:
        def showMessage(self, *_args: object) -> None:
            pass

    class MapTool:
        def sync_dynamic_state(self, **_kwargs: object) -> None:
            pass

    class Matcher:
        def __init__(self, targets: set[str], ignored: set[str]) -> None:
            self.targets = targets
            self.ignored = ignored

    probe.universe = type("Universe", (), {"system_to_region": {"GE-8JV": "Catch"}})()
    probe.extra_systems_edit = Edit()
    probe.ignored_systems_edit = Edit()
    probe.statusBar = lambda: Status()
    probe.tr = lambda key, **values: key.format(**values) if values else key
    probe.save_settings = lambda: None
    probe.rebuild_matcher = lambda: None
    probe.map_tool = MapTool()
    probe.monitoring = False
    probe.restart_monitoring = lambda: None

    probe.selected_regions = lambda: ["Tenerifis"]
    probe.matcher = Matcher(set(), set())
    probe.map_toggle_escalation_monitoring("GE-8JV")
    assert probe.extra_systems_edit.toPlainText() == "GE-8JV"
    assert probe.ignored_systems_edit.toPlainText() == ""

    probe.selected_regions = lambda: ["Catch"]
    probe.matcher = Matcher({"GE-8JV"}, set())
    probe.extra_systems_edit.setPlainText("")
    probe.map_toggle_escalation_monitoring("GE-8JV")
    assert probe.extra_systems_edit.toPlainText() == ""
    assert probe.ignored_systems_edit.toPlainText() == "GE-8JV"
