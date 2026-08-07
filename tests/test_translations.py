from app.translations import EN, LANGUAGE_OPTIONS, TRANSLATIONS, translate


def test_every_language_has_every_interface_key() -> None:
    expected = set(EN)
    for code, _name in LANGUAGE_OPTIONS:
        assert set(TRANSLATIONS[code]) == expected


def test_translation_formats_values() -> None:
    assert "2" in translate("pt-BR", "channels_detected", count=2)
    assert "WSK-1A" in translate("zh-CN", "alert_title", system="WSK-1A")
