from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Iterable, Mapping


@dataclass(frozen=True)
class JumpShip:
    """Fuel-relevant static data for one jump-capable hull.

    ``consumption_per_ly`` comes from the official SDE dogma attribute
    ``jumpDriveConsumptionAmount`` when the universe database has been updated.
    The bundled catalog includes current class/hull fallback values so every
    supported selector works offline; refreshed SDE records replace them.
    """

    name: str
    type_id: int
    profile_key: str
    isotope_type_id: int
    isotope_name: str
    consumption_per_ly: float
    conduit_capable: bool = False
    conduit_units_per_jump: int = 0
    bridge_capable: bool = False


# Backwards-compatible name used by older tests/imports.
BlackOpsShip = JumpShip


ISOTOPE_NAMES: dict[int, str] = {
    16274: "Helium Isotopes",
    17887: "Oxygen Isotopes",
    17888: "Nitrogen Isotopes",
    17889: "Hydrogen Isotopes",
}


def _ship(
    name: str,
    type_id: int,
    profile_key: str,
    isotope_type_id: int,
    consumption_per_ly: float = 0.0,
    *,
    conduit_capable: bool = False,
    conduit_units_per_jump: int = 0,
    bridge_capable: bool = False,
) -> JumpShip:
    return JumpShip(
        name=name,
        type_id=type_id,
        profile_key=profile_key,
        isotope_type_id=isotope_type_id,
        isotope_name=ISOTOPE_NAMES.get(isotope_type_id, f"Type {isotope_type_id}"),
        consumption_per_ly=float(consumption_per_ly),
        conduit_capable=bool(conduit_capable),
        conduit_units_per_jump=max(0, int(conduit_units_per_jump)),
        bridge_capable=bool(bridge_capable),
    )


# Built-in values keep every supported hull immediately usable offline. Current
# SDE records replace matching type IDs whenever UniverseDatabase is updated.
BLACK_OPS_SHIPS: dict[str, JumpShip] = {
    "Redeemer": _ship("Redeemer", 22428, "black_ops", 16274, 700.0, conduit_capable=True, conduit_units_per_jump=1000, bridge_capable=True),
    "Sin": _ship("Sin", 22430, "black_ops", 17887, 700.0, conduit_capable=True, conduit_units_per_jump=1000, bridge_capable=True),
    "Widow": _ship("Widow", 22436, "black_ops", 17888, 700.0, conduit_capable=True, conduit_units_per_jump=1000, bridge_capable=True),
    "Panther": _ship("Panther", 22440, "black_ops", 17889, 700.0, conduit_capable=True, conduit_units_per_jump=1000, bridge_capable=True),
    "Marshal": _ship("Marshal", 44996, "black_ops", 16274, 700.0, conduit_capable=True, conduit_units_per_jump=1000, bridge_capable=True),
}


