from __future__ import annotations

import json
import logging
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

import requests

from .app_paths import legacy_universe_data_path, resource_path, universe_data_path
from .safe_paths import app_temporary_directory
from .translations import translate
from .fuel import ISOTOPE_NAMES

SDE_URL = "https://developers.eveonline.com/static-data/eve-online-static-data-latest-jsonl.zip"
USER_AGENT = "PEARL/0.6.0 (EVE Online utility)"
LOGGER = logging.getLogger(__name__)


class UniverseDatabase:
    def __init__(self, path: Path | None = None) -> None:
        self.path = path or universe_data_path()
        self.regions: list[str] = []
        self.system_to_region: dict[str, str] = {}
        self.system_details: dict[str, dict[str, object]] = {}
        self.system_id_to_name: dict[int, str] = {}
        self.stargates: dict[str, list[str]] = {}
        self.jump_ships: list[dict[str, object]] = []
        self.metadata: dict[str, object] = {}
        self.load()

    @property
    def ready(self) -> bool:
        return bool(self.regions and self.system_to_region)

    @property
    def navigation_ready(self) -> bool:
        return bool(self.system_details and self.stargates)

    def system_id(self, name: str) -> int | None:
        details = self.system_details.get(name.strip().upper(), {})
        try:
            return int(details.get("id", 0)) or None
        except (TypeError, ValueError):
            return None

    def system_name(self, system_id: int) -> str:
        return self.system_id_to_name.get(int(system_id), "")

    def load(self) -> None:
        candidates = [self.path, legacy_universe_data_path(), resource_path("data", "universe_data.json")]
        for candidate in candidates:
            try:
                if not candidate.exists():
                    continue
                payload = json.loads(candidate.read_text(encoding="utf-8"))
                regions = payload.get("regions", [])
                systems = payload.get("systems", {})
                if isinstance(regions, list) and isinstance(systems, dict) and systems:
                    self.regions = sorted({str(item) for item in regions}, key=str.casefold)
                    self.system_to_region = {
                        str(name).upper(): str(region) for name, region in systems.items()
                    }
                    raw_details = payload.get("system_details", {})
                    self.system_details = {
                        str(name).upper(): dict(details)
                        for name, details in raw_details.items()
                        if isinstance(name, str) and isinstance(details, dict)
                    } if isinstance(raw_details, dict) else {}
                    self.system_id_to_name = {}
                    for name, details in self.system_details.items():
                        try:
                            system_id = int(details.get("id", 0))
                        except (TypeError, ValueError):
                            continue
                        if system_id:
                            self.system_id_to_name[system_id] = name
                    raw_stargates = payload.get("stargates", {})
                    self.stargates = {
                        str(name).upper(): [
                            str(destination).upper() for destination in destinations
                            if str(destination).strip()
                        ]
                        for name, destinations in raw_stargates.items()
                        if isinstance(name, str) and isinstance(destinations, list)
                    } if isinstance(raw_stargates, dict) else {}
                    raw_jump_ships = payload.get("jump_ships", [])
                    self.jump_ships = [
                        dict(item) for item in raw_jump_ships if isinstance(item, dict)
                    ] if isinstance(raw_jump_ships, list) else []
                    self.metadata = dict(payload.get("metadata", {}))
                    return
            except (OSError, json.JSONDecodeError, TypeError, ValueError):
                continue
        # First-run offline fallback bundled with PEARL. The user can
        # still replace it with the current official SDE using Update universe.
        try:
            from .map_tool.data import MapDataRepository
            fallback = MapDataRepository().fallback_universe_payload()
            self.regions = list(fallback.get("regions", []))
            self.system_to_region = {
                str(name).upper(): str(region)
                for name, region in dict(fallback.get("systems", {})).items()
            }
            self.system_details = {
                str(name).upper(): dict(details)
                for name, details in dict(fallback.get("system_details", {})).items()
                if isinstance(details, dict)
            }
            self.system_id_to_name = {
                int(details.get("id", 0)): name
                for name, details in self.system_details.items()
                if int(details.get("id", 0) or 0)
            }
            self.stargates = {
                str(name).upper(): [str(value).upper() for value in values]
                for name, values in dict(fallback.get("stargates", {})).items()
                if isinstance(values, list)
            }
            self.jump_ships = [
                dict(item) for item in fallback.get("jump_ships", []) if isinstance(item, dict)
            ] if isinstance(fallback.get("jump_ships", []), list) else []
            self.metadata = dict(fallback.get("metadata", {}))
            if self.regions and self.system_details:
                return
        except (OSError, ValueError, TypeError, json.JSONDecodeError):
            pass
        self.regions = []
        self.system_to_region = {}
        self.system_details = {}
        self.system_id_to_name = {}
        self.stargates = {}
        self.jump_ships = []
        self.metadata = {}

    def save_payload(self, payload: dict[str, object]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temp = self.path.with_suffix(".tmp")
        temp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        temp.replace(self.path)
        self.load()


def _find_member(archive: zipfile.ZipFile, filename: str, language: str = "en") -> str:
    lowered = filename.casefold()
    for member in archive.namelist():
        if Path(member).name.casefold() == lowered:
            return member
    raise FileNotFoundError(translate(language, "sde_missing_file", filename=filename))


def _localized_name(value: object) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        for key in ("en", "pt-BR", "pt", "de", "fr"):
            text = value.get(key)
            if isinstance(text, str) and text.strip():
                return text.strip()
    return ""


def _jump_profile_for_group(group_name: str) -> str:
    name = str(group_name or "").casefold()
    if "black ops" in name:
        return "black_ops"
    if "jump freighter" in name or "capital industrial" in name:
        return "jump_freighter_rorqual"
    if "command carrier" in name:
        return "command_carrier"
    if "supercarrier" in name or name.strip() == "titan":
        return "super_titan"
    if any(value in name for value in ("carrier", "dreadnought", "force auxiliary")):
        return "carrier_dread_fax"
    return ""


def _dogma_attribute_values(value: object) -> dict[int, float]:
    result: dict[int, float] = {}
    if isinstance(value, list):
        entries = value
    elif isinstance(value, dict):
        entries = [
            {"attributeID": key, "value": item}
            for key, item in value.items()
        ]
    else:
        entries = []
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        try:
            attribute_id = int(entry.get("attributeID", entry.get("attribute_id", 0)) or 0)
            raw_value = entry.get("value", entry.get("_value", 0.0))
            number = float(raw_value or 0.0)
        except (TypeError, ValueError):
            continue
        if attribute_id > 0:
            result[attribute_id] = number
    return result


def _extract_jump_ships(
    archive: zipfile.ZipFile,
    language: str,
    ensure_not_cancelled: Callable[[], None],
) -> list[dict[str, object]]:
    """Read exact jump fuel dogma from the current official SDE.

    The extractor is deliberately name-driven, so it survives dogma attribute
    ID changes and does not need guessed constants for capital hulls.
    """

    try:
        groups_member = _find_member(archive, "groups.jsonl", language)
        types_member = _find_member(archive, "types.jsonl", language)
        attributes_member = _find_member(archive, "dogmaAttributes.jsonl", language)
        type_dogma_member = _find_member(archive, "typeDogma.jsonl", language)
    except FileNotFoundError:
        return []

    group_profiles: dict[int, str] = {}
    group_names: dict[int, str] = {}
    with archive.open(groups_member, "r") as source:
        for raw_line in source:
            ensure_not_cancelled()
            if not raw_line.strip():
                continue
            item = json.loads(raw_line.decode("utf-8"))
            group_name = _localized_name(item.get("name"))
            profile = _jump_profile_for_group(group_name)
            if profile:
                group_id = int(item.get("_key", 0) or 0)
                group_profiles[group_id] = profile
                group_names[group_id] = group_name

    attribute_ids: dict[str, int] = {}
    with archive.open(attributes_member, "r") as source:
        for raw_line in source:
            ensure_not_cancelled()
            if not raw_line.strip():
                continue
            item = json.loads(raw_line.decode("utf-8"))
            name = str(item.get("name", "") or "")
            if name in {
                "jumpDriveConsumptionAmount",
                "jumpDriveConsumptionType",
                "jumpDriveRange",
                "jumpPortalConsumptionMassFactor",
            }:
                attribute_ids[name] = int(item.get("_key", 0) or 0)
    required = {
        attribute_ids.get("jumpDriveConsumptionAmount", 0),
        attribute_ids.get("jumpDriveConsumptionType", 0),
    }
    if 0 in required:
        return []

    hulls: dict[int, dict[str, object]] = {}
    with archive.open(types_member, "r") as source:
        for raw_line in source:
            ensure_not_cancelled()
            if not raw_line.strip():
                continue
            item = json.loads(raw_line.decode("utf-8"))
            group_id = int(item.get("groupID", 0) or 0)
            profile = group_profiles.get(group_id, "")
            if not profile or not bool(item.get("published", True)):
                continue
            name = _localized_name(item.get("name"))
            type_id = int(item.get("_key", 0) or 0)
            if name and type_id > 0:
                hulls[type_id] = {
                    "name": name,
                    "type_id": type_id,
                    "profile_key": profile,
                    "group_name": group_names.get(group_id, ""),
                    "mass": float(item.get("mass", 0.0) or 0.0),
                }

    with archive.open(type_dogma_member, "r") as source:
        for raw_line in source:
            ensure_not_cancelled()
            if not raw_line.strip():
                continue
            item = json.loads(raw_line.decode("utf-8"))
            type_id = int(item.get("_key", 0) or 0)
            hull = hulls.get(type_id)
            if hull is None:
                continue
            values = _dogma_attribute_values(item.get("dogmaAttributes", []))
            consumption = values.get(attribute_ids["jumpDriveConsumptionAmount"], 0.0)
            isotope_id = int(values.get(attribute_ids["jumpDriveConsumptionType"], 0.0) or 0)
            if consumption <= 0 or isotope_id <= 0:
                continue
            hull["consumption_per_ly"] = float(consumption)
            hull["isotope_type_id"] = isotope_id
            hull["isotope_name"] = ISOTOPE_NAMES.get(isotope_id, f"Type {isotope_id}")
            hull["base_range_ly"] = float(
                values.get(attribute_ids.get("jumpDriveRange", 0), 0.0) or 0.0
            )
            hull["portal_mass_factor"] = float(
                values.get(attribute_ids.get("jumpPortalConsumptionMassFactor", 0), 0.0) or 0.0
            )
            group_name = str(hull.get("group_name", "") or "").casefold()
            conduit_units = 0
            if "black ops" in group_name:
                conduit_units = 1000
            elif group_name in {"carrier", "command carrier", "supercarrier"}:
                conduit_units = 3000
            elif "capital industrial" in group_name:
                conduit_units = 5000
            hull["conduit_capable"] = conduit_units > 0
            hull["conduit_units_per_jump"] = conduit_units

    return sorted(
        (hull for hull in hulls.values() if float(hull.get("consumption_per_ly", 0.0) or 0.0) > 0),
        key=lambda item: str(item.get("name", "")).casefold(),
    )


def build_universe_payload(
    archive_path: Path,
    progress: Callable[[int, str], None] | None = None,
    language: str = "en",
    cancelled: Callable[[], bool] | None = None,
) -> dict[str, object]:
    def ensure_not_cancelled() -> None:
        if cancelled and cancelled():
            raise RuntimeError("Universe update cancelled.")

    def report(value: int, text: str) -> None:
        ensure_not_cancelled()
        if progress:
            progress(value, text)

    report(72, translate(language, "progress_read_regions"))
    with zipfile.ZipFile(archive_path, "r") as archive:
        regions_member = _find_member(archive, "mapRegions.jsonl", language)
        systems_member = _find_member(archive, "mapSolarSystems.jsonl", language)
        stargates_member = _find_member(archive, "mapStargates.jsonl", language)

        region_by_id: dict[int, str] = {}
        with archive.open(regions_member, "r") as source:
            for raw_line in source:
                ensure_not_cancelled()
                if not raw_line.strip():
                    continue
                item = json.loads(raw_line.decode("utf-8"))
                region_id = int(item["_key"])
                name = _localized_name(item.get("name"))
                if name:
                    region_by_id[region_id] = name

        report(82, translate(language, "progress_link_systems"))
        systems: dict[str, str] = {}
        system_details: dict[str, dict[str, object]] = {}
        system_name_by_id: dict[int, str] = {}
        with archive.open(systems_member, "r") as source:
            for raw_line in source:
                ensure_not_cancelled()
                if not raw_line.strip():
                    continue
                item = json.loads(raw_line.decode("utf-8"))
                system_id = int(item["_key"])
                # New Eden, wormhole and special systems are accepted; invalid records are skipped.
                if system_id < 30_000_000:
                    continue
                name = _localized_name(item.get("name"))
                region_name = region_by_id.get(int(item.get("regionID", 0)), "")
                if name and region_name:
                    normalized_name = name.upper()
                    systems[normalized_name] = region_name
                    position = item.get("position", {})
                    if not isinstance(position, dict):
                        position = {}
                    system_details[normalized_name] = {
                        "id": system_id,
                        "region": region_name,
                        "position": [
                            float(position.get("x", 0.0)),
                            float(position.get("y", 0.0)),
                            float(position.get("z", 0.0)),
                        ],
                        "security": float(item.get("securityStatus", 0.0)),
                    }
                    system_name_by_id[system_id] = normalized_name

        report(89, translate(language, "progress_link_stargates"))
        stargates: dict[str, set[str]] = {}
        with archive.open(stargates_member, "r") as source:
            for raw_line in source:
                ensure_not_cancelled()
                if not raw_line.strip():
                    continue
                item = json.loads(raw_line.decode("utf-8"))
                origin_name = system_name_by_id.get(int(item.get("solarSystemID", 0)), "")
                destination = item.get("destination", {})
                destination_id = (
                    int(destination.get("solarSystemID", 0))
                    if isinstance(destination, dict) else 0
                )
                destination_name = system_name_by_id.get(destination_id, "")
                if origin_name and destination_name:
                    stargates.setdefault(origin_name, set()).add(destination_name)
                    stargates.setdefault(destination_name, set()).add(origin_name)

        report(93, translate(language, "progress_link_systems"))
        jump_ships = _extract_jump_ships(archive, language, ensure_not_cancelled)

    report(95, translate(language, "progress_saving"))
    return {
        "metadata": {
            "source": SDE_URL,
            "updated_at": datetime.now(timezone.utc).isoformat(),
            "region_count": len(region_by_id),
            "system_count": len(systems),
            "stargate_system_count": len(stargates),
            "jump_ship_count": len(jump_ships),
        },
        "regions": sorted(set(region_by_id.values()), key=str.casefold),
        "systems": dict(sorted(systems.items())),
        "system_details": dict(sorted(system_details.items())),
        "stargates": {
            name: sorted(destinations)
            for name, destinations in sorted(stargates.items())
        },
        "jump_ships": jump_ships,
    }


def download_and_build_universe(
    target_path: Path,
    progress: Callable[[int, str], None] | None = None,
    language: str = "en",
    cancelled: Callable[[], bool] | None = None,
) -> dict[str, object]:
    def ensure_not_cancelled() -> None:
        if cancelled and cancelled():
            raise RuntimeError("Universe update cancelled.")

    def report(value: int, text: str) -> None:
        ensure_not_cancelled()
        if progress:
            progress(value, text)

    try:
        with app_temporary_directory("pea_sde_") as temp_dir:
            archive_path = temp_dir / "eve_sde.zip"
            report(1, translate(language, "progress_connecting"))
            with requests.get(
                SDE_URL,
                stream=True,
                timeout=(20, 180),
                headers={"User-Agent": USER_AGENT},
                allow_redirects=True,
            ) as response:
                response.raise_for_status()
                total = int(response.headers.get("content-length", 0) or 0)
                downloaded = 0
                with archive_path.open("wb") as destination:
                    for chunk in response.iter_content(chunk_size=1024 * 1024):
                        ensure_not_cancelled()
                        if not chunk:
                            continue
                        destination.write(chunk)
                        downloaded += len(chunk)
                        if total:
                            percent = min(70, int(downloaded / total * 70))
                            report(percent, translate(language, "progress_downloading", mb=downloaded / 1024 / 1024))
            payload = build_universe_payload(
                archive_path,
                progress=progress,
                language=language,
                cancelled=cancelled,
            )
            target_path.parent.mkdir(parents=True, exist_ok=True)
            temporary_target = target_path.with_suffix(".tmp")
            temporary_target.write_text(
                json.dumps(payload, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            temporary_target.replace(target_path)
            report(100, translate(language, "progress_done"))
            return payload
    except (OSError, ValueError):
        LOGGER.exception("PEARL universe update failed or temp cleanup was refused")
        raise
