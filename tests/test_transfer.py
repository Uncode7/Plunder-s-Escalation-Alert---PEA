from datetime import datetime, timezone

from app.transfer import TRANSFER_FORMAT, build_transfer_payload, import_transfer_payload


def test_transfer_subtracts_time_spent_between_export_and_import() -> None:
    exported_local = datetime(2026, 8, 1, 10, 0, 0)
    exported_utc = datetime(2026, 8, 1, 13, 0, 0, tzinfo=timezone.utc)
    payload = build_transfer_payload(
        [{"id": "abc", "status": "purchased", "expires_at": "2026-08-01T15:00:00"}],
        {"selected_regions": ["Tenerifis"]},
        "0.5.6",
        now_utc=exported_utc,
        now_local=exported_local,
    )
    imported, settings, stats = import_transfer_payload(
        payload,
        [],
        now_utc=datetime(2026, 8, 1, 14, 0, 0, tzinfo=timezone.utc),
        now_local=datetime(2026, 8, 1, 11, 0, 0),
    )
    assert imported[0]["expires_at"] == "2026-08-01T15:00:00"
    assert settings["selected_regions"] == ["Tenerifis"]
    assert stats["imported"] == 1


def test_transfer_marks_expired_and_unknown_timers() -> None:
    payload = {
        "format": "PEA escalation transfer",
        "transfer_version": 1,
        "exported_at_utc": "2026-08-01T13:00:00+00:00",
        "escalations": [
            {"id": "expired", "status": "purchased", "_transfer_remaining_seconds": 60},
            {"id": "unknown", "status": "purchased", "_transfer_remaining_seconds": None},
        ],
        "portable_settings": {},
    }
    imported, _settings, stats = import_transfer_payload(
        payload,
        [],
        now_utc=datetime(2026, 8, 1, 14, 0, 0, tzinfo=timezone.utc),
        now_local=datetime(2026, 8, 1, 11, 0, 0),
    )
    assert imported[0]["remaining_seconds_at_acquisition"] == 0
    assert imported[1]["expires_at"] == ""
    assert stats["expired"] == 1
    assert stats["undefined"] == 1


def test_import_without_valid_export_time_marks_active_timer_undefined() -> None:
    payload = {
        "format": TRANSFER_FORMAT,
        "transfer_version": 1,
        "exported_at_utc": "",
        "escalations": [
            {
                "id": "missing-export-time",
                "system": "WSK-1A",
                "status": "purchased",
                "expires_at": "2026-08-01T20:00:00",
                "_transfer_remaining_seconds": 3600,
            }
        ],
        "portable_settings": {},
    }

    entries, _settings, stats = import_transfer_payload(
        payload,
        [],
        now_utc=datetime(2026, 8, 1, 15, 0, tzinfo=timezone.utc),
        now_local=datetime(2026, 8, 1, 12, 0),
    )

    assert entries[0]["expires_at"] == ""
    assert entries[0]["duration_hours"] is None
    assert stats["undefined"] == 1
