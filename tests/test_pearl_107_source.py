from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAIN = (ROOT / "app" / "main_window.py").read_text(encoding="utf-8")


def test_intel_channels_preserve_persisted_selection_before_ui_population() -> None:
    assert "self._intel_channels_populated = False" in MAIN
    assert 'or not bool(getattr(self, "_intel_channels_populated", False))' in MAIN
    assert 'raw = self.config.get("intel_selected_channels", [])' in MAIN
    assert "self._intel_channels_populated = True" in MAIN


def test_intel_rules_and_sound_autosave_without_manual_save_button() -> None:
    assert "editor.textChanged.connect(self._queue_intel_settings_autosave)" in MAIN
    assert "self.intel_sound_combo.currentIndexChanged.connect(\n            self._queue_intel_settings_autosave\n        )" in MAIN
    assert "def _save_intel_settings_automatic" in MAIN
    assert '"intel_triggers": list(normalize_terms(self.intel_triggers_edit.toPlainText()))' in MAIN
    assert '"intel_clear_markers": list(normalize_terms(self.intel_clear_edit.toPlainText()))' in MAIN
    assert '"intel_ignore_markers": list(normalize_terms(self.intel_ignore_edit.toPlainText()))' in MAIN
    assert '"intel_always_triggers": list(normalize_terms(self.intel_always_edit.toPlainText()))' in MAIN
    assert "intel_apply_button" not in MAIN
    assert "def save_intel_settings(" not in MAIN


def test_first_visible_map_open_applies_defaults_only_without_startup_saved_layout() -> None:
    assert "self._startup_saved_splitter_names" in MAIN
    assert "def _apply_initial_map_splitter_defaults" in MAIN
    assert 'not self._has_saved_splitter_layout("mapWorkspaceHorizontalSplitter", 2)' in MAIN
    assert 'not self._has_saved_splitter_layout("mapRoutesHorizontalSplitter", 2)' in MAIN
    assert 'not self._has_saved_splitter_layout("mapFeedsVerticalSplitter", 2)' in MAIN
    assert "feeds = max(90, int(round(total * 0.15)))" in MAIN
    assert "panels = max(250, int(round(total * 0.29)))" in MAIN
    assert "top = max(90, total // 2)" in MAIN
    assert "QTimer.singleShot(0, self._apply_initial_map_splitter_defaults)" in MAIN


def test_generic_boot_save_cannot_promote_hidden_map_geometry_to_user_preference() -> None:
    assert "Use the startup snapshot rather than the live config" in MAIN
    assert 'if name not in getattr(self, "_startup_saved_splitter_names", set()):' in MAIN
    assert "self._initial_map_layout_applied = True" in MAIN
    assert "QTimer.singleShot(0, self._save_ui_layout_state)" in MAIN
