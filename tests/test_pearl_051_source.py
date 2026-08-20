from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def test_version_and_network_identity_are_051() -> None:
<<<<<<< HEAD
    assert '__version__ = "1.1.0"' in source("app/__init__.py")
    assert "PEARL/1.1.0" in source("app/killfeed.py")
    assert "PEARL/1.1.0" in source("app/universe.py")
=======
    assert '__version__ = "1.0.6"' in source("app/__init__.py")
    assert "PEARL/1.0.6" in source("app/killfeed.py")
    assert "PEARL/1.0.6" in source("app/universe.py")
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4


def test_cyno_jump_legs_use_independent_gate_route_by_default() -> None:
    navigation = source("app/navigation.py")
    assert '"travel_ahead_to_cyno_waypoint"' in navigation
    assert '"pharolux_bridge_then_travel"' in navigation
    assert '"bridge_cyno_first"' not in navigation
    assert "A cyno ship never rides a normal jump-drive leg" in navigation


def test_pharolux_bridge_requires_enabled_valid_option_and_bridge_hull() -> None:
    navigation = source("app/navigation.py")
    main = source("app/main_window.py")
    assert "allow_pharolux_bridge" in navigation
    assert "use_pharolux" in navigation
    assert "pharolux_support_options(" in navigation
    fuel = source("app/fuel.py")
    assert "bridge_capable: bool = False" in fuel
    assert "route_ship_record.bridge_capable" in main
    assert 'FALLBACK_JUMP_SHIPS["Panther"].bridge_capable' not in main


def test_incomplete_cyno_route_cannot_be_sent() -> None:
    main = source("app/main_window.py")
    translations = source("app/translations.py")
    assert '"cyno_route_available": cyno_support.available' in main
    assert 'and bool((self.temporary_route_result or {}).get("cyno_route_available", True))' in main
    assert 'and not bool(result.get("cyno_route_available", True))' in main
    assert '"navigation_cyno_route_invalid_send"' in translations


def test_labels_explain_logistics_instead_of_fake_bridge() -> None:
    translations = source("app/translations.py")
    assert '"navigation_cyno_route": "Rota logística do cyno"' in translations
    assert "Sem Pharolux, o cyno precisa viajar antes por gates/Ansiblex" in translations
    assert '"route_step_bridge": "BRIDGE PHAROLUX"' in translations
