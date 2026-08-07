import os
from datetime import datetime

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication

from app.chatlogs import ChatMessage
from app.main_window import (
    MainWindow,
    alert_keywords,
    find_route_segment,
    market_reply_action,
    offer_reply_quantities,
    message_marks_offer_unavailable,
    message_selects_offer,
    should_mark_offer_outdated,
)
from app.matcher import MatchResult, SystemMatch


def test_marks_offer_unavailable_by_system_prefix() -> None:
    assert message_marks_offer_unavailable("WSK x", "WSK-1A", "Plunder Skol")
    assert message_marks_offer_unavailable("wsk x taken", "WSK-1A", "Plunder Skol")


def test_marks_offer_unavailable_by_seller_name() -> None:
    assert message_marks_offer_unavailable(
        "Plunder Skol x",
        "WSK-1A",
        "Plunder Skol",
    )


def test_does_not_mark_without_standalone_x_or_unrelated_reference() -> None:
    assert not message_marks_offer_unavailable(
        "WSK available",
        "WSK-1A",
        "Plunder Skol",
    )
    assert not message_marks_offer_unavailable(
        "NZW x",
        "WSK-1A",
        "Plunder Skol",
    )


def test_named_systems_override_seller_name_in_multi_offer_reply() -> None:
    offered = ("XGH-SH", "ZD1-Z2", "3L3N-X")
    reply = "Plunder Skol xgh zd1 x"
    assert message_selects_offer(reply, "XGH-SH", "Plunder Skol", offered)
    assert message_selects_offer(reply, "ZD1-Z2", "Plunder Skol", offered)
    assert not message_selects_offer(reply, "3L3N-X", "Plunder Skol", offered)


def test_seller_name_without_system_selects_every_system_in_offer() -> None:
    offered = ("XGH-SH", "ZD1-Z2", "3L3N-X")
    reply = "Plunder Skol x"
    assert all(
        message_selects_offer(reply, system, "Plunder Skol", offered)
        for system in offered
    )



def test_repeated_system_reply_selects_only_requested_quantity() -> None:
    offered = ("GE-8JV", "GE-8JV")
    assert offer_reply_quantities("GE-8JV x", "Seller One", offered) == {"GE-8JV": 1}
    assert offer_reply_quantities("GE-8JV x2", "Seller One", offered) == {"GE-8JV": 2}

def test_user_alt_purchase_goes_to_progress_and_other_buyers_go_unavailable() -> None:
    offered = ("XGH-SH", "ZD1-Z2", "3L3N-X")
    reply = "Plunder Skol xgh zd1 x"
    assert market_reply_action(
        reply,
        "Plunder Skol",
        ("Plunder Skol", "Other Alt"),
        "XGH-SH",
        "Seller One",
        offered,
    ) == "purchased"
    assert market_reply_action(
        reply,
        "Competing Buyer",
        ("Plunder Skol",),
        "XGH-SH",
        "Seller One",
        offered,
    ) == "unavailable"


def test_new_offer_outdates_only_previous_active_offer_from_same_seller() -> None:
    assert should_mark_offer_outdated(
        "Market",
        "Seller One",
        "ready",
        "Market",
        "seller one",
    )
    assert not should_mark_offer_outdated(
        "Other Channel",
        "Seller One",
        "ready",
        "Market",
        "Seller One",
    )
    assert not should_mark_offer_outdated(
        "Market",
        "Seller One",
        "in_progress",
        "Market",
        "Seller One",
    )


def test_route_segment_supports_multiple_jumps_between_location_refreshes() -> None:
    assert find_route_segment(
        ("AAA-1", "BBB-2", "CCC-3", "DDD-4"),
        (1.0, 2.0, 3.0),
        "AAA-1",
        "CCC-3",
    ) == (0, 2, (1.0, 2.0))


