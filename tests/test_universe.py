import json
import zipfile
from pathlib import Path

from app.universe import build_universe_payload


def test_build_universe_payload(tmp_path: Path) -> None:
    archive_path = tmp_path / "sde.zip"
    region = {
        "_key": 10000061,
        "name": {"en": "Tenerifis"},
        "constellationIDs": [20000001],
        "nebulaID": 1,
        "position": {"x": 0, "y": 0, "z": 0},
    }
    system = {
        "_key": 30000001,
        "name": {"en": "WSK-1A"},
        "regionID": 10000061,
        "constellationID": 20000001,
        "position": {"x": 0, "y": 0, "z": 0},
        "radius": 1,
        "securityStatus": -0.5,
    }
    second_system = {
        "_key": 30000002,
        "name": {"en": "NZW-ZD"},
        "regionID": 10000061,
        "constellationID": 20000001,
        "position": {"x": 9_460_000_000_000_000, "y": 0, "z": 0},
        "radius": 1,
        "securityStatus": -0.2,
    }
    stargate = {
        "_key": 50000001,
        "solarSystemID": 30000001,
        "destination": {"solarSystemID": 30000002, "stargateID": 50000002},
        "position": {"x": 0, "y": 0, "z": 0},
        "typeID": 16,
    }
    with zipfile.ZipFile(archive_path, "w") as archive:
        archive.writestr("sde/mapRegions.jsonl", json.dumps(region) + "\n")
        archive.writestr(
            "sde/mapSolarSystems.jsonl",
            json.dumps(system) + "\n" + json.dumps(second_system) + "\n",
        )
        archive.writestr("sde/mapStargates.jsonl", json.dumps(stargate) + "\n")

    payload = build_universe_payload(archive_path)
    assert "Tenerifis" in payload["regions"]
    assert payload["systems"]["WSK-1A"] == "Tenerifis"
    assert payload["system_details"]["WSK-1A"]["id"] == 30000001
    assert payload["system_details"]["NZW-ZD"]["position"][0] == 9_460_000_000_000_000
    assert payload["stargates"]["WSK-1A"] == ["NZW-ZD"]


def test_build_universe_payload_extracts_jump_ship_dogma(tmp_path: Path) -> None:
    archive_path = tmp_path / "sde-jump.zip"
    region = {
        "_key": 10000061,
        "name": {"en": "Tenerifis"},
    }
    system = {
        "_key": 30000001,
        "name": {"en": "WSK-1A"},
        "regionID": 10000061,
        "position": {"x": 0, "y": 0, "z": 0},
        "securityStatus": -0.5,
    }
    group = {"_key": 547, "name": {"en": "Carrier"}}
    ship_type = {
        "_key": 23757,
        "name": {"en": "Archon"},
        "groupID": 547,
        "published": True,
        "mass": 1_000_000_000,
    }
    attributes = [
        {"_key": 100, "name": "jumpDriveConsumptionAmount"},
        {"_key": 101, "name": "jumpDriveConsumptionType"},
        {"_key": 102, "name": "jumpDriveRange"},
        {"_key": 103, "name": "jumpPortalConsumptionMassFactor"},
    ]
    dogma = {
        "_key": 23757,
        "dogmaAttributes": [
            {"attributeID": 100, "value": 3210},
            {"attributeID": 101, "value": 16274},
            {"attributeID": 102, "value": 3.5},
            {"attributeID": 103, "value": 0.000000001},
        ],
    }
    with zipfile.ZipFile(archive_path, "w") as archive:
        archive.writestr("sde/mapRegions.jsonl", json.dumps(region) + "\n")
        archive.writestr("sde/mapSolarSystems.jsonl", json.dumps(system) + "\n")
        archive.writestr("sde/mapStargates.jsonl", "")
        archive.writestr("sde/groups.jsonl", json.dumps(group) + "\n")
        archive.writestr("sde/types.jsonl", json.dumps(ship_type) + "\n")
        archive.writestr(
            "sde/dogmaAttributes.jsonl",
            "".join(json.dumps(item) + "\n" for item in attributes),
        )
        archive.writestr("sde/typeDogma.jsonl", json.dumps(dogma) + "\n")

    payload = build_universe_payload(archive_path)
    assert payload["metadata"]["jump_ship_count"] == 1
    ship = payload["jump_ships"][0]
    assert ship["name"] == "Archon"
    assert ship["consumption_per_ly"] == 3210.0
    assert ship["isotope_type_id"] == 16274
    assert ship["conduit_capable"] is True
    assert ship["conduit_units_per_jump"] == 3000
