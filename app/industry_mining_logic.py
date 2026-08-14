from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Callable, Iterable, Mapping

from .industry_data import ReprocessingSource


@dataclass(frozen=True)
class MiningPlanRow:
    source_type_id: int
    name: str
    variant_name: str
    resource_kind: str
    availability: str
    availability_note: str
    portion_size: int
    volume: float
    yield_fraction: float
    owned_units: int
    used_owned_units: int
    mine_units: int
    owned_batches: int
    mine_batches: int
    outputs: tuple[tuple[int, int], ...]
    satisfied_outputs: tuple[tuple[int, int], ...]


@dataclass(frozen=True)
class MiningPlan:
    rows: tuple[MiningPlanRow, ...]
    remaining_materials: tuple[tuple[int, int], ...]


# Families intentionally list only normal mineable ore/ice.  Modules, charges,
# deployables and the Catalyst "erratic ore" mechanic must never enter the
# normal mining planner merely because they can be reprocessed into minerals.
ASTEROID_FAMILIES = (
    "Dark Ochre",
    "Veldspar", "Scordite", "Pyroxeres", "Plagioclase",
    "Omber", "Kernite", "Jaspet", "Hemorphite", "Hedbergite",
    "Gneiss", "Crokite", "Bistot", "Arkonor", "Spodumain", "Mercoxit",
    "Bezdnacine", "Rakovene", "Talassonite",
    "Mordunium", "Ytirium", "Eifyrium", "Ducinium",
    "Kylixium", "Griemeer", "Hezorime", "Ueganite", "Nocxite",
)
MOON_FAMILIES = (
    "Bitumens", "Coesite", "Sylvite", "Zeolites",
    "Cobaltite", "Euxenite", "Scheelite", "Titanite",
    "Chromite", "Otavite", "Sperrylite", "Vanadinite",
    "Carnotite", "Cinnabar", "Pollucite", "Zircon",
    "Loparite", "Monazite", "Xenotime", "Ytterbite",
)
ICE_FAMILIES = (
    "Clear Icicle", "White Glaze", "Blue Ice", "Glacial Mass",
    "Glare Crust", "Dark Glitter", "Gelidus", "Krystallos",
)
ALL_FAMILIES = tuple(sorted(ASTEROID_FAMILIES + MOON_FAMILIES + ICE_FAMILIES, key=len, reverse=True))

EXCLUDED_SOURCE_TERMS = (
    "prismaticite",
    "unrefined",
)

MOON_SKILL_FAMILIES: dict[str, tuple[str, ...]] = {
    "Ubiquitous Moon Ore Processing": ("bitumens", "coesite", "sylvite", "zeolites"),
    "Common Moon Ore Processing": ("cobaltite", "euxenite", "scheelite", "titanite"),
    "Uncommon Moon Ore Processing": ("chromite", "otavite", "sperrylite", "vanadinite"),
    "Rare Moon Ore Processing": ("carnotite", "cinnabar", "pollucite", "zircon"),
    "Exceptional Moon Ore Processing": ("loparite", "monazite", "xenotime", "ytterbite"),
}

ASTEROID_SKILL_FAMILIES: dict[str, tuple[str, ...]] = {
    # Current grouped Resource Processing skills. Keep the families here in one
    # place because both the mining planner and the ESI skill lookup use them.
    "Simple Ore Processing": ("veldspar", "scordite", "pyroxeres", "plagioclase", "mordunium"),
    "Coherent Ore Processing": ("omber", "kernite", "jaspet", "hemorphite", "hedbergite", "ytirium", "griemeer", "nocxite"),
    "Variegated Ore Processing": ("gneiss", "dark ochre", "crokite", "kylixium"),
    "Complex Ore Processing": ("arkonor", "bistot", "spodumain", "eifyrium", "ducinium", "hezorime", "ueganite"),
    "Mercoxit Ore Processing": ("mercoxit",),
    "Abyssal Ore Processing": ("bezdnacine", "rakovene", "talassonite"),
}

