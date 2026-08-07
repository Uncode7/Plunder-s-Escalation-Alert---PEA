from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QUrl
from PySide6.QtMultimedia import QAudioOutput, QMediaPlayer
from PySide6.QtWidgets import QApplication

from .app_paths import resource_path

SOUND_PRESETS = (
    "default",
    "money",
    "coin_insert",
    "siren",
    "fart",
    "quick_adventure",
    "twenty_minutes",
    "stay_calm",
    "custom",
)
SUPPORTED_AUDIO_EXTENSIONS = {".wav", ".mp3"}


class SoundManager:
    def __init__(self) -> None:
        self.players: dict[str, tuple[QMediaPlayer, QAudioOutput]] = {}

    @staticmethod
    def preset_path(preset: str, custom_path: str = "") -> Path | None:
        if preset == "money":
            return resource_path("resources", "money_alert.wav")
        if preset == "coin_insert":
            return resource_path("resources", "coin_insert.wav")
        if preset == "siren":
            return resource_path("resources", "siren_alert.wav")
        if preset == "fart":
            return resource_path("resources", "fart_alert.wav")
        if preset == "quick_adventure":
            return resource_path("resources", "quick_adventure.wav")
        if preset == "twenty_minutes":
            return resource_path("resources", "twenty_minutes_adventure.wav")
        if preset == "stay_calm":
            return resource_path("resources", "stay_calm.wav")
        if preset == "custom":
            candidate = Path(custom_path).expanduser() if custom_path else None
            if candidate and candidate.exists() and candidate.suffix.casefold() in SUPPORTED_AUDIO_EXTENSIONS:
                return candidate
            return None
        return resource_path("resources", "default_alert.wav")

    def _player_for_path(self, path: Path) -> tuple[QMediaPlayer, QAudioOutput]:
        key = str(path.resolve())
        bundle = self.players.get(key)
        if bundle is not None:
            return bundle

        audio_output = QAudioOutput()
        audio_output.setVolume(1.0)
        player = QMediaPlayer()
        player.setAudioOutput(audio_output)
        player.setSource(QUrl.fromLocalFile(key))
        bundle = (player, audio_output)
        self.players[key] = bundle
        return bundle

    def play(
        self,
        preset: str = "default",
        custom_path: str = "",
        volume: float = 1.0,
    ) -> None:
        path = self.preset_path(preset, custom_path)
        if path is None or not path.exists():
            QApplication.beep()
            return

        try:
            player, audio_output = self._player_for_path(path)
            audio_output.setVolume(max(0.0, min(1.0, float(volume))))
            player.stop()
            player.setPosition(0)
            player.play()
        except Exception:  # noqa: BLE001 - audio should fail gracefully
            QApplication.beep()
