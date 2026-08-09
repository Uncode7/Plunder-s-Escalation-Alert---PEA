from app.killfeed import (
    MiniBattleReport, RegionalLoss, compact_recent_losses, deduplicate_losses,
    merge_loss_cache, positive_contact_ids, recent_player_losses,
)


def loss(killmail_id: int, timestamp: str, character_id: int = 10) -> RegionalLoss:
    return RegionalLoss(
        killmail_id=killmail_id,
        timestamp=timestamp,
        solar_system_id=30000142,
        ship_type_id=670,
        character_id=character_id,
        corporation_id=20,
        alliance_id=30,
        total_value=100_000_000,
        ship_name="Capsule",
        pilot_name="Pilot",
    )


def test_deduplicate_losses_keeps_newest_and_player_only() -> None:
    values = [
        loss(1, "2026-08-04T10:00:00Z"),
        loss(1, "2026-08-04T10:01:00Z"),
        loss(2, "2026-08-04T09:00:00Z"),
        loss(3, "2026-08-04T11:00:00Z", character_id=0),
    ]
    result = deduplicate_losses(values)
    assert [item.killmail_id for item in result] == [1, 2]
    assert result[0].timestamp == "2026-08-04T10:01:00Z"


def test_merge_loss_cache_preserves_old_rows_without_duplicates() -> None:
    cached = [loss(1, "2026-08-04T09:00:00Z").to_dict()]
    result = merge_loss_cache(cached, [loss(2, "2026-08-04T10:00:00Z")])
    assert [item.killmail_id for item in result] == [2, 1]


def test_positive_contacts_are_split_by_contact_type() -> None:
    contacts = [
        {"contact_id": 1, "contact_type": "character", "standing": 5.0},
        {"contact_id": 2, "contact_type": "corporation", "standing": 0.1},
        {"contact_id": 3, "contact_type": "alliance", "standing": 10.0},
        {"contact_id": 4, "contact_type": "alliance", "standing": 0.0},
        {"contact_id": 5, "contact_type": "character", "standing": -5.0},
    ]
    assert positive_contact_ids(contacts) == ({1}, {2}, {3})


def test_fetch_regional_losses_skips_seen_before_name_resolution(monkeypatch) -> None:
    import app.killfeed as module

    payload = [
        {
            "killmail_id": 10,
            "killmail_time": "2026-08-04T10:00:00Z",
            "solar_system_id": 30000142,
            "victim": {
                "character_id": 100,
                "corporation_id": 200,
                "alliance_id": 300,
                "ship_type_id": 670,
            },
            "zkb": {"totalValue": 1_000_000},
        },
        {
            "killmail_id": 11,
            "killmail_time": "2026-08-04T10:01:00Z",
            "solar_system_id": 30000142,
            "victim": {
                "character_id": 101,
                "corporation_id": 201,
                "alliance_id": 301,
                "ship_type_id": 671,
            },
            "zkb": {"totalValue": 2_000_000},
        },
    ]
    resolved: list[set[int]] = []
    monkeypatch.setattr(module, "_request_json", lambda *_args, **_kwargs: payload)
    monkeypatch.setattr(
        module,
        "_bulk_names",
        lambda values: (resolved.append(set(values)) or {value: str(value) for value in values}),
    )

    losses = module.fetch_regional_losses(10000002, skip_killmail_ids={10})
    assert [loss.killmail_id for loss in losses] == [11]
    assert resolved and 100 not in resolved[0] and 670 not in resolved[0]


def detailed_loss(
    killmail_id: int,
    minute: int,
    alliance: str,
    *,
    system_id: int = 30000001,
) -> RegionalLoss:
    return RegionalLoss(
        killmail_id=killmail_id,
        timestamp=f"2026-08-04T12:{minute:02d}:00Z",
        solar_system_id=system_id,
        ship_type_id=100 + killmail_id,
        character_id=1000 + killmail_id,
        corporation_id=2000 + killmail_id,
        alliance_id=3000 + killmail_id,
        total_value=100_000_000.0,
        ship_name="Test ship",
        pilot_name=f"Pilot {killmail_id}",
        corporation_name="Test corporation",
        alliance_name=alliance,
    )


