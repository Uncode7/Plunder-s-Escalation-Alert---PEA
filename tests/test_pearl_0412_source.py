from datetime import datetime, timedelta
from pathlib import Path
import wave

from app.escalation_alarms import due_escalation_alarm
from app.fleet_alerts import detect_regional_fleet_spike


ROOT = Path(__file__).resolve().parents[1]


def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def test_version_and_network_identity_are_0412() -> None:
<<<<<<< HEAD
    assert '__version__ = "1.1.0"' in source("app/__init__.py")
    assert "PEARL/1.1.0" in source("app/killfeed.py")
    assert "PEARL/1.1.0" in source("app/universe.py")
=======
    assert '__version__ = "1.0.6"' in source("app/__init__.py")
    assert "PEARL/1.0.6" in source("app/killfeed.py")
    assert "PEARL/1.0.6" in source("app/universe.py")
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4


def test_ab_route_actions_have_two_rows_and_real_size_hints() -> None:
    main = source("app/main_window.py")
    block = main[main.index("action_row = QGridLayout()") : main.index("route_layout.addWidget(self.navigation_result_label")]
    assert "self.navigation_calculate_button, 0, 0, 1, 2" in block
    assert "self.navigation_set_destination_button, 1, 0" in block
    assert "self.navigation_send_cyno_route_button, 1, 1" in block
    assert "clear_row.addWidget(self.navigation_clear_current_button, 1)" in block
    assert "clear_row.addWidget(self.route_persist_checkbox, 0)" in block
    assert "button.setMinimumHeight(38)" in main
    assert "QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum" in main


def test_escalation_alarm_defaults_and_timer_refresh_are_wired() -> None:
    config = source("app/config.py")
    main = source("app/main_window.py")
    assert '"escalation_alarm_warning_minutes": 60' in config
    assert '"escalation_alarm_urgent_minutes": 30' in config
    assert '"escalation_alarm_warning_sound": "quick_adventure"' in config
    assert '"escalation_alarm_urgent_sound": "twenty_minutes"' in config
    assert "self._check_escalation_expiry_alarms()" in main
    assert 'self.timers_widget.refresh_escalations()' in main


def test_due_alarm_uses_only_the_most_urgent_threshold() -> None:
    now = datetime(2026, 8, 5, 2, 0, 0)
    entries = [{
        "id": "alpha",
        "status": "purchased",
        "expires_at": (now + timedelta(minutes=20)).isoformat(),
    }]
    assert due_escalation_alarm(entries, {}, now=now) == ("alpha", "urgent", 1200)
    notified = {"alpha": {"urgent": True, "warning": True}}
    assert due_escalation_alarm(entries, notified, now=now) is None


def test_tenerifis_fleet_spike_requires_explicit_approximation() -> None:
    regions = {"UALX-3": "Tenerifis", "GE-8JV": "Catch"}
    match = detect_regional_fleet_spike("UALX +70 ish", regions, minimum_count=60)
    assert match is not None
    assert match.system == "UALX-3"
    assert match.count == 70
    assert detect_regional_fleet_spike("UALX 70", regions, minimum_count=60) is None
    assert detect_regional_fleet_spike("GE-8JV +90", regions, minimum_count=60) is None


def test_new_pcm_sounds_are_bundled() -> None:
    alerts = source("app/alerts.py")
    expected = {
        "quick_adventure": "quick_adventure.wav",
        "twenty_minutes": "twenty_minutes_adventure.wav",
        "coin_insert": "coin_insert.wav",
        "stay_calm": "stay_calm.wav",
    }
    for preset, filename in expected.items():
        assert f'"{preset}"' in alerts
        path = ROOT / "resources" / filename
        assert path.exists() and path.stat().st_size > 1000
        with wave.open(str(path), "rb") as audio:
            assert audio.getnchannels() == 1
            assert audio.getsampwidth() == 2
            assert audio.getframerate() == 44100
            assert audio.getnframes() > 1000


def test_market_coin_default_and_intel_siren_default_are_independent() -> None:
    config = source("app/config.py")
    assert '"market_default_sound_preset": "coin_insert"' in config
    assert '"intel_sound_preset": "siren"' in config
    assert "def _migrate_sound_defaults" in config


def test_preview_external_window_label_and_language_order() -> None:
    translations = source("app/translations.py")
    assert '"preview_other_windows": "Abrir janela externa"' in translations
    assert 'suffix = "▼" if checked else ">"' in source("app/preview_tool.py")
    options = translations[translations.index("LANGUAGE_OPTIONS = [") : translations.index("]\n\nEN =")]
    assert options.index('("pt-BR", "🇧🇷 Português (Brasil)")') < options.index('("en", "🇺🇸 English")')


def test_follow_active_client_button_has_visible_pulse_animation() -> None:
    main = source("app/main_window.py")
    assert 'setObjectName("mapFollowActiveButton")' in main
    assert 'self._map_follow_pulse_timer.setInterval(650)' in main
    assert 'def _animate_follow_active_button' in main
    assert 'QToolButton#mapFollowActiveButton[pulse="true"]' in main
