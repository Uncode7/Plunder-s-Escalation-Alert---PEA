from app.matcher import MANUAL_REGION, AlertMatcher


def make_matcher() -> AlertMatcher:
    return AlertMatcher(
        system_to_region={
            "WSK-1A": "Tenerifis",
            "GE-8JV": "Catch",
            "C-J6MT": "Insmother",
        },
        selected_regions=["Tenerifis", "Catch"],
        extra_systems=["NZW-ZD"],
        ignored_systems=["GE-8JV"],
        required_keywords=["10/10"],
    )


def test_region_system_triggers() -> None:
    result = make_matcher().evaluate("wts angel 10/10 WSK-1A 150mi")
    assert result.matched is True
    assert result.system == "WSK-1A"
    assert result.region == "Tenerifis"


def test_case_insensitive() -> None:
    result = make_matcher().evaluate("WTS ANGEL 10/10 wsk-1a 150m")
    assert result.matched is True


def test_ignored_system_does_not_trigger() -> None:
    result = make_matcher().evaluate("wts 10/10 GE-8JV")
    assert result.matched is False


def test_missing_keyword_does_not_trigger() -> None:
    result = make_matcher().evaluate("fleet moving through WSK-1A")
    assert result.matched is False


def test_manual_system_triggers() -> None:
    result = make_matcher().evaluate("selling 10/10 NZW-ZD")
    assert result.matched is True
    assert result.region == MANUAL_REGION


def test_partial_system_name_does_not_trigger() -> None:
    result = make_matcher().evaluate("wts 10/10 XWSK-1AY")
    assert result.matched is False


def test_unique_prefix_match_triggers_when_exact_disabled() -> None:
    matcher = AlertMatcher(
        system_to_region={"JQP-7K": "ExampleRegion"},
        selected_regions=["ExampleRegion"],
        extra_systems=[],
        ignored_systems=[],
        required_keywords=["10-10"],
        exact_system_match=False,
    )
    result = matcher.evaluate("selling guristas 10-10 JQP 150m")
    assert result.matched is True
    assert result.system == "JQP-7K"


def test_prefix_does_not_trigger_when_exact_enabled() -> None:
    matcher = AlertMatcher(
        system_to_region={"JQP-7K": "ExampleRegion"},
        selected_regions=["ExampleRegion"],
        extra_systems=[],
        ignored_systems=[],
        required_keywords=["10-10"],
        exact_system_match=True,
    )
    result = matcher.evaluate("selling guristas 10-10 JQP 150m")
    assert result.matched is False


def test_multiple_systems_alert_when_at_least_one_is_accepted() -> None:
    matcher = AlertMatcher(
        system_to_region={
            "WSK-1A": "Tenerifis",
            "GE-8JV": "Catch",
            "NZW-ZD": "Tenerifis",
        },
        selected_regions=["Tenerifis", "Catch"],
        extra_systems=[],
        ignored_systems=["GE-8JV"],
        required_keywords=["10-10"],
        exact_system_match=True,
    )
    result = matcher.evaluate("wts angel 10-10 WSK-1A GE-8JV NZW-ZD 150mi each 23hr+")
    assert result.matched is True
    assert [item.system for item in result.systems] == ["WSK-1A", "GE-8JV", "NZW-ZD"]
    assert [item.accepted for item in result.systems] == [True, False, True]
    assert result.price == "150mi"
    assert result.remaining_time == "23hr+"


def test_multiple_systems_keep_the_duration_after_each_system() -> None:
    matcher = make_matcher()
    result = matcher.evaluate(
        "wts all 10/10\nWSK-1A 12hrs\nNZW-ZD 19h\n150mi each\nangel shipyard"
    )
    assert result.matched
    assert [(item.system, item.remaining_time) for item in result.systems] == [
        ("WSK-1A", "12hrs"),
        ("NZW-ZD", "19h"),
    ]