# Broad security-space availability.  Special means an anomaly/site rather than
# a dependable normal belt/deposit.  The UI can therefore distinguish a normal
# regional choice from an exceptional one without pretending the exact system
# is guaranteed to contain that ore at this moment.
ASTEROID_COMMON: dict[str, set[str]] = {
    "high": {"Veldspar", "Scordite", "Pyroxeres", "Plagioclase"},
    "low": {"Pyroxeres", "Omber", "Kernite", "Jaspet", "Hemorphite", "Hedbergite"},
    # Veldspar and Spodumain are not normal null-sec belt ores.  Null planning
    # should therefore prefer the predictable ores below and expose Tritanium
    # as an outside/salvage-loot acquisition instead of inventing a rare rock.
    "null": {"Pyroxeres", "Kernite", "Bistot", "Arkonor", "Mercoxit"},
    "wormhole": {"Arkonor", "Bistot", "Gneiss", "Kernite", "Omber", "Pyroxeres"},
    "pochven": {"Bezdnacine", "Rakovene", "Talassonite"},
}
ASTEROID_SPECIAL: dict[str, set[str]] = {
    "high": {"Dark Ochre", "Crokite"},
    "low": {"Gneiss", "Dark Ochre", "Crokite"},
    "null": {"Dark Ochre", "Crokite", "Kylixium", "Griemeer", "Hezorime", "Ueganite", "Nocxite", "Spodumain"},
    "wormhole": {"Dark Ochre", "Crokite"},
    "pochven": {"Mercoxit", "Spodumain"},
}

# These are deliberately never picked by the automatic planner. Border/A0 ores
# are infrequent anomaly sources and Spodumain is no longer a dependable null
# belt source. They may remain in the SDE/variant browser, but the default plan
# stays deterministic and predictable.
AUTO_AVOID_FAMILIES = {"Ducinium", "Eifyrium", "Mordunium", "Ytirium", "Spodumain"}

R4_MOON = {"Bitumens", "Coesite", "Sylvite", "Zeolites"}
FACTION_ICE = {"Clear Icicle", "White Glaze", "Blue Ice", "Glacial Mass"}


def source_family_name(source: ReprocessingSource) -> str:
    text = f"{source.group_name} {source.name}".casefold()
    for family in ALL_FAMILIES:
        if family.casefold() in text:
            return family
    return ""


def is_normal_mining_source(source: ReprocessingSource) -> bool:
    # SDE Category Asteroid is the important hard boundary which excludes the
    # modules/charges that caused the 0.9.6 false mining rows.
    if source.category_name.strip().casefold() != "asteroid":
        return False
    text = f"{source.name} {source.group_name}".casefold()
    if any(term in text for term in EXCLUDED_SOURCE_TERMS):
        return False
    return bool(source_family_name(source))


def classify_source(source: ReprocessingSource) -> str:
    if not is_normal_mining_source(source):
        return ""
    family = source_family_name(source)
    if family in MOON_FAMILIES:
        return "moon"
    if family in ICE_FAMILIES:
        return "ice"
    if family in ASTEROID_FAMILIES:
        return "asteroid"
    return ""


def processing_skill_name(source: ReprocessingSource) -> str | None:
    kind = classify_source(source)
    text = source_family_name(source).casefold()
    if kind == "ice":
        return "Ice Processing"
    if kind == "moon":
        for skill, names in MOON_SKILL_FAMILIES.items():
            if any(name in text for name in names):
                return skill
        return None
    if kind == "asteroid":
        for skill, names in ASTEROID_SKILL_FAMILIES.items():
            if any(name in text for name in names):
                return skill
    return None


