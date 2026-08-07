from app.map_tool.data import MapDataRepository


def test_bundled_map_data_is_complete():
    repository = MapDataRepository()
    assert repository.ready
    assert len(repository.systems) >= 5000
    assert len(repository.regions) >= 60
    assert repository.system_region("JITA") == "The Forge"
    assert "PERIMETER" in repository.neighbors("JITA")


def test_region_layout_and_ranges():
    repository = MapDataRepository()
    forge = repository.region_systems("The Forge")
    assert "JITA" in forge
    danger = repository.systems_within_jumps("JITA", 1)
    assert danger["JITA"] == 0
    assert danger["PERIMETER"] == 1
    jump_range = repository.systems_within_light_years("JITA", 8.0)
    assert "JITA" in jump_range


def test_fallback_payload_matches_pea_navigation_schema():
    repository = MapDataRepository()
    payload = repository.fallback_universe_payload()
    assert payload["systems"]["JITA"] == "The Forge"
    assert payload["system_details"]["JITA"]["id"] == 30000142
    assert "PERIMETER" in payload["stargates"]["JITA"]


def test_tenerifis_layout_has_valid_coordinates_and_cross_region_edges():
    repository = MapDataRepository()
    layout = repository.region_systems("Tenerifis")
    assert "UALX-3" in layout
    assert "Q-S7ZD" in layout
    assert layout["Q-S7ZD"].get("out") is True
    for details in layout.values():
        float(details["x"])
        float(details["y"])


def test_combined_danger_and_auto_expansion_include_connected_regions():
    repository = MapDataRepository()
    danger, owners = repository.combined_danger_coverage(
        (("Main", "UALX-3"), ("Scout", "GE-8JV")),
        4,
    )
    assert danger["UALX-3"] == 0
    assert danger["GE-8JV"] == 0
    assert "Main" in owners["Q-S7ZD"]

    expanded = repository.expanded_region_systems(
        "Tenerifis",
        external_depth=0,
        include_systems=danger,
    )
    # Q-S7ZD is the first Catch connection already present in the SMT layout;
    # farther covered Catch systems must also become visible automatically.
    assert "Q-S7ZD" in expanded
    assert any(
        repository.system_region(system) == "Catch" and system != "Q-S7ZD"
        for system in expanded
    )


def test_danger_focus_ignores_remote_character_clusters() -> None:
    repository = MapDataRepository()
    origins = (("Main", "UALX-3"), ("Scout", "GE-8JV"))
    danger, owners = repository.combined_danger_coverage(origins, 4)

    relevant = repository.relevant_danger_systems_for_region(
        "Tenerifis", origins, owners
    )

    assert "UALX-3" in relevant
    assert "Q-S7ZD" in relevant  # Existing Catch edge point stays visible.
    assert "GE-8JV" not in relevant  # Remote scout zone cannot pull Catch in.
    assert len(relevant) < len(danger)
