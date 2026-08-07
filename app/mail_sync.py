from __future__ import annotations

import base64
import binascii
import hashlib
import html
import json
import re
import uuid
import zlib
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Callable, Iterable

MAIL_SYNC_SUBJECT_PREFIX = "[PEA SYNC v1]"
MAIL_SYNC_BODY_PREFIX = "PEA_SYNC_V1"
MAIL_SYNC_CHUNK_SIZE = 8_000
MAIL_SYNC_MAX_HEADERS = 200
MAIL_SYNC_MAX_PARTS = 100
MAIL_SYNC_MAX_DECOMPRESSED_BYTES = 10_000_000

_SUBJECT_RE = re.compile(
    r"^\[PEA SYNC v1\]\s+([A-Za-z0-9_-]+)\s+(\d+)/(\d+)$",
    re.IGNORECASE,
)
_BODY_RE = re.compile(
    r"PEA_SYNC_V1\|([A-Za-z0-9_-]+)\|(\d+)\|(\d+)\|([0-9a-fA-F]{64})\s*\n(.*)",
    re.DOTALL,
)


@dataclass(frozen=True)
class MailSyncPart:
    sync_id: str
    part_number: int
    total_parts: int
    digest: str
    data: str


@dataclass(frozen=True)
class MailSyncBundle:
    sync_id: str
    payload: dict[str, object]
    timestamp: str
    sender_id: int
    part_count: int


def _plain_mail_text(body: object) -> str:
    text = str(body or "")
    text = re.sub(r"(?i)<br\s*/?>", "\n", text)
    text = re.sub(r"(?i)</p\s*>", "\n", text)
    text = re.sub(r"<[^>]+>", "", text)
    return html.unescape(text).replace("\r\n", "\n").replace("\r", "\n").strip()


