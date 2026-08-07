from app.translations import EN, LANGUAGE_OPTIONS, TRANSLATIONS, translate


def test_every_language_has_every_interface_key() -> None:
    expected = set(EN)
    for code, _name in LANGUAGE_OPTIONS:
        assert set(TRANSLATIONS[code]) == expected


def test_translation_formats_values() -> None:
    assert "2" in translate("pt-BR", "channels_detected", count=2)
    assert "WSK-1A" in translate("zh-CN", "alert_title", system="WSK-1A")


def _format_fields(template: str) -> set[str]:
    import string

    fields: set[str] = set()
    for _literal, field, _spec, _conversion in string.Formatter().parse(template):
        if field is not None:
            fields.add(field.split(".", 1)[0].split("[", 1)[0])
    return fields


def test_every_translation_keeps_the_same_format_placeholders() -> None:
    for code, _name in LANGUAGE_OPTIONS:
        for key, english in EN.items():
            assert _format_fields(TRANSLATIONS[code][key]) == _format_fields(english), (code, key)


def test_recent_runtime_labels_are_not_blank_or_stale() -> None:
    assert translate("pt-BR", "map_follow_force_zoom") == "Aplicar zoom na região do cliente ativo"
    assert translate("pt-BR", "ansiblex_refresh_running") == "Atualizando dados Ansiblex…"
    assert ".mp3" not in translate("pt-BR", "audio_filter")


def test_static_translation_calls_reference_known_keys() -> None:
    import re
    from pathlib import Path

    root = Path(__file__).resolve().parents[1] / "app"
    pattern = re.compile(r"""\btr\(\s*["']([^"']+)["']""")
    used: set[str] = set()
    for path in root.rglob("*.py"):
        used.update(pattern.findall(path.read_text(encoding="utf-8")))
    assert used <= set(EN), sorted(used - set(EN))
