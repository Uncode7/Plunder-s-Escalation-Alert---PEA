from __future__ import annotations


STRUCTURE_PRESETS: dict[str, dict[str, float | str]] = {
    # Citadels can host manufacturing/research services and engineering rigs,
    # but do not receive the Engineering Complex innate industry role bonuses.
    "astrahus": {
        "label": "Astrahus",
        "rig_size": "medium",
        "manufacturing_material_pct": 0.0,
        "manufacturing_time_pct": 0.0,
        "manufacturing_cost_pct": 0.0,
        "reaction_time_pct": 0.0,
        "reprocessing_role_pct": 0.0,
        "reprocessing_base_pct": 50.0,
    },
    "fortizar": {
        "label": "Fortizar",
        "rig_size": "large",
        "manufacturing_material_pct": 0.0,
        "manufacturing_time_pct": 0.0,
        "manufacturing_cost_pct": 0.0,
        "reaction_time_pct": 0.0,
        "reprocessing_role_pct": 0.0,
        "reprocessing_base_pct": 50.0,
    },
    "keepstar": {
        "label": "Keepstar",
        "rig_size": "x-large",
        "manufacturing_material_pct": 0.0,
        "manufacturing_time_pct": 0.0,
        "manufacturing_cost_pct": 0.0,
        "reaction_time_pct": 0.0,
        "reprocessing_role_pct": 0.0,
        "reprocessing_base_pct": 50.0,
    },
    "npc": {
        "label": "NPC Station",
        "rig_size": "none",
        "manufacturing_material_pct": 0.0,
        "manufacturing_time_pct": 0.0,
        "manufacturing_cost_pct": 0.0,
        "reaction_time_pct": 0.0,
        "reprocessing_role_pct": 0.0,
        "reprocessing_base_pct": 50.0,
    },
    "raitaru": {
        "label": "Raitaru",
        "rig_size": "medium",
        "manufacturing_material_pct": 1.0,
        "manufacturing_time_pct": 15.0,
        "manufacturing_cost_pct": 3.0,
        "reaction_time_pct": 0.0,
        "reprocessing_role_pct": 0.0,
        "reprocessing_base_pct": 50.0,
    },
    "azbel": {
        "label": "Azbel",
        "rig_size": "large",
        "manufacturing_material_pct": 1.0,
        "manufacturing_time_pct": 20.0,
        "manufacturing_cost_pct": 4.0,
        "reaction_time_pct": 0.0,
        "reprocessing_role_pct": 0.0,
        "reprocessing_base_pct": 50.0,
    },
    "sotiyo": {
        "label": "Sotiyo",
        "rig_size": "x-large",
        "manufacturing_material_pct": 1.0,
        "manufacturing_time_pct": 30.0,
        "manufacturing_cost_pct": 5.0,
        "reaction_time_pct": 0.0,
        "reprocessing_role_pct": 0.0,
        "reprocessing_base_pct": 50.0,
    },
    "athanor": {
        "label": "Athanor",
        "rig_size": "medium",
        "manufacturing_material_pct": 0.0,
        "manufacturing_time_pct": 0.0,
        "manufacturing_cost_pct": 0.0,
        "reaction_time_pct": 0.0,
        # Upwell reprocessing structure modifier (Sm), not a flat yield.
        "reprocessing_role_pct": 2.0,
        "reprocessing_base_pct": 50.0,
    },
    "tatara": {
        "label": "Tatara",
        "rig_size": "large",
        "manufacturing_material_pct": 0.0,
        "manufacturing_time_pct": 0.0,
        "manufacturing_cost_pct": 0.0,
        "reaction_time_pct": 25.0,
        "reprocessing_role_pct": 5.5,
        "reprocessing_base_pct": 50.0,
    },
    "custom": {
        "label": "Custom",
        "rig_size": "any",
        "manufacturing_material_pct": 0.0,
        "manufacturing_time_pct": 0.0,
        "manufacturing_cost_pct": 0.0,
        "reaction_time_pct": 0.0,
        "reprocessing_role_pct": 0.0,
        "reprocessing_base_pct": 50.0,
    },
}