# Type IDs merge these fallbacks with exact SDE records. The resolved base
# consumption remains read-only in the UI; user adjustments belong to skills
# and per-isotope market prices rather than per-hull overrides.
FALLBACK_JUMP_SHIPS: dict[str, JumpShip] = {
    **BLACK_OPS_SHIPS,
    # Carriers
    "Archon": _ship("Archon", 23757, "carrier_dread_fax", 16274, 3000.0, conduit_capable=True, conduit_units_per_jump=3000),
    "Chimera": _ship("Chimera", 23915, "carrier_dread_fax", 17888, 3000.0, conduit_capable=True, conduit_units_per_jump=3000),
    "Thanatos": _ship("Thanatos", 23911, "carrier_dread_fax", 17887, 3000.0, conduit_capable=True, conduit_units_per_jump=3000),
    "Nidhoggur": _ship("Nidhoggur", 24483, "carrier_dread_fax", 17889, 3000.0, conduit_capable=True, conduit_units_per_jump=3000),
    # Command carriers
    "Salvation": _ship("Salvation", 92822, "command_carrier", 16274, 7500.0, conduit_capable=True, conduit_units_per_jump=3000),
    "Simurgh": _ship("Simurgh", 92823, "command_carrier", 17888, 7500.0, conduit_capable=True, conduit_units_per_jump=3000),
    "Gaia": _ship("Gaia", 92824, "command_carrier", 17887, 7500.0, conduit_capable=True, conduit_units_per_jump=3000),
    "Ymir": _ship("Ymir", 92825, "command_carrier", 17889, 7500.0, conduit_capable=True, conduit_units_per_jump=3000),
    # Dreadnoughts
    "Revelation": _ship("Revelation", 19720, "carrier_dread_fax", 16274, 3000.0),
    "Phoenix": _ship("Phoenix", 19726, "carrier_dread_fax", 17888, 3000.0),
    "Moros": _ship("Moros", 19724, "carrier_dread_fax", 17887, 3000.0),
    "Naglfar": _ship("Naglfar", 19722, "carrier_dread_fax", 17889, 3000.0),
    "Zirnitra": _ship("Zirnitra", 52907, "carrier_dread_fax", 17887, 3000.0),
    # Force auxiliaries
    "Apostle": _ship("Apostle", 37604, "carrier_dread_fax", 16274, 3000.0),
    "Minokawa": _ship("Minokawa", 37605, "carrier_dread_fax", 17888, 3000.0),
    "Ninazu": _ship("Ninazu", 37606, "carrier_dread_fax", 17887, 3000.0),
    "Lif": _ship("Lif", 37607, "carrier_dread_fax", 17889, 3000.0),
    # Supercarriers
    "Aeon": _ship("Aeon", 23919, "super_titan", 16274, 3000.0, conduit_capable=True, conduit_units_per_jump=3000),
    "Wyvern": _ship("Wyvern", 23917, "super_titan", 17888, 3000.0, conduit_capable=True, conduit_units_per_jump=3000),
    "Nyx": _ship("Nyx", 23913, "super_titan", 17887, 3000.0, conduit_capable=True, conduit_units_per_jump=3000),
    "Hel": _ship("Hel", 22852, "super_titan", 17889, 3000.0, conduit_capable=True, conduit_units_per_jump=3000),
    # Titans
    "Avatar": _ship("Avatar", 11567, "super_titan", 16274, 3000.0, bridge_capable=True),
    "Leviathan": _ship("Leviathan", 3764, "super_titan", 17888, 3000.0, bridge_capable=True),
    "Erebus": _ship("Erebus", 671, "super_titan", 17887, 3000.0, bridge_capable=True),
    "Ragnarok": _ship("Ragnarok", 23773, "super_titan", 17889, 3000.0, bridge_capable=True),
    # Jump freighters and capital industrial
    "Ark": _ship("Ark", 28850, "jump_freighter_rorqual", 16274, 8800.0),
    "Rhea": _ship("Rhea", 28844, "jump_freighter_rorqual", 17888, 10000.0),
    "Anshar": _ship("Anshar", 28848, "jump_freighter_rorqual", 17887, 9400.0),
    "Nomad": _ship("Nomad", 28846, "jump_freighter_rorqual", 17889, 8200.0),
    "Rorqual": _ship("Rorqual", 28352, "jump_freighter_rorqual", 17887, 4000.0, conduit_capable=True, conduit_units_per_jump=5000),
}


# Every current Black Ops has an official jumpDriveConsumptionAmount of 700
# isotope units per LY before Jump Fuel Conservation. A conduit activation is a
# separate flat charge per jump.
BLACK_OPS_JUMP_UNITS_PER_LY = 700.0
CONDUIT_UNITS_PER_JUMP = 1000
MAX_CONDUIT_PASSENGERS = 30