def test_system_without_its_own_duration_stays_blank() -> None:
    result = make_matcher().evaluate(
        "wts all 10/10\nWSK-1A 12hrs\nNZW-ZD\n150mi each\nangel shipyard"
    )
    assert result.matched
    assert [(item.system, item.remaining_time) for item in result.systems] == [
        ("WSK-1A", "12hrs"),
        ("NZW-ZD", ""),
    ]


def test_html_paragraphs_keep_all_abbreviated_systems_and_times() -> None:
    matcher = AlertMatcher(
        system_to_region={
            "3L3N-X": "Tenerifis",
            "WB-AYY": "Tenerifis",
            "ZD1-Z2": "Tenerifis",
            "WSK-1A": "Tenerifis",
            "XGH-SH": "Tenerifis",
        },
        selected_regions=["Tenerifis"],
        extra_systems=[],
        ignored_systems=[],
        required_keywords=["10-10"],
        exact_system_match=False,
    )
    result = matcher.evaluate(
        "[13:57:33] Plunder Skol > wts 10-10 angel 150mi each 3l3n 22hr"
        "<br>wb-ayy 12hr<br>zd1 16hr<br>wsk 20hr<br>xgh 16hr"
    )
    assert result.matched
    assert [(item.system, item.remaining_time) for item in result.systems] == [
        ("3L3N-X", "22hr"),
        ("WB-AYY", "12hr"),
        ("ZD1-Z2", "16hr"),
        ("WSK-1A", "20hr"),
        ("XGH-SH", "16hr"),
    ]


def test_fused_duration_and_next_system_are_separated() -> None:
    matcher = AlertMatcher(
        system_to_region={
            "3L3N-X": "Tenerifis",
            "WB-AYY": "Tenerifis",
            "ZD1-Z2": "Tenerifis",
            "WSK-1A": "Tenerifis",
            "XGH-SH": "Tenerifis",
        },
        selected_regions=["Tenerifis"],
        extra_systems=[],
        ignored_systems=[],
        required_keywords=["10-10"],
        exact_system_match=False,
    )
    result = matcher.evaluate(
        "wts 10-10 angel 150mi each "
        "3l3n 22hrwb-ayy 12hrzd1 16hrwsk 20hrxgh 16hr"
    )
    assert result.matched
    assert [(item.system, item.remaining_time) for item in result.systems] == [
        ("3L3N-X", "22hr"),
        ("WB-AYY", "12hr"),
        ("ZD1-Z2", "16hr"),
        ("WSK-1A", "20hr"),
        ("XGH-SH", "16hr"),
    ]


def test_first_system_fused_after_each_and_all_hour_variants_are_recognized() -> None:
    matcher = AlertMatcher(
        system_to_region={
            "WB-AYY": "Tenerifis",
            "ZD1-Z2": "Tenerifis",
            "XGH-SH": "Tenerifis",
            "3L3N-X": "Tenerifis",
        },
        selected_regions=["Tenerifis"],
        extra_systems=[],
        ignored_systems=[],
        required_keywords=["10-10"],
        exact_system_match=False,
    )
    result = matcher.evaluate(
        "[14:35:14] Plunder Skol > wts 10-10 angel 150mi each"
        "WB-AYY 23hZD1 20hrXGH 16hrs3l3n 19hr"
    )
    assert result.matched
    assert [(item.system, item.remaining_time) for item in result.systems] == [
        ("WB-AYY", "23h"),
        ("ZD1-Z2", "20hr"),
        ("XGH-SH", "16hrs"),
        ("3L3N-X", "19hr"),
    ]


def test_eve_showinfo_links_and_route_stars_do_not_hide_individual_times() -> None:
    matcher = AlertMatcher(
        system_to_region={
            "3L3N-X": "Tenerifis",
            "Q5KZ-W": "Tenerifis",
            "QLU-P0": "Tenerifis",
        },
        selected_regions=["Tenerifis"],
        extra_systems=[],
        ignored_systems=[],
        required_keywords=["10-10"],
        exact_system_match=False,
    )
    result = matcher.evaluate(
        "<url=showinfo:5//30004808>3L3N-X*</url> 11H "
        "<url=showinfo:5//30004846>Q5KZ-W*</url> 15hr "
        "<url=showinfo:5//30004857>QLU-P0*</url> 19hrs WTS 10-10"
    )
    assert result.matched
    assert [(item.system, item.remaining_time) for item in result.systems] == [
        ("3L3N-X", "11H"),
        ("Q5KZ-W", "15hr"),
        ("QLU-P0", "19hrs"),
    ]


