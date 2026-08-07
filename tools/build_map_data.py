r"""Rebuild data/pearl_map_data.json from an SMT source checkout.

Usage:
    python tools/build_map_data.py C:\path\to\SMT\EVEData\data
"""
from __future__ import annotations

import argparse
import json
import xml.etree.ElementTree as ET
from pathlib import Path

LIGHT_YEAR_METERS = 9_460_000_000_000_000.0


def build(source: Path) -> dict[str, object]:
    systems: dict[str, dict[str, object]] = {}
    for node in ET.parse(source / "Systems.dat").getroot().findall("System"):
        text = lambda tag, default="": (node.findtext(tag) or default).strip()
        name = text("Name").upper()
        if not name:
            continue
        systems[name] = {
            "id": int(text("ID", "0")),
            "region": text("Region"),
            "constellation": text("ConstellationName"),
            "security": round(float(text("TrueSec", "0")), 6),
            "position": [
                float(text("ActualX", "0")) * LIGHT_YEAR_METERS,
                float(text("ActualY", "0")) * LIGHT_YEAR_METERS,
                float(text("ActualZ", "0")) * LIGHT_YEAR_METERS,
            ],
            "universe": [float(text("UniverseX", "0")), float(text("UniverseY", "0"))],
            "jumps": [(item.text or "").strip().upper() for item in node.findall("./Jumps/string") if (item.text or "").strip()],
            "npc_station": text("HasNPCStation").lower() == "true",
            "ice": text("HasIceBelt").lower() == "true",
        }
    regions: dict[str, dict[str, object]] = {}
    for node in ET.parse(source / "MapLayout.dat").getroot().findall("MapRegion"):
        text = lambda tag, default="": (node.findtext(tag) or default).strip()
        name = text("Name")
        if not name:
            continue
        layouts: dict[str, dict[str, object]] = {}
        for item in node.findall("./MapSystems/item"):
            system_name = (item.findtext("./key/string") or "").strip().upper()
            map_system = item.find("./value/MapSystem")
            if not system_name or map_system is None:
                continue
            layouts[system_name] = {
                "x": float(map_system.findtext("./Layout/X") or 0),
                "y": float(map_system.findtext("./Layout/Y") or 0),
                "out": (map_system.findtext("OutOfRegion") or "false").strip().lower() == "true",
                "region": (map_system.findtext("Region") or name).strip(),
                "text": (map_system.findtext("TextPos") or "Bottom").strip(),
            }
        regions[name] = {
            "id": int(text("ID", "0")),
            "faction": text("Faction"),
            "meta": text("MetaRegion").lower() == "true",
            "universe": [float(text("UniverseViewX", "0")), float(text("UniverseViewY", "0"))],
            "links": [(item.text or "").strip() for item in node.findall("./RegionLinks/string") if (item.text or "").strip()],
            "systems": layouts,
        }
    return {
        "metadata": {
            "name": "PEARL interactive map data",
            "source": "SMT 1.49 map layout and system data",
            "license": "MIT",
            "copyright": "Copyright (c) 2023 Slazanger",
            "system_count": len(systems),
            "region_count": len(regions),
        },
        "regions": regions,
        "systems": systems,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("--output", type=Path, default=Path("data/pearl_map_data.json"))
    args = parser.parse_args()
    payload = build(args.source)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"Wrote {args.output} with {len(payload['systems'])} systems and {len(payload['regions'])} regions")


if __name__ == "__main__":
    main()
