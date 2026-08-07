from pathlib import Path

from app.chatlogs import (
    ChatMessage,
    channel_name_from_file,
    discover_channels,
    is_channel_motd,
    is_ignored_market_message,
    parse_chat_log,
)


SAMPLE = """---------------------------------------------------------------
  Channel ID:      player_123
  Channel Name:    imperium expedictions
  Listener:        Plunder Skol
  Session started: 2026.07.27 22:00:00
---------------------------------------------------------------

[ 2026.07.27 23:41:49 ] Seller One > wts angel 10/10 WSK-1A 150mi
[ 2026.07.27 23:42:10 ] Plunder Skol > x
"""


def test_parse_utf16_chatlog(tmp_path: Path) -> None:
    path = tmp_path / "imperium_expedictions_20260727_220000.txt"
    path.write_text(SAMPLE, encoding="utf-16")
    messages = parse_chat_log(path)
    assert len(messages) == 2
    assert messages[0].author == "Seller One"
    assert messages[0].text == "wts angel 10/10 WSK-1A 150mi"


def test_channel_name_from_header(tmp_path: Path) -> None:
    path = tmp_path / "random_name.txt"
    path.write_text(SAMPLE, encoding="utf-16")
    assert channel_name_from_file(path) == "imperium expedictions"


def test_discover_uses_newest_file(tmp_path: Path) -> None:
    older = tmp_path / "older.txt"
    newer = tmp_path / "newer.txt"
    older.write_text(SAMPLE, encoding="utf-16")
    newer.write_text(SAMPLE.replace("23:42:10", "23:55:10"), encoding="utf-16")
    older.touch()
    newer.touch()
    channels = discover_channels(tmp_path)
    assert "imperium expedictions" in channels


def test_select_new_messages_ignores_old_content_after_relog() -> None:
    from datetime import datetime, timedelta

    from app.chatlogs import ChatMessage, select_new_messages

    started = datetime(2026, 7, 28, 12, 0, 0)
    old = ChatMessage(started - timedelta(hours=3), "Seller", "wts 10/10 JQP-7K", "old")
    new = ChatMessage(started + timedelta(seconds=5), "Seller", "wts 10/10 JQP-7K", "new")
    selected = select_new_messages([old, new], previous_count=0, not_before=started, reset_baseline=True)
    assert selected == [new]


def test_select_new_messages_reads_only_appended_entries() -> None:
    from datetime import datetime, timedelta

    from app.chatlogs import ChatMessage, select_new_messages

    started = datetime(2026, 7, 28, 12, 0, 0)
    first = ChatMessage(started + timedelta(seconds=1), "Seller", "first", "first")
    second = ChatMessage(started + timedelta(seconds=2), "Seller", "second", "second")
    selected = select_new_messages([first, second], previous_count=1, not_before=started)
    assert selected == [second]


def test_channel_motd_is_ignored_without_hiding_player_offers() -> None:
    from datetime import datetime

    timestamp = datetime(2026, 7, 31, 3, 4, 0)
    motd = ChatMessage(
        timestamp,
        "EVE System",
        "Channel MOTD: Reference pricing Blood Raider Naval Shipyard (10/10) - 150M",
        "motd",
    )
    player_offer = ChatMessage(
        timestamp,
        "Seller One",
        "wts Blood Raider Naval Shipyard 10/10 WSK-1A 150M",
        "offer",
    )
    assert is_channel_motd(motd) is True
    assert is_channel_motd(player_offer) is False
    assert is_ignored_market_message(motd) is True
    assert is_ignored_market_message(player_offer) is False


def test_wtb_requests_are_ignored_but_wts_offers_are_kept() -> None:
    from datetime import datetime

    timestamp = datetime(2026, 7, 31, 15, 0, 0)
    wtb = ChatMessage(timestamp, "Buyer", "WTB angel 10/10 WSK-1A", "wtb")
    wts = ChatMessage(timestamp, "Seller", "WTS angel 10/10 WSK-1A", "wts")
    assert is_ignored_market_message(wtb) is True
    assert is_ignored_market_message(wts) is False


def test_discover_character_names_reads_listener_headers(tmp_path: Path) -> None:
    from app.chatlogs import discover_character_names

    (tmp_path / "local_1.txt").write_text(
        "Channel Name: Local\nListener: Plunder Skol\n",
        encoding="utf-8",
    )
    (tmp_path / "intel_1.txt").write_text(
        "Channel Name: Intel\nListener: Other Alt\n",
        encoding="utf-8",
    )
    (tmp_path / "intel_2.txt").write_text(
        "Channel Name: Intel\nListener: plunder skol\n",
        encoding="utf-8",
    )
    assert discover_character_names(tmp_path) == ["Other Alt", "Plunder Skol"]


def test_incremental_tail_reads_only_appended_utf16_lines(tmp_path: Path) -> None:
    from app.chatlogs import read_chat_log_tail

    path = tmp_path / "intel.txt"
    path.write_text(SAMPLE, encoding="utf-16")
    baseline = path.stat().st_size
    with path.open("a", encoding="utf-16-le") as handle:
        handle.write("[ 2026.07.27 23:43:00 ] Scout > neutral WSK-1A\n")
    tail = read_chat_log_tail(path, baseline)
    assert [message.author for message in tail.messages] == ["Scout"]
    assert tail.messages[0].text == "neutral WSK-1A"
    assert tail.offset == path.stat().st_size


def test_incremental_tail_keeps_incomplete_line_until_next_write(tmp_path: Path) -> None:
    from app.chatlogs import read_chat_log_tail

    path = tmp_path / "intel_utf8.txt"
    path.write_text("Channel Name: east.intel\n", encoding="utf-8")
    baseline = path.stat().st_size
    with path.open("a", encoding="utf-8") as handle:
        handle.write("[ 2026.07.27 23:43:00 ] Scout > neutral")
    first = read_chat_log_tail(path, baseline)
    assert first.messages == ()
    assert "neutral" in first.remainder

    with path.open("a", encoding="utf-8") as handle:
        handle.write(" WSK-1A\n")
    second = read_chat_log_tail(
        path,
        first.offset,
        encoding=first.encoding,
        remainder=first.remainder,
    )
    assert len(second.messages) == 1
    assert second.messages[0].text == "neutral WSK-1A"