# Structure rig bonuses are stored at their base High-sec value.  Security
# multipliers are applied exactly once by rig_effective_bonus().  T2 engineering
# rigs use 120% of the T1 material/time bonus.  Reprocessing rigs are special:
# T1 contributes Rm=1 and T2 contributes Rm=3 before the refinery security
# multiplier (1.00 / 1.06 / 1.12).
RIG_PRESETS: dict[str, dict[str, object]] = {
    # Medium engineering rigs.
    "m-ammunition-me-i": {"name": "Standup M-Set Ammunition Manufacturing Material Efficiency I", "size": "medium", "scope": "equipment", "manufacturing_material_pct": 2.0, "security_family": "manufacturing"},
    "m-ammunition-te-i": {"name": "Standup M-Set Ammunition Manufacturing Time Efficiency I", "size": "medium", "scope": "equipment", "manufacturing_time_pct": 20.0, "security_family": "manufacturing"},
    "m-drone-fighter-me-i": {"name": "Standup M-Set Drone and Fighter Manufacturing Material Efficiency I", "size": "medium", "scope": "equipment", "manufacturing_material_pct": 2.0, "security_family": "manufacturing"},
    "m-drone-fighter-te-i": {"name": "Standup M-Set Drone and Fighter Manufacturing Time Efficiency I", "size": "medium", "scope": "equipment", "manufacturing_time_pct": 20.0, "security_family": "manufacturing"},
    "m-equipment-me-i": {"name": "Standup M-Set Equipment Manufacturing Material Efficiency I", "size": "medium", "scope": "equipment", "manufacturing_material_pct": 2.0, "security_family": "manufacturing"},
    "m-equipment-te-i": {"name": "Standup M-Set Equipment Manufacturing Time Efficiency I", "size": "medium", "scope": "equipment", "manufacturing_time_pct": 20.0, "security_family": "manufacturing"},
    "m-advanced-component-me-i": {"name": "Standup M-Set Advanced Component Manufacturing Material Efficiency I", "size": "medium", "scope": "advanced_component", "manufacturing_material_pct": 2.0, "security_family": "manufacturing"},
    "m-advanced-component-te-i": {"name": "Standup M-Set Advanced Component Manufacturing Time Efficiency I", "size": "medium", "scope": "advanced_component", "manufacturing_time_pct": 20.0, "security_family": "manufacturing"},
    "m-basic-capital-component-me-i": {"name": "Standup M-Set Basic Capital Component Manufacturing Material Efficiency I", "size": "medium", "scope": "basic_capital_component", "manufacturing_material_pct": 2.0, "security_family": "manufacturing"},
    "m-basic-capital-component-te-i": {"name": "Standup M-Set Basic Capital Component Manufacturing Time Efficiency I", "size": "medium", "scope": "basic_capital_component", "manufacturing_time_pct": 20.0, "security_family": "manufacturing"},
    "m-basic-small-ship-me-i": {"name": "Standup M-Set Basic Small Ship Manufacturing Material Efficiency I", "size": "medium", "scope": "basic_small_ship", "manufacturing_material_pct": 2.0, "security_family": "manufacturing"},
    "m-basic-small-ship-te-i": {"name": "Standup M-Set Basic Small Ship Manufacturing Time Efficiency I", "size": "medium", "scope": "basic_small_ship", "manufacturing_time_pct": 20.0, "security_family": "manufacturing"},
    "m-basic-medium-ship-me-i": {"name": "Standup M-Set Basic Medium Ship Manufacturing Material Efficiency I", "size": "medium", "scope": "basic_medium_ship", "manufacturing_material_pct": 2.0, "security_family": "manufacturing"},
    "m-basic-medium-ship-te-i": {"name": "Standup M-Set Basic Medium Ship Manufacturing Time Efficiency I", "size": "medium", "scope": "basic_medium_ship", "manufacturing_time_pct": 20.0, "security_family": "manufacturing"},
    "m-basic-large-ship-me-i": {"name": "Standup M-Set Basic Large Ship Manufacturing Material Efficiency I", "size": "medium", "scope": "basic_large_ship", "manufacturing_material_pct": 2.0, "security_family": "manufacturing"},
    "m-basic-large-ship-te-i": {"name": "Standup M-Set Basic Large Ship Manufacturing Time Efficiency I", "size": "medium", "scope": "basic_large_ship", "manufacturing_time_pct": 20.0, "security_family": "manufacturing"},
    "m-advanced-small-ship-me-i": {"name": "Standup M-Set Advanced Small Ship Manufacturing Material Efficiency I", "size": "medium", "scope": "advanced_small_ship", "manufacturing_material_pct": 2.0, "security_family": "manufacturing"},
    "m-advanced-small-ship-te-i": {"name": "Standup M-Set Advanced Small Ship Manufacturing Time Efficiency I", "size": "medium", "scope": "advanced_small_ship", "manufacturing_time_pct": 20.0, "security_family": "manufacturing"},
    "m-advanced-medium-ship-me-i": {"name": "Standup M-Set Advanced Medium Ship Manufacturing Material Efficiency I", "size": "medium", "scope": "advanced_medium_ship", "manufacturing_material_pct": 2.0, "security_family": "manufacturing"},
    "m-advanced-medium-ship-te-i": {"name": "Standup M-Set Advanced Medium Ship Manufacturing Time Efficiency I", "size": "medium", "scope": "advanced_medium_ship", "manufacturing_time_pct": 20.0, "security_family": "manufacturing"},
    "m-advanced-large-ship-me-i": {"name": "Standup M-Set Advanced Large Ship Manufacturing Material Efficiency I", "size": "medium", "scope": "advanced_large_ship", "manufacturing_material_pct": 2.0, "security_family": "manufacturing"},
    "m-advanced-large-ship-te-i": {"name": "Standup M-Set Advanced Large Ship Manufacturing Time Efficiency I", "size": "medium", "scope": "advanced_large_ship", "manufacturing_time_pct": 20.0, "security_family": "manufacturing"},
    "m-structure-me-i": {"name": "Standup M-Set Structure Manufacturing Material Efficiency I", "size": "medium", "scope": "structure_component", "manufacturing_material_pct": 2.0, "security_family": "manufacturing"},
    "m-structure-te-i": {"name": "Standup M-Set Structure Manufacturing Time Efficiency I", "size": "medium", "scope": "structure_component", "manufacturing_time_pct": 20.0, "security_family": "manufacturing"},
    # Medium refinery rigs.
    "m-composite-reactor-me-i": {"name": "Standup M-Set Composite Reactor Material Efficiency I", "size": "medium", "scope": "reaction", "reaction_material_pct": 2.0, "security_family": "reaction"},
    "m-composite-reactor-te-i": {"name": "Standup M-Set Composite Reactor Time Efficiency I", "size": "medium", "scope": "reaction", "reaction_time_pct": 20.0, "security_family": "reaction"},
    "m-biochemical-reactor-me-i": {"name": "Standup M-Set Biochemical Reactor Material Efficiency I", "size": "medium", "scope": "reaction", "reaction_material_pct": 2.0, "security_family": "reaction"},
    "m-biochemical-reactor-te-i": {"name": "Standup M-Set Biochemical Reactor Time Efficiency I", "size": "medium", "scope": "reaction", "reaction_time_pct": 20.0, "security_family": "reaction"},
    "m-hybrid-reactor-me-i": {"name": "Standup M-Set Hybrid Reactor Material Efficiency I", "size": "medium", "scope": "reaction", "reaction_material_pct": 2.0, "security_family": "reaction"},
    "m-hybrid-reactor-te-i": {"name": "Standup M-Set Hybrid Reactor Time Efficiency I", "size": "medium", "scope": "reaction", "reaction_time_pct": 20.0, "security_family": "reaction"},
    "m-asteroid-grading-i": {"name": "Standup M-Set Asteroid Ore Grading Processor I", "size": "medium", "scope": "reprocessing", "reprocessing_flat_pct": 1.0, "security_family": "reprocessing"},
    "m-moon-grading-i": {"name": "Standup M-Set Moon Ore Grading Processor I", "size": "medium", "scope": "reprocessing", "reprocessing_flat_pct": 1.0, "security_family": "reprocessing"},
    "m-ice-grading-i": {"name": "Standup M-Set Ice Grading Processor I", "size": "medium", "scope": "reprocessing", "reprocessing_flat_pct": 1.0, "security_family": "reprocessing"},
    # Large engineering/refinery rigs. The base value is the same 2% / 20%;
    # the stronger low/null result comes from the security multiplier.
    "l-ammunition-i": {"name": "Standup L-Set Ammunition Manufacturing Efficiency I", "size": "large", "scope": "equipment", "manufacturing_material_pct": 2.0, "manufacturing_time_pct": 20.0, "security_family": "manufacturing"},
    "l-drone-fighter-i": {"name": "Standup L-Set Drone and Fighter Manufacturing Efficiency I", "size": "large", "scope": "equipment", "manufacturing_material_pct": 2.0, "manufacturing_time_pct": 20.0, "security_family": "manufacturing"},
    "l-equipment-i": {"name": "Standup L-Set Equipment Manufacturing Efficiency I", "size": "large", "scope": "equipment", "manufacturing_material_pct": 2.0, "manufacturing_time_pct": 20.0, "security_family": "manufacturing"},
    "l-advanced-component-i": {"name": "Standup L-Set Advanced Component Manufacturing Efficiency I", "size": "large", "scope": "advanced_component", "manufacturing_material_pct": 2.0, "manufacturing_time_pct": 20.0, "security_family": "manufacturing"},
    "l-basic-small-ship-i": {"name": "Standup L-Set Basic Small Ship Manufacturing Efficiency I", "size": "large", "scope": "basic_small_ship", "manufacturing_material_pct": 2.0, "manufacturing_time_pct": 20.0, "security_family": "manufacturing"},
    "l-basic-medium-ship-i": {"name": "Standup L-Set Basic Medium Ship Manufacturing Efficiency I", "size": "large", "scope": "basic_medium_ship", "manufacturing_material_pct": 2.0, "manufacturing_time_pct": 20.0, "security_family": "manufacturing"},
    "l-basic-large-ship-i": {"name": "Standup L-Set Basic Large Ship Manufacturing Efficiency I", "size": "large", "scope": "basic_large_ship", "manufacturing_material_pct": 2.0, "manufacturing_time_pct": 20.0, "security_family": "manufacturing"},
    "l-advanced-small-ship-i": {"name": "Standup L-Set Advanced Small Ship Manufacturing Efficiency I", "size": "large", "scope": "advanced_small_ship", "manufacturing_material_pct": 2.0, "manufacturing_time_pct": 20.0, "security_family": "manufacturing"},
    "l-advanced-medium-ship-i": {"name": "Standup L-Set Advanced Medium Ship Manufacturing Efficiency I", "size": "large", "scope": "advanced_medium_ship", "manufacturing_material_pct": 2.0, "manufacturing_time_pct": 20.0, "security_family": "manufacturing"},
    "l-advanced-large-ship-i": {"name": "Standup L-Set Advanced Large Ship Manufacturing Efficiency I", "size": "large", "scope": "advanced_large_ship", "manufacturing_material_pct": 2.0, "manufacturing_time_pct": 20.0, "security_family": "manufacturing"},
    "l-capital-ship-i": {"name": "Standup L-Set Capital Ship Manufacturing Efficiency I", "size": "large", "scope": "capital_ship", "manufacturing_material_pct": 2.0, "manufacturing_time_pct": 20.0, "security_family": "manufacturing"},
    "l-basic-capital-component-i": {"name": "Standup L-Set Basic Capital Component Manufacturing Efficiency I", "size": "large", "scope": "basic_capital_component", "manufacturing_material_pct": 2.0, "manufacturing_time_pct": 20.0, "security_family": "manufacturing"},
    "l-structure-i": {"name": "Standup L-Set Structure Manufacturing Efficiency I", "size": "large", "scope": "structure_component", "manufacturing_material_pct": 2.0, "manufacturing_time_pct": 20.0, "security_family": "manufacturing"},
    "l-reactor-i": {"name": "Standup L-Set Reactor Efficiency I", "size": "large", "scope": "reaction", "reaction_material_pct": 2.0, "reaction_time_pct": 20.0, "security_family": "reaction"},
    "l-reprocessing-i": {"name": "Standup L-Set Reprocessing Monitor I", "size": "large", "scope": "reprocessing", "reprocessing_flat_pct": 1.0, "security_family": "reprocessing"},
    # X-Large rigs: broad scopes are useful Sotiyo defaults.
    "xl-ship-i": {"name": "Standup XL-Set Ship Manufacturing Efficiency I", "size": "x-large", "scope": "ship", "manufacturing_material_pct": 2.0, "manufacturing_time_pct": 20.0, "security_family": "manufacturing"},
    "xl-equipment-i": {"name": "Standup XL-Set Equipment and Consumable Manufacturing Efficiency I", "size": "x-large", "scope": "equipment_consumable", "manufacturing_material_pct": 2.0, "manufacturing_time_pct": 20.0, "security_family": "manufacturing"},
    "xl-structure-component-i": {"name": "Standup XL-Set Structure and Component Manufacturing Efficiency I", "size": "x-large", "scope": "structure_component", "manufacturing_material_pct": 2.0, "manufacturing_time_pct": 20.0, "security_family": "manufacturing"},
}