def test_compact_recent_losses_builds_battle_report_after_eleven_same_alliance_losses() -> None:
    values = [detailed_loss(index + 1, index, "Brave Collective") for index in range(11)]
    result = compact_recent_losses(values, battle_threshold=11, battle_window_minutes=20)
    assert len(result) == 1
    report = result[0]
    assert isinstance(report, MiniBattleReport)
    assert len(report.losses) == 11
    assert report.affiliation_counts[0] == ("Brave Collective", 11)
    assert report.related_url == "https://zkillboard.com/related/30000001/202608041200/"


def test_compact_recent_losses_keeps_ten_losses_individual() -> None:
    values = [detailed_loss(index + 1, index, "Brave Collective") for index in range(10)]
    result = compact_recent_losses(values, battle_threshold=11, battle_window_minutes=20)
    assert len(result) == 10
    assert all(isinstance(value, RegionalLoss) for value in result)


def test_compact_recent_losses_does_not_merge_fights_outside_time_window() -> None:
    first = [detailed_loss(index + 1, index, "Brave Collective") for index in range(6)]
    second = [detailed_loss(index + 20, 40 + index, "Brave Collective") for index in range(6)]
    result = compact_recent_losses((*first, *second), battle_threshold=11, battle_window_minutes=20)
    assert len(result) == 12
    assert all(isinstance(value, RegionalLoss) for value in result)


def test_recent_player_losses_excludes_old_cache_rows() -> None:
    from datetime import datetime, timezone

    recent = RegionalLoss(
        killmail_id=9001, timestamp="2026-08-04T12:30:00Z",
        solar_system_id=30000001, ship_type_id=1, character_id=1,
        corporation_id=2, alliance_id=3, total_value=1.0,
    )
    old = RegionalLoss(
        killmail_id=9002, timestamp="2026-08-04T09:00:00Z",
        solar_system_id=30000001, ship_type_id=1, character_id=1,
        corporation_id=2, alliance_id=3, total_value=1.0,
    )
    values = recent_player_losses(
        [old, recent],
        now=datetime(2026, 8, 4, 13, 0, tzinfo=timezone.utc),
        window_minutes=120,
    )
    assert values == [recent]


def test_compact_recent_losses_keeps_simultaneous_system_fights_separate() -> None:
    brave = [
        detailed_loss(index + 1, index, "Brave Collective", system_id=30000001)
        for index in range(11)
    ]
    goons = [
        detailed_loss(index + 100, index, "Goonswarm Federation", system_id=30000002)
        for index in range(11)
    ]
    result = compact_recent_losses((*brave, *goons), battle_threshold=11, battle_window_minutes=20)
    reports = [value for value in result if isinstance(value, MiniBattleReport)]
    assert len(reports) == 2
    assert {report.primary_system_id for report in reports} == {30000001, 30000002}
    assert all(len({loss.solar_system_id for loss in report.losses}) == 1 for report in reports)


def test_compact_recent_losses_caps_cluster_total_span_not_only_gap_chain() -> None:
    # Every loss is only two minutes from the previous one, but the full event
    # lasts longer than the configured 20-minute battle window. The old logic
    # would keep extending the same report indefinitely.
    values = [
        detailed_loss(index + 1, index * 2, "Brave Collective")
        for index in range(12)
    ]
    result = compact_recent_losses(values, battle_threshold=11, battle_window_minutes=20)
    reports = [value for value in result if isinstance(value, MiniBattleReport)]
    assert len(reports) == 1
    assert len(reports[0].losses) == 11
    assert any(isinstance(value, RegionalLoss) for value in result)


def test_mini_battle_report_title_never_claims_top_victim_affiliations_are_opponents() -> None:
    report = MiniBattleReport(
        losses=(),
        start_timestamp="2026-08-04T12:00:00Z",
        end_timestamp="2026-08-04T12:10:00Z",
        primary_system_id=30000001,
        affiliation_counts=(("Brave Collective", 12), ("Goonswarm Federation", 9)),
    )
    assert report.title == "Battle report · Brave Collective"
    assert "×" not in report.title
