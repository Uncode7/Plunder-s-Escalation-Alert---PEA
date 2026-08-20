from __future__ import annotations

import json
from pathlib import Path

from app.navigation import HybridStep, distance_ly, pharolux_support_options

ROOT = Path(__file__).resolve().parents[1]


def source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def test_084_version_identity() -> None:
<<<<<<< HEAD
    assert '__version__ = "1.1.0"' in source("app/__init__.py")
    assert "PEARL/1.1.0" in source("app/universe.py")
    assert "PEARL/1.1.0" in source("app/killfeed.py")
    assert "PEARL/1.1.0" in source("app/map_live_data.py")
    assert "PEARL 1.1.0" in source("build_exe.bat")
=======
    assert '__version__ = "1.0.6"' in source("app/__init__.py")
    assert "PEARL/1.0.6" in source("app/universe.py")
    assert "PEARL/1.0.6" in source("app/killfeed.py")
    assert "PEARL/1.0.6" in source("app/map_live_data.py")
    assert "PEARL 1.0.6" in source("build_exe.bat")
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4


def test_084_pharolux_has_no_positive_range_tolerance() -> None:
    navigation = source("app/navigation.py")
    assert "PHAROLUX_RANGE_TOLERANCE_LY" not in navigation
    assert "+ tolerance" not in navigation
    assert "JUMP_RANGE_EPSILON_LY = 1e-9" in navigation


def test_084_real_tenerifis_8013ly_bridge_is_rejected_for_8ly_black_ops() -> None:
    systems = json.loads((ROOT / "data/pearl_map_data.json").read_text(encoding="utf-8"))["systems"]
    details = {
        name: {
            "id": row["id"],
            "security": row["security"],
            "region": row["region"],
            "position": row["position"],
        }
        for name, row in systems.items()
    }
    graph = {
        name: [str(value).upper() for value in row.get("jumps", [])]
        for name, row in systems.items()
    }
    distance = float(distance_ly(details, "0VK-43", "T6GY-Y") or 0.0)
    assert round(distance, 3) == 8.013
    assert distance > 8.0

    primary_jump = HybridStep(
        "0VK-43",
        "3Q1T-O",
        "jump",
        float(distance_ly(details, "0VK-43", "3Q1T-O") or 0.0),
    )
    beacon = [{
        "structure_id": 35840,
        "system_id": systems["T6GY-Y"]["id"],
        "system": "T6GY-Y",
        "name": "T6GY-Y Pharolux",
    }]
    assert pharolux_support_options(
        details,
        graph,
        [],
        [primary_jump],
        beacon,
        maximum_range_ly=8.0,
        use_ansiblex=False,
        nearby_step_limit=2,
    ) == []