def _install_t2_rig_presets() -> None:
    additions: dict[str, dict[str, object]] = {}
    for preset_id, preset in tuple(RIG_PRESETS.items()):
        if not preset_id.endswith("-i"):
            continue
        t2_id = preset_id[:-2] + "-ii"
        t2 = dict(preset)
        name = str(t2.get("name") or "")
        t2["name"] = name[:-2] + " II" if name.endswith(" I") else name + " II"
        for key in ("manufacturing_material_pct", "manufacturing_time_pct", "reaction_material_pct", "reaction_time_pct"):
            if float(t2.get(key, 0.0) or 0.0) > 0.0:
                t2[key] = round(float(t2[key]) * 1.2, 3)
        if str(t2.get("scope") or "") == "reprocessing":
            t2["reprocessing_flat_pct"] = 3.0
        t2["tech_level"] = 2
        additions[t2_id] = t2
    for preset in RIG_PRESETS.values():
        preset.setdefault("tech_level", 1)
    RIG_PRESETS.update(additions)


_install_t2_rig_presets()


SECURITY_MULTIPLIERS = {
    "high": {"manufacturing": 1.0, "reaction": 1.0, "reprocessing": 1.0},
    "low": {"manufacturing": 1.9, "reaction": 1.0, "reprocessing": 1.06},
    "null": {"manufacturing": 2.1, "reaction": 1.1, "reprocessing": 1.12},
}