# Editable starting prices. They are not treated as live market quotations.
DEFAULT_ISOTOPE_PRICES: dict[int, float] = {
    16274: 850.0,
    17887: 850.0,
    17888: 850.0,
    17889: 850.0,
}


@dataclass(frozen=True)
class FuelEstimate:
    ship: JumpShip
    jump_fuel_conservation_level: int
    jump_freighters_level: int
    passenger_count: int
    total_light_years: float
    jump_units: int
    conduit_units: int
    total_units: int
    isotope_price: float | None
    estimated_cost_isk: float | None
    consumption_per_ly: float


def _conduit_defaults(profile_key: str, group_name: str = "") -> tuple[bool, int]:
    group = str(group_name or "").strip().casefold()
    profile = str(profile_key or "").strip()
    if "black ops" in group or (not group and profile == "black_ops"):
        return True, 1000
    if group in {"carrier", "command carrier", "supercarrier"} or (not group and profile == "command_carrier"):
        return True, 3000
    if "capital industrial" in group:
        return True, 5000
    return False, 0


def jump_ship_from_mapping(value: Mapping[str, object]) -> JumpShip | None:
    try:
        name = str(value.get("name", "") or "").strip()
        type_id = int(value.get("type_id", value.get("typeID", 0)) or 0)
        profile_key = str(value.get("profile_key", "") or "").strip()
        isotope_type_id = int(
            value.get("isotope_type_id", value.get("consumption_type_id", 0)) or 0
        )
        consumption = float(
            value.get("consumption_per_ly", value.get("consumption_amount", 0.0)) or 0.0
        )
    except (TypeError, ValueError):
        return None
    if not name or not profile_key:
        return None
    isotope_name = str(value.get("isotope_name", "") or "").strip()
    if not isotope_name:
        isotope_name = ISOTOPE_NAMES.get(isotope_type_id, f"Type {isotope_type_id}")
    default_conduit, default_conduit_units = _conduit_defaults(
        profile_key, str(value.get("group_name", "") or "")
    )
    return JumpShip(
        name=name,
        type_id=type_id,
        profile_key=profile_key,
        isotope_type_id=isotope_type_id,
        isotope_name=isotope_name,
        consumption_per_ly=max(0.0, consumption),
        conduit_capable=bool(value.get("conduit_capable", default_conduit)),
        conduit_units_per_jump=max(
            0, int(value.get("conduit_units_per_jump", default_conduit_units) or 0)
        ),
        bridge_capable=bool(
            value.get(
                "bridge_capable",
                profile_key == "black_ops"
                or str(value.get("group_name", "") or "").casefold() == "titan",
            )
        ),
    )


def jump_ship_catalog(dynamic_values: object = None) -> dict[str, JumpShip]:
    """Merge bundled names with current SDE-derived profiles."""

    result = dict(FALLBACK_JUMP_SHIPS)
    values: Iterable[object]
    if isinstance(dynamic_values, Mapping):
        values = dynamic_values.values()
    elif isinstance(dynamic_values, list):
        values = dynamic_values
    else:
        values = ()
    by_type = {ship.type_id: name for name, ship in result.items() if ship.type_id > 0}
    for raw in values:
        if not isinstance(raw, Mapping):
            continue
        ship = jump_ship_from_mapping(raw)
        if ship is None:
            continue
        fallback = next((item for item in result.values() if item.type_id == ship.type_id), None)
        if fallback is not None and (
            ship.conduit_units_per_jump <= 0
            or (fallback.bridge_capable and not ship.bridge_capable)
        ):
            use_fallback_conduit = ship.conduit_units_per_jump <= 0
            ship = JumpShip(
                name=ship.name, type_id=ship.type_id, profile_key=ship.profile_key,
                isotope_type_id=ship.isotope_type_id, isotope_name=ship.isotope_name,
                consumption_per_ly=ship.consumption_per_ly,
                conduit_capable=(
                    fallback.conduit_capable if use_fallback_conduit
                    else ship.conduit_capable
                ),
                conduit_units_per_jump=(
                    fallback.conduit_units_per_jump if use_fallback_conduit
                    else ship.conduit_units_per_jump
                ),
                bridge_capable=ship.bridge_capable or fallback.bridge_capable,
            )
        previous_name = by_type.get(ship.type_id)
        if previous_name and previous_name != ship.name:
            result.pop(previous_name, None)
        result[ship.name] = ship
        if ship.type_id > 0:
            by_type[ship.type_id] = ship.name
    return dict(sorted(result.items(), key=lambda item: item[0].casefold()))