def test_motd_and_wtb_cannot_remain_as_alert_keywords() -> None:
    assert alert_keywords("10/10\nMOTD\nwtb\nangel") == ["10/10", "angel"]


def test_history_auto_purchase_and_new_seller_offer_flow(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    monkeypatch.setenv("APPDATA", str(tmp_path))
    app = QApplication.instance() or QApplication([])
    window = MainWindow()
    window.buyer_characters_edit.setText("Plunder Skol; Other Alt")

    offer = ChatMessage(
        datetime(2026, 7, 31, 14, 35, 14),
        "Seller One",
        "wts 10-10 XGH ZD1 3L3N",
        "offer-one",
    )
    systems = (
        SystemMatch("XGH-SH", "Tenerifis", True, "16hrs"),
        SystemMatch("ZD1-Z2", "Tenerifis", True, "20hr"),
        SystemMatch("3L3N-X", "Tenerifis", True, "19h"),
    )
    window.add_history(
        "Market",
        offer,
        MatchResult(
            True,
            system="XGH-SH",
            region="Tenerifis",
            systems=systems,
            price="150mi",
        ),
    )
    first_offer_buttons = {
        str(button.property("systemName")): button
        for button in window.history_offer_buttons
    }

    reply = ChatMessage(
        datetime(2026, 7, 31, 14, 36, 0),
        "Plunder Skol",
        "Seller One xgh zd1 x",
        "reply",
    )
    window.process_monitored_message("Market", reply)
    assert first_offer_buttons["XGH-SH"].property("escalationState") == "in_progress"
    assert first_offer_buttons["ZD1-Z2"].property("escalationState") == "in_progress"
    assert first_offer_buttons["3L3N-X"].property("escalationState") == "ready"
    assert len(window._my_escalations()) == 2

    entries = window._my_escalations()
    xgh_entry = next(entry for entry in entries if entry["system"] == "XGH-SH")
    xgh_entry.update({
        "jump_route": ["AAA-1", "BBB-2"],
        "jump_legs": [1.0],
        "fuel_ship": "Panther",
        "fuel_jfc_level": 4,
        "fuel_passengers": 1,
        "fuel_price_per_unit": 500.0,
        "fuel_isotope_name": "Hydrogen Isotopes",
    })
    window.config.set("my_escalations", entries)
    recorded_id = window.record_detected_black_ops_jump(
        {"character_id": 1, "name": "Plunder Skol"},
        "AAA-1",
        "BBB-2",
    )
    assert recorded_id == xgh_entry["id"]
    pending = window._pending_fuel_expenses()
    assert len(pending) == 1
    window.commit_pending_fuel_expenses()
    recorded = next(
        entry for entry in window._my_escalations()
        if entry["id"] == recorded_id
    )
    assert recorded["fuel_spent_units"] == 1420
    assert recorded["fuel_spent_cost_isk"] == 710_000.0
    assert not window._pending_fuel_expenses()

    newer_offer = ChatMessage(
        datetime(2026, 7, 31, 14, 42, 56),
        "Seller One",
        "wts 10-10 3L3N 18h",
        "offer-two",
    )
    window.add_history(
        "Market",
        newer_offer,
        MatchResult(
            True,
            system="3L3N-X",
            region="Tenerifis",
            systems=(SystemMatch("3L3N-X", "Tenerifis", True, "18h"),),
            price="150mi",
        ),
    )
    assert first_offer_buttons["XGH-SH"].property("escalationState") == "in_progress"
    assert first_offer_buttons["ZD1-Z2"].property("escalationState") == "in_progress"
    assert first_offer_buttons["3L3N-X"].property("escalationState") == "outdated"
    frozen_text = window._remaining_text_for_entry({
        "status": "completed",
        "timer_frozen_seconds": 3600,
        "expires_at": "2000-01-01T00:00:00",
    })
    assert frozen_text != window.tr("timer_expired")

    window.quitting = True
    window.close()
    app.processEvents()