def _pct(value: object) -> float:
    try:
        return max(0.0, min(99.0, float(value or 0.0)))
    except (TypeError, ValueError):
        return 0.0


def _rig_from_preset(preset_id: str) -> dict[str, object]:
    raw = dict(RIG_PRESETS[preset_id])
    raw["preset_id"] = preset_id
    return raw


def default_station_profile(profile_id: str = "default") -> dict[str, object]:
    return {
        "id": str(profile_id),
        "name": "Default",
        "structure_type": "npc",
        "security_band": "high",
        "custom_manufacturing_material_pct": 0.0,
        "custom_manufacturing_time_pct": 0.0,
        "custom_reaction_time_pct": 0.0,
        "custom_reprocessing_role_pct": 0.0,
        "custom_reprocessing_base_pct": 50.0,
        "manual_bonus_override": False,
        "facility_tax_pct": 0.0,
        "implant_manufacturing_time_pct": 0.0,
        "implant_reaction_time_pct": 0.0,
        "implant_reprocessing_yield_pct": 0.0,
        "rigs": [],
    }


def default_station_profiles() -> list[dict[str, object]]:
    presets: list[dict[str, object]] = []

    def make(profile_id: str, name: str, structure: str, rig_ids: tuple[str, ...]) -> dict[str, object]:
        profile = default_station_profile(profile_id)
        profile.update({"name": name, "structure_type": structure, "rigs": [_rig_from_preset(value) for value in rig_ids]})
        return profile

    presets.append(make("sotiyo-t1", "Sotiyo · General Manufacturing T1", "sotiyo", ("xl-ship-i", "xl-equipment-i", "xl-structure-component-i")))
    presets.append(make("azbel-t1", "Azbel · General Manufacturing T1", "azbel", ("l-equipment-i", "l-advanced-component-i", "l-basic-large-ship-i")))
    presets.append(make("raitaru-t1", "Raitaru · Manufacturing T1", "raitaru", ("m-equipment-me-i", "m-equipment-te-i", "m-advanced-component-me-i")))
    presets.append(make("tatara-t1", "Tatara · Reactions / Reprocessing T1", "tatara", ("l-reactor-i", "l-reprocessing-i")))
    presets.append(make("athanor-t1", "Athanor · Reactions / Moon T1", "athanor", ("m-composite-reactor-me-i", "m-composite-reactor-te-i", "m-moon-grading-i")))
    presets.append(make("npc", "NPC Station · 50%", "npc", ()))
    return presets


