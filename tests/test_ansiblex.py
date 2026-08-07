from app.ansiblex import (
    AnsiblexLink,
    ansiblex_adjacency,
    infer_ansiblex_from_structure,
    merge_ansiblex_links,
    parse_ansiblex_text,
)


def test_parse_smt_chat_export_and_simple_pairs() -> None:
    known = {"UALX-3", "IL-H0A", "Q-S7ZD", "GE-8JV"}
    text = """
<url=showinfo:35841//123456>UALX-3 » IL-H0A - Friendly</url>
778899 Q-S7ZD --> GE-8JV
UALX-3 -> Q-S7ZD
"""
    links = parse_ansiblex_text(text, known)
    pairs = {tuple(sorted((link.from_system, link.to_system))) for link in links}
    assert ("IL-H0A", "UALX-3") in pairs
    assert ("GE-8JV", "Q-S7ZD") in pairs
    assert ("Q-S7ZD", "UALX-3") in pairs


def test_infer_destination_from_structure_name() -> None:
    link = infer_ansiblex_from_structure(
        "BRAVE UALX-3 » IL-H0A Jump Gate",
        "UALX-3",
        {"UALX-3", "IL-H0A", "Q-S7ZD"},
        42,
    )
    assert link is not None
    assert link.to_system == "IL-H0A"
    assert link.structure_ids == (42,)


def test_disabled_and_character_limited_links_are_not_routed() -> None:
    links = [
        AnsiblexLink("a", "A", "B", enabled=False),
        AnsiblexLink("b", "B", "C", character_ids=(7,)),
    ]
    assert "A" not in ansiblex_adjacency(links, 7)
    assert ansiblex_adjacency(links, 8) == {}
    assert ansiblex_adjacency(links, 7)["B"][0][0] == "C"


def test_manual_state_wins_when_discovery_merges_same_pair() -> None:
    current = [AnsiblexLink("manual", "A", "B", enabled=False, source="manual")]
    found = [AnsiblexLink("esi", "B", "A", name="Auto", source="esi", structure_ids=(9,))]
    merged = merge_ansiblex_links(current, found)
    assert len(merged) == 1
    assert merged[0].id == "manual"
    assert merged[0].enabled is False
    assert merged[0].structure_ids == (9,)


def test_inferred_pair_is_active_immediately() -> None:
    link = infer_ansiblex_from_structure(
        "UALX-3 » IL-H0A Jump Gate",
        "UALX-3",
        {"UALX-3", "IL-H0A"},
        77,
    )
    assert link is not None
    assert link.state == "active"
    assert link.available_for() is True


def test_discovery_upgrades_unknown_pair_but_preserves_disabled_manual_override() -> None:
    unknown = AnsiblexLink("cached", "A", "B", source="esi", state="unknown")
    active = AnsiblexLink("fresh", "B", "A", source="esi", state="active")
    merged = merge_ansiblex_links([unknown], [active])
    assert merged[0].state == "active"

    disabled = AnsiblexLink(
        "manual", "A", "B", enabled=False, source="manual", state="disabled"
    )
    merged_disabled = merge_ansiblex_links([disabled], [active])
    assert merged_disabled[0].state == "disabled"
    assert merged_disabled[0].enabled is False