def _encoded_payload(payload: dict[str, object]) -> tuple[str, str]:
    raw = json.dumps(
        payload,
        ensure_ascii=False,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")
    encoded = base64.urlsafe_b64encode(zlib.compress(raw, level=9)).decode("ascii")
    return encoded, hashlib.sha256(encoded.encode("ascii")).hexdigest()


def build_mail_sync_messages(
    payload: dict[str, object],
    sync_id: str | None = None,
    chunk_size: int = MAIL_SYNC_CHUNK_SIZE,
) -> list[dict[str, object]]:
    if chunk_size < 500:
        raise ValueError("Mail sync chunk size is too small.")
    encoded, digest = _encoded_payload(payload)
    identifier = sync_id or uuid.uuid4().hex[:16]
    chunks = [encoded[index:index + chunk_size] for index in range(0, len(encoded), chunk_size)]
    if not chunks:
        chunks = [""]
    total = len(chunks)
    if total > MAIL_SYNC_MAX_PARTS:
        raise ValueError(
            f"The EVE Mail sync needs {total} parts, above the safety limit of "
            f"{MAIL_SYNC_MAX_PARTS}. Export fewer records at once."
        )
    messages: list[dict[str, object]] = []
    for index, chunk in enumerate(chunks, start=1):
        subject = f"{MAIL_SYNC_SUBJECT_PREFIX} {identifier} {index}/{total}"
        body = f"{MAIL_SYNC_BODY_PREFIX}|{identifier}|{index}|{total}|{digest}\n{chunk}"
        messages.append({
            "sync_id": identifier,
            "part_number": index,
            "total_parts": total,
            "subject": subject,
            "body": body,
        })
    return messages


def parse_mail_sync_subject(subject: object) -> tuple[str, int, int] | None:
    match = _SUBJECT_RE.match(str(subject or "").strip())
    if not match:
        return None
    sync_id, part_text, total_text = match.groups()
    part_number = int(part_text)
    total_parts = int(total_text)
    if total_parts < 1 or part_number < 1 or part_number > total_parts:
        return None
    return sync_id, part_number, total_parts


def parse_mail_sync_part(body: object) -> MailSyncPart:
    text = _plain_mail_text(body)
    match = _BODY_RE.search(text)
    if not match:
        raise ValueError("The EVE Mail does not contain a valid PEA sync part.")
    sync_id, part_text, total_text, digest, data = match.groups()
    part_number = int(part_text)
    total_parts = int(total_text)
    if (
        total_parts < 1
        or total_parts > MAIL_SYNC_MAX_PARTS
        or part_number < 1
        or part_number > total_parts
    ):
        raise ValueError("The EVE Mail sync part numbering is invalid.")
    return MailSyncPart(
        sync_id=sync_id,
        part_number=part_number,
        total_parts=total_parts,
        digest=digest.casefold(),
        data="".join(data.split()),
    )


def assemble_mail_sync_parts(parts: Iterable[MailSyncPart]) -> dict[str, object]:
    collected = list(parts)
    if not collected:
        raise ValueError("No PEA EVE Mail sync parts were found.")
    first = collected[0]
    by_number: dict[int, MailSyncPart] = {}
    for part in collected:
        if (
            part.sync_id != first.sync_id
            or part.total_parts != first.total_parts
            or part.digest != first.digest
        ):
            raise ValueError("The EVE Mail sync parts do not belong to the same export.")
        by_number[part.part_number] = part
    missing = [number for number in range(1, first.total_parts + 1) if number not in by_number]
    if missing:
        raise ValueError(
            "The newest PEA EVE Mail sync is incomplete. Missing part(s): "
            + ", ".join(str(number) for number in missing)
        )
    encoded = "".join(by_number[number].data for number in range(1, first.total_parts + 1))
    digest = hashlib.sha256(encoded.encode("ascii")).hexdigest()
    if digest != first.digest:
        raise ValueError("The PEA EVE Mail sync checksum is invalid.")
    try:
        compressed = base64.urlsafe_b64decode(encoded.encode("ascii"))
        decompressor = zlib.decompressobj()
        raw = decompressor.decompress(
            compressed,
            MAIL_SYNC_MAX_DECOMPRESSED_BYTES + 1,
        )
        if (
            len(raw) > MAIL_SYNC_MAX_DECOMPRESSED_BYTES
            or decompressor.unconsumed_tail
            or not decompressor.eof
        ):
            raise ValueError("The PEA EVE Mail sync payload exceeds the safety limit.")
        raw += decompressor.flush()
        if len(raw) > MAIL_SYNC_MAX_DECOMPRESSED_BYTES:
            raise ValueError("The PEA EVE Mail sync payload exceeds the safety limit.")
        payload = json.loads(raw.decode("utf-8"))
    except (ValueError, json.JSONDecodeError, UnicodeDecodeError, zlib.error, binascii.Error) as error:
        if isinstance(error, ValueError) and "safety limit" in str(error):
            raise
        raise ValueError("The PEA EVE Mail sync data is damaged.") from error
    if not isinstance(payload, dict):
        raise ValueError("The PEA EVE Mail sync payload is invalid.")
    return payload


def find_latest_complete_mail_sync(
    headers: Iterable[dict[str, object]],
    fetch_mail: Callable[[int], dict[str, object]],
    expected_sender_id: int | None = None,
) -> MailSyncBundle:
    groups: dict[str, list[dict[str, object]]] = {}
    group_dates: dict[str, datetime] = {}
    for header in headers:
        if not isinstance(header, dict):
            continue
        parsed = parse_mail_sync_subject(header.get("subject"))
        if parsed is None:
            continue
        sync_id, _part_number, _total_parts = parsed
        try:
            sender_id = int(header.get("from", 0) or 0)
        except (TypeError, ValueError):
            sender_id = 0
        if expected_sender_id is not None and sender_id != int(expected_sender_id):
            continue
        timestamp_text = str(header.get("timestamp", "") or "")
        try:
            timestamp = datetime.fromisoformat(timestamp_text.replace("Z", "+00:00"))
            if timestamp.tzinfo is None:
                timestamp = timestamp.replace(tzinfo=timezone.utc)
        except ValueError:
            timestamp = datetime.min.replace(tzinfo=timezone.utc)
        groups.setdefault(sync_id, []).append(header)
        if timestamp > group_dates.get(sync_id, datetime.min.replace(tzinfo=timezone.utc)):
            group_dates[sync_id] = timestamp

    if not groups:
        raise ValueError("No PEA sync EVE Mail was found for the selected sender.")

    errors: list[str] = []
    for sync_id in sorted(groups, key=lambda value: group_dates[value], reverse=True):
        group = groups[sync_id]
        parsed_parts: list[MailSyncPart] = []
        sender_id = 0
        timestamp_text = ""
        try:
            for header in group:
                mail_id = int(header.get("mail_id", 0) or 0)
                if not mail_id:
                    continue
                detail = fetch_mail(mail_id)
                sender_id = int(detail.get("from", header.get("from", 0)) or 0)
                timestamp_text = str(
                    detail.get("timestamp", header.get("timestamp", "")) or ""
                )
                parsed_parts.append(parse_mail_sync_part(detail.get("body", "")))
            payload = assemble_mail_sync_parts(parsed_parts)
            return MailSyncBundle(
                sync_id=sync_id,
                payload=payload,
                timestamp=timestamp_text,
                sender_id=sender_id,
                part_count=len(parsed_parts),
            )
        except (TypeError, ValueError) as error:
            errors.append(f"{sync_id}: {error}")
            continue
    raise ValueError(
        "No complete PEA EVE Mail sync could be loaded. " + " | ".join(errors[:3])
    )