def normalize_station_profile(raw: object, profile_id: str = "default") -> dict[str, object]:
    profile = default_station_profile(profile_id)
    if isinstance(raw, dict):
        profile.update(raw)
    profile["id"] = str(profile.get("id") or profile_id)
    profile["name"] = str(profile.get("name") or "Default").strip() or "Default"
    structure = str(profile.get("structure_type") or "npc").casefold()
    profile["structure_type"] = structure if structure in STRUCTURE_PRESETS else "custom"
    security = str(profile.get("security_band") or "high").casefold()
    profile["security_band"] = security if security in SECURITY_MULTIPLIERS else "high"
    profile["manual_bonus_override"] = bool(profile.get("manual_bonus_override", False))
    profile["facility_tax_pct"] = _pct(profile.get("facility_tax_pct", 0.0))
    for key in (
        "custom_manufacturing_material_pct",
        "custom_manufacturing_time_pct",
        "custom_reaction_time_pct",
        "custom_reprocessing_role_pct",
        "custom_reprocessing_base_pct",
        "implant_manufacturing_time_pct",
        "implant_reaction_time_pct",
        "implant_reprocessing_yield_pct",
    ):
        profile[key] = _pct(profile.get(key, 50.0 if key == "custom_reprocessing_base_pct" else 0.0))
    rigs: list[dict[str, object]] = []
    for index, rig in enumerate(profile.get("rigs", []) if isinstance(profile.get("rigs"), list) else []):
        if not isinstance(rig, dict):
            continue
        preset_id = str(rig.get("preset_id") or "")
        base = dict(RIG_PRESETS.get(preset_id, {}))
        base.update(rig)
        rigs.append({
            "preset_id": preset_id,
            "name": str(base.get("name") or f"Rig {index + 1}").strip(),
            "size": str(base.get("size") or "any"),
            "scope": str(base.get("scope") or "all"),
            "security_family": str(base.get("security_family") or "manufacturing"),
            "manufacturing_material_pct": _pct(base.get("manufacturing_material_pct", 0.0)),
            "manufacturing_time_pct": _pct(base.get("manufacturing_time_pct", 0.0)),
            "reaction_material_pct": _pct(base.get("reaction_material_pct", 0.0)),
            "reaction_time_pct": _pct(base.get("reaction_time_pct", 0.0)),
            "reprocessing_flat_pct": _pct(base.get("reprocessing_flat_pct", base.get("reprocessing_yield_pct", 0.0))),
        })
    profile["rigs"] = rigs[:3]
    return profile


