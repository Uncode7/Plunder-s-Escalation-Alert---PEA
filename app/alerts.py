from __future__ import annotations

from array import array
import hashlib
import os
from pathlib import Path
import sys
import wave

from PySide6.QtWidgets import QApplication

from .app_paths import resource_path, user_data_dir
from .crash_diagnostics import runtime_marker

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
SUPPORTED_AUDIO_EXTENSIONS = {".wav"}


class SoundManager:
    """Small Windows-native WAV player.

    Earlier PEARL development builds used QMediaPlayer/QtMultimedia. On some Windows
    installations Qt's FFmpeg backend could abort the whole process while the
    first sound was being initialized.  The application only needs short WAV
    alerts, so the Windows PlaySound API is both simpler and substantially
    lighter for the packaged executable.
    """

    MAX_CACHE_FILES = 24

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
            if (
                candidate
                and candidate.exists()
                and candidate.suffix.casefold() in SUPPORTED_AUDIO_EXTENSIONS
            ):
                return candidate
            return None
        return resource_path("resources", "default_alert.wav")

    @staticmethod
    def _clamp_sample(value: int, minimum: int, maximum: int) -> int:
        return minimum if value < minimum else maximum if value > maximum else value

    @classmethod
    def _scale_pcm_frames(cls, frames: bytes, sample_width: int, volume: float) -> bytes:
        """Scale little-endian PCM frames without third-party audio modules."""
        if volume >= 0.999:
            return frames
        if sample_width == 1:
            # 8-bit PCM WAV samples are unsigned and centred on 128.
            return bytes(
                cls._clamp_sample(round(128 + (sample - 128) * volume), 0, 255)
                for sample in frames
            )
        if sample_width in (2, 4):
            typecode = "h" if sample_width == 2 else "i"
            values = array(typecode)
            values.frombytes(frames)
            if sys.byteorder != "little":
                values.byteswap()
            limit = (1 << (sample_width * 8 - 1)) - 1
            minimum = -(1 << (sample_width * 8 - 1))
            for index, sample in enumerate(values):
                values[index] = cls._clamp_sample(round(sample * volume), minimum, limit)
            if sys.byteorder != "little":
                values.byteswap()
            return values.tobytes()
        if sample_width == 3:
            output = bytearray(len(frames))
            minimum = -(1 << 23)
            maximum = (1 << 23) - 1
            for offset in range(0, len(frames) - 2, 3):
                raw = int.from_bytes(frames[offset : offset + 3], "little", signed=False)
                if raw & 0x800000:
                    raw -= 1 << 24
                scaled = cls._clamp_sample(round(raw * volume), minimum, maximum)
                if scaled < 0:
                    scaled += 1 << 24
                output[offset : offset + 3] = int(scaled).to_bytes(3, "little")
            return bytes(output)
        raise ValueError(f"Unsupported PCM sample width: {sample_width}")

    @staticmethod
    def _cache_dir() -> Path:
        path = user_data_dir() / "audio_cache"
        path.mkdir(parents=True, exist_ok=True)
        return path

    @classmethod
    def _prune_cache(cls, directory: Path) -> None:
        try:
            files = sorted(
                (path for path in directory.glob("*.wav") if path.is_file()),
                key=lambda path: path.stat().st_mtime,
                reverse=True,
            )
            for stale in files[cls.MAX_CACHE_FILES :]:
                try:
                    stale.unlink()
                except OSError:
                    pass
        except OSError:
            pass

    @classmethod
    def _volume_adjusted_path(cls, path: Path, volume: float) -> Path:
        """Return the original WAV or a cached PCM copy with scaled samples."""
        if volume >= 0.999:
            return path
        stat = path.stat()
        percent = int(round(volume * 100.0))
        cache_key = f"{path.resolve()}|{stat.st_size}|{stat.st_mtime_ns}|{percent}"
        digest = hashlib.sha256(cache_key.encode("utf-8", errors="replace")).hexdigest()[:24]
        cache_dir = cls._cache_dir()
        cached = cache_dir / f"pearl-{digest}-{percent}.wav"
        if cached.exists():
            return cached

        try:
            with wave.open(str(path), "rb") as source:
                params = source.getparams()
                if params.comptype != "NONE":
                    return path
                frames = source.readframes(params.nframes)
            scaled = cls._scale_pcm_frames(frames, params.sampwidth, volume)
            temporary = cached.with_suffix(".tmp.wav")
            with wave.open(str(temporary), "wb") as target:
                target.setparams(params)
                target.writeframes(scaled)
            os.replace(temporary, cached)
            cls._prune_cache(cache_dir)
            return cached
        except (OSError, EOFError, wave.Error, ValueError):
            # Unusual WAV encodings still play at system volume rather than
            # bringing QtMultimedia/FFmpeg back into the process.
            return path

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

        normalized_volume = max(0.0, min(1.0, float(volume)))
        if normalized_volume <= 0.0:
            return

        if os.name != "nt":
            # PEARL is a Windows application.  Keep source tests/imports usable
            # on other platforms without importing the Windows-only module.
            QApplication.beep()
            return

        try:
            import winsound

            playable = self._volume_adjusted_path(path, normalized_volume)
            runtime_marker(
                "audio_play",
                preset=preset,
                file=playable.name,
                volume=round(normalized_volume, 3),
            )
            winsound.PlaySound(
                str(playable),
                winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT,
            )
        except Exception as exc:  # noqa: BLE001 - alerts must fail safely
            runtime_marker("audio_play_failed", preset=preset, error=str(exc))
            QApplication.beep()
