from pathlib import Path


def test_builtin_sound_presets_exist() -> None:
    resources = Path(__file__).resolve().parents[1] / "resources"
    for filename in ("default_alert.wav", "money_alert.wav", "siren_alert.wav", "fart_alert.wav"):
        path = resources / filename
        assert path.exists()
        assert path.stat().st_size > 1000