def ships_for_profile(profile_key: str, dynamic_values: object = None) -> list[JumpShip]:
    profile = str(profile_key or "").strip()
    return [
        ship for ship in jump_ship_catalog(dynamic_values).values()
        if ship.profile_key == profile
    ]


JUMP_FREIGHTER_TYPE_IDS = frozenset({28850, 28844, 28848, 28846})


def is_jump_freighter(ship: JumpShip | None) -> bool:
    return bool(ship is not None and int(ship.type_id) in JUMP_FREIGHTER_TYPE_IDS)


def estimate_jump_fuel(
    leg_distances_ly: Iterable[float],
    ship: JumpShip,
    jump_fuel_conservation_level: int,
    passenger_count: int = 0,
    isotope_price: float | None = None,
    consumption_per_ly_override: float | None = None,
    jump_freighters_level: int = 0,
) -> FuelEstimate:
    level = max(0, min(5, int(jump_fuel_conservation_level)))
    jf_level = max(0, min(5, int(jump_freighters_level))) if is_jump_freighter(ship) else 0
    passengers = max(0, min(MAX_CONDUIT_PASSENGERS, int(passenger_count)))
    legs = [max(0.0, float(distance)) for distance in leg_distances_ly]
    consumption = (
        float(consumption_per_ly_override)
        if consumption_per_ly_override is not None
        else float(ship.consumption_per_ly)
    )
    if consumption <= 0:
        raise ValueError(f"Fuel consumption data is unavailable for {ship.name}")
    # Jump Fuel Conservation applies to every jump-drive hull. Jump Freighters
    # receive a second 10% fuel-need reduction per Jump Freighters skill level.
    # The two reductions are independent modifiers, so they multiply.
    skill_factor = (1.0 - 0.10 * level) * (1.0 - 0.10 * jf_level)
    jump_units = sum(math.ceil(distance * consumption * skill_factor) for distance in legs)
    conduit_units = (
        sum(max(0, int(ship.conduit_units_per_jump or CONDUIT_UNITS_PER_JUMP)) for distance in legs if distance > 0)
        if passengers > 0 and ship.conduit_capable
        else 0
    )
    total_units = jump_units + conduit_units
    valid_price = (
        float(isotope_price)
        if isotope_price is not None and float(isotope_price) >= 0
        else None
    )
    estimated_cost = total_units * valid_price if valid_price is not None else None
    return FuelEstimate(
        ship=ship,
        jump_fuel_conservation_level=level,
        jump_freighters_level=jf_level,
        passenger_count=passengers,
        total_light_years=sum(legs),
        jump_units=jump_units,
        conduit_units=conduit_units,
        total_units=total_units,
        isotope_price=valid_price,
        estimated_cost_isk=estimated_cost,
        consumption_per_ly=consumption,
    )


def estimate_black_ops_fuel(
    leg_distances_ly: Iterable[float],
    ship_name: str,
    jump_fuel_conservation_level: int,
    passenger_count: int,
    isotope_price: float | None = None,
) -> FuelEstimate:
    ship = BLACK_OPS_SHIPS.get(ship_name, BLACK_OPS_SHIPS["Redeemer"])
    return estimate_jump_fuel(
        leg_distances_ly,
        ship,
        jump_fuel_conservation_level,
        passenger_count,
        isotope_price,
    )
