from app.mail_sync import (
    assemble_mail_sync_parts,
    build_mail_sync_messages,
    find_latest_complete_mail_sync,
    parse_mail_sync_part,
)


def test_mail_sync_round_trip_with_multiple_parts() -> None:
    payload = {
        "format": "PEA escalation transfer",
        "escalations": [
            {
                "id": str(index),
                "system": "WSK-1A",
                "note": f"unique-{index:04d}-" + "".join(
                    chr(33 + ((index * 47 + offset * 31) % 90))
                    for offset in range(200)
                ),
            }
            for index in range(80)
        ],
    }
    messages = build_mail_sync_messages(payload, sync_id="sync123", chunk_size=500)
    assert len(messages) > 1
    parts = [parse_mail_sync_part(message["body"]) for message in messages]
    assert assemble_mail_sync_parts(parts) == payload


def test_mail_sync_parser_accepts_eve_html_breaks() -> None:
    payload = {"format": "PEA escalation transfer", "escalations": []}
    message = build_mail_sync_messages(payload, sync_id="htmlsync")[0]
    body = str(message["body"]).replace("\n", "<br>")
    assert assemble_mail_sync_parts([parse_mail_sync_part(body)]) == payload


def test_find_latest_complete_sync_filters_sender_and_skips_incomplete() -> None:
    old = build_mail_sync_messages({"value": "old"}, sync_id="old", chunk_size=500)
    newest = build_mail_sync_messages({"value": "new"}, sync_id="new", chunk_size=500)
    incomplete = build_mail_sync_messages({"value": "broken", "data": "x" * 5000}, sync_id="broken", chunk_size=500)

    details = {}
    headers = []
    next_id = 100
    for timestamp, sender, messages in (
        ("2026-08-01T10:00:00Z", 1, old),
        ("2026-08-01T11:00:00Z", 2, newest),
        ("2026-08-01T12:00:00Z", 2, incomplete[:-1]),
    ):
        for message in messages:
            details[next_id] = {
                "mail_id": next_id,
                "from": sender,
                "timestamp": timestamp,
                "subject": message["subject"],
                "body": message["body"],
            }
            headers.append({
                "mail_id": next_id,
                "from": sender,
                "timestamp": timestamp,
                "subject": message["subject"],
            })
            next_id += 1

    bundle = find_latest_complete_mail_sync(headers, lambda mail_id: details[mail_id], expected_sender_id=2)
    assert bundle.payload == {"value": "new"}
    assert bundle.sender_id == 2