def normalize_station_profiles(raw: object) -> list[dict[str, object]]:
    values: list[dict[str, object]] = []
    if isinstance(raw, list):
        seen: set[str] = set()
        for index, item in enumerate(raw):
            profile = normalize_station_profile(item, f"profile-{index + 1}")
            profile_id = str(profile["id"])
            if profile_id in seen:
                profile["id"] = f"{profile_id}-{index + 1}"
            seen.add(str(profile["id"]))
            values.append(profile)
    if not values:
        values = [normalize_station_profile(value) for value in default_station_profiles()]
    return values


def compatible_rig_presets(structure_type: object) -> list[tuple[str, dict[str, object]]]:
    structure = str(structure_type or "npc").casefold()
    size = str(STRUCTURE_PRESETS.get(structure, STRUCTURE_PRESETS["custom"]).get("rig_size") or "any")
    if size in {"none", "any"}:
        return sorted(RIG_PRESETS.items(), key=lambda item: str(item[1].get("name", "")).casefold()) if size == "any" else []
    return sorted(
        ((key, value) for key, value in RIG_PRESETS.items() if str(value.get("size")) == size),
        key=lambda item: str(item[1].get("name", "")).casefold(),
    )


def structure_bonus(profile: dict[str, object], key: str) -> float:
    structure = str(profile.get("structure_type") or "npc").casefold()
    custom_key = f"custom_{key}"
    if structure == "custom" or bool(profile.get("manual_bonus_override", False)):
        return _pct(profile.get(custom_key, 50.0 if key == "reprocessing_base_pct" else 0.0))
    preset = STRUCTURE_PRESETS.get(structure, STRUCTURE_PRESETS["npc"])
    return _pct(preset.get(key, 0.0))