def source_availability(source: ReprocessingSource, selected_space: str) -> tuple[str, str]:
    selected_space = str(selected_space or "all").strip().casefold()
    if selected_space in {"", "all"}:
        return "common", ""
    family = source_family_name(source)
    kind = classify_source(source)
    if not family or not kind:
        return "external", "not-mining-source"
    if kind == "asteroid":
        if family in ASTEROID_COMMON.get(selected_space, set()):
            return "common", ""
        if family in ASTEROID_SPECIAL.get(selected_space, set()):
            return "special", "special-site"
        return "external", "outside-selected-space"
    if kind == "moon":
        if selected_space in {"low", "null"}:
            return "common", ""
        if selected_space in {"high", "wormhole"} and family in R4_MOON:
            return "common", ""
        return "external", "outside-selected-space"
    if kind == "ice":
        if selected_space == "high":
            return ("common", "") if family in FACTION_ICE else ("external", "outside-selected-space")
        if selected_space == "low":
            return ("common", "") if family in FACTION_ICE | {"Glare Crust", "Dark Glitter"} else ("external", "outside-selected-space")
        if selected_space == "null":
            return "common", ""
        if selected_space == "wormhole":
            return "special", "shattered-wormhole-only"
        if selected_space == "pochven":
            return ("special", "former-ice-system") if family in FACTION_ICE else ("external", "outside-selected-space")
    return "external", "outside-selected-space"


def spaces_for_source(source: ReprocessingSource) -> tuple[str, ...]:
    values: list[str] = []
    for space in ("high", "low", "null", "wormhole", "pochven"):
        status, _note = source_availability(source, space)
        if status in {"common", "special"}:
            values.append(space)
    return tuple(values)


def reprocessing_yield(
    *,
    base_pct: float,
    rig_modifier_pct: float,
    security_multiplier: float,
    structure_modifier: float,
    reprocessing_level: int,
    efficiency_level: int,
    ore_processing_level: int,
    implant_modifier: float,
) -> float:
    """Return EVE reprocessing yield as a 0..1 fraction."""
    value = (
        ((float(base_pct) + float(rig_modifier_pct)) / 100.0)
        * max(0.0, float(security_multiplier))
        * (1.0 + max(0.0, float(structure_modifier)))
        * (1.0 + max(0, int(reprocessing_level)) * 0.03)
        * (1.0 + max(0, int(efficiency_level)) * 0.02)
        * (1.0 + max(0, int(ore_processing_level)) * 0.02)
        * (1.0 + max(0.0, float(implant_modifier)))
    )
    return max(0.0, min(1.0, value))


def gas_decompression_efficiency(structure_type: str, skill_level: int) -> float:
    """Compressed-gas usable fraction after decompression.

    Base is 80%, Athanor adds 4 percentage points, Tatara 10, and Gas
    Decompression Efficiency adds 1 point per trained level.
    """
    structure = str(structure_type or "").strip().casefold()
    structure_bonus = 0.10 if structure == "tatara" else 0.04 if structure == "athanor" else 0.0
    return max(0.0, min(0.95, 0.80 + structure_bonus + 0.01 * max(0, min(5, int(skill_level)))))


def effective_outputs(source: ReprocessingSource, yield_fraction: float) -> dict[int, int]:
    result: dict[int, int] = {}
    for material_type_id, perfect_quantity in source.outputs:
        actual = int(math.floor(max(0, int(perfect_quantity)) * max(0.0, float(yield_fraction)) + 1e-12))
        if actual > 0:
            result[int(material_type_id)] = actual
    return result


def variants_by_family(sources: Iterable[ReprocessingSource]) -> dict[str, tuple[ReprocessingSource, ...]]:
    groups: dict[str, list[ReprocessingSource]] = {}
    for source in sources:
        if not is_normal_mining_source(source):
            continue
        family = source_family_name(source)
        groups.setdefault(family, []).append(source)
    return {
        family: tuple(sorted(values, key=lambda item: ("compressed" in item.name.casefold(), len(item.name), item.name.casefold())))
        for family, values in groups.items()
    }


def _choose_family_source(
    family_sources: Iterable[ReprocessingSource],
    override_type_id: int,
) -> ReprocessingSource | None:
    values = [item for item in family_sources if "compressed" not in item.name.casefold()]
    if not values:
        values = list(family_sources)
    if not values:
        return None
    if override_type_id > 0:
        chosen = next((item for item in values if int(item.type_id) == int(override_type_id)), None)
        if chosen is not None:
            return chosen
    # Prefer the literal base ore name.  Otherwise shortest is the safest SDE
    # fallback for families whose higher-yield grades add a prefix/adjective.
    family = source_family_name(values[0])
    exact = next((item for item in values if item.name.strip().casefold() == family.casefold()), None)
    return exact or min(values, key=lambda item: (len(item.name), item.name.casefold()))