def test_only_ignored_system_does_not_alert() -> None:
    result = make_matcher().evaluate("wts 10/10 GE-8JV 150m")
    assert result.matched is False
    assert result.systems
    assert result.systems[0].accepted is False


def test_faction_filters_support_defaults_and_custom_aliases() -> None:
    matcher = AlertMatcher(
        system_to_region={"WSK-1A": "Tenerifis"},
        selected_regions=["Tenerifis"],
        extra_systems=[],
        ignored_systems=[],
        required_keywords=["10-10"],
        faction_filters={
            "angel": {"enabled": False, "aliases": ["angel", "acns"]},
            "guristas": {"enabled": True, "aliases": ["guristas", "maze", "guri custom"]},
        },
        allow_unknown_faction=False,
    )
    disabled = matcher.evaluate("wts angel 10-10 WSK-1A 150m")
    assert disabled.matched is False
    assert disabled.reason == "reason_faction_disabled"
    assert disabled.faction == "angel"

    custom = matcher.evaluate("wts guri custom 10-10 WSK-1A 150m")
    assert custom.matched is True
    assert custom.faction == "guristas"

    unknown = matcher.evaluate("wts rare type 10-10 WSK-1A 150m")
    assert unknown.matched is False
    assert unknown.reason == "reason_faction_unknown"


def test_selected_faction_blocks_other_known_faction_even_when_unknown_is_allowed() -> None:
    matcher = AlertMatcher(
        system_to_region={"WSK-1A": "Tenerifis"},
        selected_regions=["Tenerifis"],
        extra_systems=[],
        ignored_systems=[],
        required_keywords=["10-10"],
        faction_filters={
            "angel": {"enabled": True, "aliases": ["angel"]},
            "sansha": {"enabled": True, "aliases": ["sansha"]},
        },
        allow_unknown_faction=True,
        selected_faction="angel",
    )

    sansha = matcher.evaluate("wts sansha 10-10 WSK-1A 150mi each 23hr+")
    assert sansha.matched is False
    assert sansha.reason == "reason_faction_not_selected"
    assert sansha.faction == "sansha"

    unknown = matcher.evaluate("wts custom type 10-10 WSK-1A 150mi each 23hr+")
    assert unknown.matched is True

    angel = matcher.evaluate("wts angel 10-10 WSK-1A 150mi each 23hr+")
    assert angel.matched is True


def test_repeated_system_in_same_message_creates_separate_offers() -> None:
    matcher = AlertMatcher(
        system_to_region={"GE-8JV": "Catch"},
        selected_regions=["Catch"],
        extra_systems=[],
        ignored_systems=[],
        required_keywords=["10-10"],
    )
    result = matcher.evaluate("wts 10-10 GE-8JV 12h GE-8JV 18h")
    assert result.matched
    assert [(item.system, item.remaining_time) for item in result.systems] == [
        ("GE-8JV", "12h"),
        ("GE-8JV", "18h"),
    ]


def test_quantity_before_escalation_expands_single_system() -> None:
    matcher = AlertMatcher(
        system_to_region={"GE-8JV": "Catch"},
        selected_regions=["Catch"],
        extra_systems=[],
        ignored_systems=[],
        required_keywords=["10-10"],
    )
    result = matcher.evaluate("wts 2 10-10 GE-8JV 19hrs")
    assert [item.system for item in result.systems] == ["GE-8JV", "GE-8JV"]
    assert [item.remaining_time for item in result.systems] == ["19hrs", "19hrs"]


def test_quantity_after_system_expands_offer() -> None:
    result = make_matcher().evaluate("wts 10/10 WSK-1A x2")
    assert [item.system for item in result.systems] == ["WSK-1A", "WSK-1A"]