def official_structure_bonus(profile: dict[str, object], key: str) -> float:
    """Return the built-in Upwell/NPC value, ignoring manual overrides."""
    structure = str(profile.get("structure_type") or "npc").casefold()
    preset = STRUCTURE_PRESETS.get(structure, STRUCTURE_PRESETS["custom"])
    return _pct(preset.get(key, 50.0 if key == "reprocessing_base_pct" else 0.0))


def _product_scope(product: object | None) -> set[str]:
    if product is None:
        return {"all"}
    market_path = str(getattr(product, "market_path", "") or "")
    group = str(getattr(product, "group_name", "") or "")
    category = str(getattr(product, "category_name", "") or "")
    meta_group = getattr(product, "meta_group_id", None)
    market_folded = market_path.casefold()
    group_folded = group.casefold()
    category_folded = category.casefold()
    text = " ".join((market_path, group, category)).casefold()
    values = {"all"}

    # Exact rig families matter.  Do not let an Advanced Component rig apply to
    # capital construction components just because both contain "component".
    if "capital construction component" in group_folded:
        values.update({"basic_capital_component", "structure_component"})
    elif "advanced component" in market_folded or group_folded in {"construction components", "advanced capital construction components"}:
        values.add("advanced_component")
    elif "structure component" in group_folded or "structure components" in market_folded:
        values.add("structure_component")

    if "ship" in category_folded or "ships" in market_folded:
        values.add("ship")
        capital_groups = {
            "dreadnought", "carrier", "capital industrial ship", "force auxiliary",
            "lancer dreadnought", "command carrier",
        }
        if group_folded in capital_groups:
            values.add("capital_ship")
        advanced = meta_group not in (None, 1)
        size = ""
        if any(word in text for word in ("frigate", "destroyer", "shuttle")):
            size = "small"
        elif any(word in text for word in ("cruiser", "battlecruiser", "industrial", "hauler", "barge", "exhumer")):
            size = "medium"
        elif any(word in text for word in ("battleship", "freighter", "orca")):
            size = "large"
        if size:
            values.add(("advanced_" if advanced else "basic_") + size + "_ship")

    if any(word in text for word in ("structure", "fuel block", "starbase", "skyhook")):
        values.add("structure_component")
    if any(word in text for word in ("module", "ammunition", "charge", "rig", "implant", "deployable", "container", "drone", "fighter")):
        values.update({"equipment", "equipment_consumable"})
    return values