def build_mining_plan(
    requirements: Mapping[int, int],
    sources: Iterable[ReprocessingSource],
    owned_quantities: Mapping[int, int],
    yield_for_source: Callable[[ReprocessingSource], float],
    *,
    material_kinds: Mapping[int, str] | None = None,
    selected_space: str = "all",
    variant_overrides: Mapping[str, int] | None = None,
    progress: Callable[[int], None] | None = None,
) -> MiningPlan:
    source_list = [source for source in sources if is_normal_mining_source(source)]
    families = variants_by_family(source_list)
    overrides = {str(key): int(value) for key, value in (variant_overrides or {}).items()}
    kind_map = {int(key): str(value) for key, value in (material_kinds or {}).items()}
    all_remaining: dict[int, int] = {}
    result_rows: list[MiningPlanRow] = []
    kind_sequence = ("asteroid", "moon", "ice")

    def target_kind(material_id: int) -> str:
        value = kind_map.get(int(material_id), "asteroid")
        return {"mineral": "asteroid", "asteroid": "asteroid", "moon": "moon", "ice": "ice"}.get(value, "asteroid")

    for kind_index, kind in enumerate(kind_sequence):
        deficits = {
            int(key): max(0, int(value))
            for key, value in requirements.items()
            if int(value) > 0 and target_kind(int(key)) == kind
        }
        if not deficits:
            if progress:
                progress(int((kind_index + 1) * 100 / len(kind_sequence)))
            continue

        kind_sources = [source for source in source_list if classify_source(source) == kind]
        selected_sources: dict[str, ReprocessingSource] = {}
        for family, values in families.items():
            if not values or classify_source(values[0]) != kind:
                continue
            chosen = _choose_family_source(values, overrides.get(family, 0))
            if chosen is not None:
                selected_sources[family] = chosen

        row_state: dict[str, dict[str, object]] = {}

        def outputs(source: ReprocessingSource) -> dict[int, int]:
            return effective_outputs(source, yield_for_source(source))

        def useful_output(source: ReprocessingSource) -> dict[int, int]:
            return {mid: qty for mid, qty in outputs(source).items() if deficits.get(mid, 0) > 0 and qty > 0}

        def useful_score(source: ReprocessingSource) -> float:
            produced = useful_output(source)
            if not produced:
                return 0.0
            coverage = sum(min(deficits[mid], qty) / max(1, deficits[mid]) for mid, qty in produced.items())
            batch_volume = max(0.001, float(source.volume) * max(1, int(source.portion_size)))
            return coverage / batch_volume

        def row_for(source: ReprocessingSource) -> dict[str, object]:
            family = source_family_name(source)
            chosen = selected_sources.get(family, source)
            return row_state.setdefault(family, {
                "source": chosen,
                "owned_units": sum(max(0, int(owned_quantities.get(item.type_id, 0))) for item in families.get(family, ())),
                "used_owned_units": 0,
                "owned_batches": 0,
                "mine_batches": 0,
                "satisfied": {},
            })

        def apply_batches(source: ReprocessingSource, batches: int, *, owned: bool) -> None:
            if batches <= 0:
                return
            produced = outputs(source)
            entry = row_for(source)
            satisfied = entry["satisfied"]
            assert isinstance(satisfied, dict)
            for material_id, quantity in produced.items():
                before = max(0, int(deficits.get(material_id, 0)))
                if before <= 0:
                    continue
                reduction = min(before, int(quantity) * int(batches))
                deficits[material_id] = before - reduction
                if reduction > 0:
                    satisfied[material_id] = int(satisfied.get(material_id, 0)) + reduction
            if owned:
                entry["owned_batches"] = int(entry["owned_batches"]) + int(batches)
                entry["used_owned_units"] = int(entry["used_owned_units"]) + int(batches) * max(1, int(source.portion_size))
            else:
                entry["mine_batches"] = int(entry["mine_batches"]) + int(batches)

        # Use ore already present in inventory before asking the user to mine.
        owned_candidates: list[tuple[float, ReprocessingSource, int]] = []
        for source in kind_sources:
            if source_family_name(source) in AUTO_AVOID_FAMILIES:
                continue
            available_batches = max(0, int(owned_quantities.get(source.type_id, 0))) // max(1, int(source.portion_size))
            if available_batches <= 0:
                continue
            score = useful_score(source)
            if score > 0:
                owned_candidates.append((score, source, available_batches))
        for _score, source, available_batches in sorted(owned_candidates, key=lambda item: item[0], reverse=True):
            produced = useful_output(source)
            if not produced:
                continue
            needed = max(
                1,
                max(int(math.ceil(deficits[mid] / qty)) for mid, qty in produced.items() if deficits.get(mid, 0) > 0),
            )
            apply_batches(source, min(available_batches, needed), owned=True)
            if not any(deficits.values()):
                break

        guard = 0
        while any(deficits.values()):
            guard += 1
            if guard > 5000:
                break
            candidates: list[tuple[int, float, ReprocessingSource]] = []
            for family, source in selected_sources.items():
                if source_family_name(source) in AUTO_AVOID_FAMILIES:
                    continue
                score = useful_score(source)
                if score <= 0:
                    continue
                availability, _note = source_availability(source, selected_space)
                # Special/rare anomalies are reference-only. Prefer a common
                # local source, otherwise an external predictable source that
                # can be flagged in the UI with an acquisition suggestion.
                if availability == "special":
                    continue
                rank = {"common": 0, "external": 1}.get(availability, 1)
                candidates.append((rank, score, source))
            if not candidates:
                break
            best_rank = min(item[0] for item in candidates)
            allowed = [item for item in candidates if item[0] == best_rank]
            _rank, _score, source = max(allowed, key=lambda item: item[1])
            produced = useful_output(source)
            if not produced:
                break
            # Mine until at least one currently-needed output is satisfied, then
            # reconsider the remaining mix. This keeps the greedy plan stable and
            # avoids huge overshoots in multi-mineral ores.
            batches = max(1, min(int(math.ceil(deficits[mid] / qty)) for mid, qty in produced.items() if deficits.get(mid, 0) > 0))
            apply_batches(source, batches, owned=False)

        for family, entry in row_state.items():
            source = entry["source"]
            assert isinstance(source, ReprocessingSource)
            owned_batches = int(entry["owned_batches"])
            mine_batches = int(entry["mine_batches"])
            availability, note = source_availability(source, selected_space)
            result_rows.append(MiningPlanRow(
                source_type_id=int(source.type_id),
                name=family,
                variant_name=source.name,
                resource_kind=kind,
                availability=availability,
                availability_note=note,
                portion_size=max(1, int(source.portion_size)),
                volume=max(0.0, float(source.volume)),
                yield_fraction=float(yield_for_source(source)),
                owned_units=int(entry["owned_units"]),
                used_owned_units=int(entry["used_owned_units"]),
                mine_units=mine_batches * max(1, int(source.portion_size)),
                owned_batches=owned_batches,
                mine_batches=mine_batches,
                outputs=tuple(sorted(outputs(source).items())),
                satisfied_outputs=tuple(sorted((int(mid), int(qty)) for mid, qty in dict(entry["satisfied"]).items() if int(qty) > 0)),
            ))

        for material_id, quantity in deficits.items():
            if quantity > 0:
                all_remaining[material_id] = all_remaining.get(material_id, 0) + quantity
        if progress:
            progress(int((kind_index + 1) * 100 / len(kind_sequence)))

    result_rows.sort(key=lambda row: (kind_sequence.index(row.resource_kind), row.availability == "external", row.name.casefold()))
    return MiningPlan(
        rows=tuple(result_rows),
        remaining_materials=tuple(sorted((mid, qty) for mid, qty in all_remaining.items() if qty > 0)),
    )