def rig_effective_bonus(profile: dict[str, object], rig: dict[str, object], key: str) -> float:
    value = _pct(rig.get(key, 0.0))
    family = str(rig.get("security_family") or "manufacturing")
    security = str(profile.get("security_band") or "high")
    multiplier = float(SECURITY_MULTIPLIERS.get(security, SECURITY_MULTIPLIERS["high"]).get(family, 1.0))
    return value * multiplier


def activity_reductions(profile: dict[str, object], activity: str, product: object | None = None) -> tuple[float, ...]:
    values: list[float] = []
    if activity == "manufacturing_material":
        values.append(structure_bonus(profile, "manufacturing_material_pct"))
        rig_key = "manufacturing_material_pct"
        implant_key = ""
    elif activity == "manufacturing_time":
        values.append(structure_bonus(profile, "manufacturing_time_pct"))
        rig_key = "manufacturing_time_pct"
        implant_key = "implant_manufacturing_time_pct"
    elif activity == "reaction_material":
        rig_key = "reaction_material_pct"
        implant_key = ""
    elif activity == "reaction_time":
        values.append(structure_bonus(profile, "reaction_time_pct"))
        rig_key = "reaction_time_pct"
        implant_key = "implant_reaction_time_pct"
    else:
        return ()
    scopes = _product_scope(product)
    for rig in profile.get("rigs", []) if isinstance(profile.get("rigs"), list) else []:
        if not isinstance(rig, dict):
            continue
        rig_scope = str(rig.get("scope") or "all")
        if rig_scope == "reaction" and activity.startswith("reaction"):
            pass
        elif rig_scope not in scopes and rig_scope != "all":
            continue
        values.append(rig_effective_bonus(profile, rig, rig_key))
    if implant_key:
        values.append(_pct(profile.get(implant_key, 0.0)))
    return tuple(value for value in values if value > 0.0)


def reprocessing_parameters(profile: dict[str, object]) -> dict[str, float | str]:
    structure = str(profile.get("structure_type") or "npc")
    base = structure_bonus(profile, "reprocessing_base_pct")
    structure_modifier = structure_bonus(profile, "reprocessing_role_pct") / 100.0
    rig_modifier = 0.0
    has_rig = False
    for rig in profile.get("rigs", []) if isinstance(profile.get("rigs"), list) else []:
        if not isinstance(rig, dict) or str(rig.get("scope") or "") != "reprocessing":
            continue
        rig_modifier = max(rig_modifier, float(rig.get("reprocessing_flat_pct", 0.0) or 0.0))
        has_rig = has_rig or rig_modifier > 0.0
    security = str(profile.get("security_band") or "high")
    security_multiplier = 1.0
    if has_rig:
        security_multiplier = float(SECURITY_MULTIPLIERS.get(security, SECURITY_MULTIPLIERS["high"])["reprocessing"])
    return {
        "base_pct": base,
        "structure_modifier": structure_modifier,
        "rig_modifier_pct": rig_modifier,
        "security_multiplier": security_multiplier,
        "implant_modifier": _pct(profile.get("implant_reprocessing_yield_pct", 0.0)) / 100.0,
        "security_band": security,
    }
