from __future__ import annotations

import codecs
import os
import re
from dataclasses import dataclass
from datetime import datetime
from functools import lru_cache
from pathlib import Path
from typing import Iterable

CHANNEL_RE = re.compile(r"^\s*Channel Name:\s*(.+?)\s*$", re.IGNORECASE | re.MULTILINE)
CHANNEL_ID_RE = re.compile(r"^\s*Channel ID:\s*(.+?)\s*$", re.IGNORECASE | re.MULTILINE)
LISTENER_RE = re.compile(r"^\s*Listener:\s*(.+?)\s*$", re.IGNORECASE | re.MULTILINE)
MESSAGE_RE = re.compile(
    r"^\[\s*(?P<date>\d{4}\.\d{2}\.\d{2})\s+"
    r"(?P<time>\d{2}:\d{2}:\d{2})\s*\]\s*"
    r"(?P<author>.*?)\s*>\s*(?P<text>.*)$"
)

HEADER_READ_BYTES = 16 * 1024


@dataclass(frozen=True)
class ChatMessage:
    timestamp: datetime
    author: str
    text: str
    raw: str

    @property
    def fingerprint(self) -> str:
        return f"{self.timestamp.isoformat()}|{self.author}|{self.text}"


@dataclass(frozen=True)
class ChatLogTail:
    """Result of one incremental chatlog read.

    ``offset`` is the byte position to use on the next call and ``remainder``
    contains a final line that EVE had not finished writing yet.
    """

    messages: tuple[ChatMessage, ...]
    offset: int
    remainder: str
    encoding: str


def is_channel_motd(message: ChatMessage) -> bool:
    """Identify EVE's market-channel welcome text without filtering player offers."""
    return (
        message.author.casefold() == "eve system"
        and message.text.lstrip().casefold().startswith("channel motd:")
    )


def is_ignored_market_message(message: ChatMessage) -> bool:
    """Ignore channel setup text and WTB requests; PEARL alerts on sale offers."""
    return is_channel_motd(message) or bool(
        re.search(r"(?<!\w)wtb(?!\w)", message.text, re.IGNORECASE)
    )


def _windows_documents_directory() -> Path | None:
    if os.name != "nt":
        return None
    try:
        import winreg

        key_path = r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders"
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path) as key:
            value, _kind = winreg.QueryValueEx(key, "Personal")
        return Path(os.path.expandvars(str(value)))
    except (OSError, ImportError):
        return None


def _candidate_chatlog_paths() -> Iterable[Path]:
    home = Path.home()
    document_roots: list[Path] = []
    known_documents = _windows_documents_directory()
    if known_documents:
        document_roots.append(known_documents)

    document_roots.extend([home / "Documents", home / "Documentos"])
    for variable in ("OneDrive", "OneDriveConsumer", "OneDriveCommercial"):
        value = os.getenv(variable)
        if value:
            root = Path(value)
            document_roots.extend([root / "Documents", root / "Documentos"])

    document_roots.extend([home / "OneDrive" / "Documents", home / "OneDrive" / "Documentos"])
    seen: set[Path] = set()
    for documents in document_roots:
        candidate = documents / "EVE" / "logs" / "Chatlogs"
        resolved = candidate.expanduser()
        if resolved not in seen:
            seen.add(resolved)
            yield resolved


def find_chatlogs_directory(preferred: str | Path | None = None) -> Path | None:
    if preferred:
        path = Path(preferred).expanduser()
        if path.is_dir():
            return path
    for path in _candidate_chatlog_paths():
        if path.is_dir():
            return path
    return None


def _encoding_from_prefix(raw: bytes) -> tuple[str, int]:
    if raw.startswith(codecs.BOM_UTF16_LE):
        return "utf-16-le", len(codecs.BOM_UTF16_LE)
    if raw.startswith(codecs.BOM_UTF16_BE):
        return "utf-16-be", len(codecs.BOM_UTF16_BE)
    if raw.startswith(codecs.BOM_UTF8):
        return "utf-8", len(codecs.BOM_UTF8)
    # EVE normally writes UTF-16 LE, but third-party/copied logs may be UTF-8.
    if raw[:128].count(b"\x00") > 8:
        return "utf-16-le", 0
    try:
        raw[:512].decode("utf-8")
        return "utf-8", 0
    except UnicodeDecodeError:
        return "cp1252", 0


def _decode_robust(raw: bytes, encoding: str | None = None) -> tuple[str, str]:
    detected, bom_size = _encoding_from_prefix(raw)
    chosen = encoding or detected
    payload = raw[bom_size:] if encoding is None and bom_size else raw
    try:
        return payload.decode(chosen, errors="replace"), chosen
    except (LookupError, UnicodeError):
        return payload.decode("utf-8", errors="replace"), "utf-8"


def read_text_robust(path: Path) -> str:
    raw = path.read_bytes()
    text, _encoding = _decode_robust(raw)
    return text


@lru_cache(maxsize=2048)
def _cached_header(path_text: str, mtime_ns: int, size: int, max_bytes: int) -> str:
    del mtime_ns, size  # cache-key only
    path = Path(path_text)
    with path.open("rb") as handle:
        raw = handle.read(max_bytes)
    text, _encoding = _decode_robust(raw)
    return "\n".join(text.splitlines()[:30])


def read_chatlog_header(path: Path, max_bytes: int = HEADER_READ_BYTES) -> str:
    """Read only the EVE header instead of loading a potentially huge chatlog."""
    stat = path.stat()
    return _cached_header(str(path), stat.st_mtime_ns, stat.st_size, max_bytes)


def channel_name_from_file(path: Path) -> str:
    try:
        header = read_chatlog_header(path)
    except OSError:
        return path.stem
    match = CHANNEL_RE.search(header)
    if match:
        return match.group(1).strip()
    # Remove session suffix when the header is unavailable.
    stem = path.stem
    return re.sub(r"_\d{8}_\d{6}$", "", stem).replace("_", " ").strip()


def is_private_chat_log(path: Path) -> bool:
    """Detect EVE private-chat logs from a bounded header read."""
    try:
        header = read_chatlog_header(path)
    except OSError:
        return False
    match = CHANNEL_ID_RE.search(header)
    channel_id = match.group(1).strip().casefold() if match else ""
    return channel_id.startswith("private_") or channel_id.startswith("private ")


def _recent_chatlog_files(chatlogs_dir: Path, max_files: int) -> list[Path]:
    """Collect recent .txt files with one directory scan and no repeated exists/stat calls."""
    candidates: list[tuple[int, Path]] = []
    try:
        with os.scandir(chatlogs_dir) as entries:
            for entry in entries:
                if not entry.is_file(follow_symlinks=False) or not entry.name.casefold().endswith(".txt"):
                    continue
                try:
                    mtime_ns = entry.stat(follow_symlinks=False).st_mtime_ns
                except OSError:
                    continue
                candidates.append((mtime_ns, Path(entry.path)))
    except OSError:
        return []
    candidates.sort(key=lambda item: item[0], reverse=True)
    return [path for _mtime, path in candidates[:max_files]]



def discover_channels_and_characters(
    chatlogs_dir: Path,
    max_files: int = 600,
    max_character_files: int = 300,
) -> tuple[dict[str, Path], list[str]]:
    """Discover channels and listener names with one directory scan."""
    channels: dict[str, Path] = {}
    names: dict[str, str] = {}
    files = _recent_chatlog_files(chatlogs_dir, max_files)
    for index, path in enumerate(files):
        try:
            header = read_chatlog_header(path)
        except OSError:
            continue
        match = CHANNEL_RE.search(header)
        channel = (
            match.group(1).strip()
            if match
            else re.sub(r"_\d{8}_\d{6}$", "", path.stem).replace("_", " ").strip()
        )
        if channel and channel not in channels:
            channels[channel] = path
        if index >= max(0, int(max_character_files)):
            continue
        listener_match = LISTENER_RE.search(header)
        if not listener_match:
            continue
        name = listener_match.group(1).strip()
        if not name:
            continue
        key = name.casefold()
        existing = names.get(key)
        if existing is None or (existing.islower() and not name.islower()):
            names[key] = name
    return (
        dict(sorted(channels.items(), key=lambda pair: pair[0].casefold())),
        sorted(names.values(), key=str.casefold),
    )

def discover_channels(chatlogs_dir: Path, max_files: int = 600) -> dict[str, Path]:
    """Return the newest log file for each channel using cached bounded headers."""
    channels: dict[str, Path] = {}
    for path in _recent_chatlog_files(chatlogs_dir, max_files):
        try:
            channel = channel_name_from_file(path)
            if channel and channel not in channels:
                channels[channel] = path
        except OSError:
            continue
    return dict(sorted(channels.items(), key=lambda pair: pair[0].casefold()))


def discover_character_names(chatlogs_dir: Path, max_files: int = 300) -> list[str]:
    """Read bounded EVE log headers and return observed listener names."""
    names: dict[str, str] = {}
    for path in _recent_chatlog_files(chatlogs_dir, max_files):
        try:
            header = read_chatlog_header(path)
        except OSError:
            continue
        match = LISTENER_RE.search(header)
        if not match:
            continue
        name = match.group(1).strip()
        if name:
            key = name.casefold()
            existing = names.get(key)
            if existing is None or (existing.islower() and not name.islower()):
                names[key] = name
    return sorted(names.values(), key=str.casefold)


def _parse_chat_line(raw_line: str) -> ChatMessage | None:
    line = raw_line.strip("\ufeff\r\n")
    match = MESSAGE_RE.match(line)
    if not match:
        return None
    try:
        timestamp = datetime.strptime(
            f"{match.group('date')} {match.group('time')}",
            "%Y.%m.%d %H:%M:%S",
        )
    except ValueError:
        return None
    author = match.group("author").strip()
    message_text = match.group("text").strip()
    if not author or not message_text:
        return None
    return ChatMessage(timestamp=timestamp, author=author, text=message_text, raw=line)


def parse_chat_text(text: str) -> list[ChatMessage]:
    messages: list[ChatMessage] = []
    for raw_line in text.splitlines():
        message = _parse_chat_line(raw_line)
        if message is not None:
            messages.append(message)
    return messages


def read_chat_log_tail(
    path: Path,
    offset: int,
    *,
    encoding: str = "",
    remainder: str = "",
    maximum_bytes: int = 2 * 1024 * 1024,
) -> ChatLogTail:
    """Read only bytes appended since ``offset``.

    This is the hot path used by the monitor. It never re-parses the complete
    channel history after each new message. If a file is truncated, reading
    restarts at byte zero and duplicate fingerprints are filtered by the worker.
    """
    try:
        size = path.stat().st_size
    except OSError:
        return ChatLogTail((), max(0, int(offset)), remainder, encoding or "utf-8")

    start = max(0, int(offset))
    if size < start:
        start = 0
        remainder = ""
        encoding = ""
    if size == start:
        return ChatLogTail((), start, remainder, encoding or "utf-8")

    # Avoid an unbounded allocation after a copied/rotated giant file. The
    # monitor only needs recent additions, while fingerprints prevent repeats.
    if size - start > maximum_bytes:
        start = max(0, size - maximum_bytes)
        if encoding.startswith("utf-16") and start % 2:
            start += 1
        remainder = ""

    with path.open("rb") as handle:
        handle.seek(start)
        raw = handle.read()
    new_offset = start + len(raw)
    if not raw:
        return ChatLogTail((), new_offset, remainder, encoding or "utf-8")

    if not encoding:
        if start == 0:
            text, encoding = _decode_robust(raw)
        else:
            with path.open("rb") as handle:
                prefix = handle.read(256)
            encoding, _bom_size = _encoding_from_prefix(prefix)
            text, _ignored = _decode_robust(raw, encoding)
    else:
        text, _ignored = _decode_robust(raw, encoding)

    combined = remainder + text
    if combined.endswith(("\n", "\r")):
        complete = combined
        next_remainder = ""
    else:
        split_at = max(combined.rfind("\n"), combined.rfind("\r"))
        if split_at < 0:
            complete = ""
            next_remainder = combined
        else:
            complete = combined[: split_at + 1]
            next_remainder = combined[split_at + 1 :]

    return ChatLogTail(
        tuple(parse_chat_text(complete)),
        new_offset,
        next_remainder,
        encoding,
    )


def select_new_messages(
    messages: list[ChatMessage],
    previous_count: int,
    not_before: datetime,
    reset_baseline: bool = False,
) -> list[ChatMessage]:
    """Compatibility helper retained for imports/tests from earlier PEARL versions."""
    if reset_baseline or len(messages) < previous_count:
        candidates = messages
    else:
        candidates = messages[previous_count:]
    return [message for message in candidates if message.timestamp >= not_before]


def parse_chat_log(path: Path) -> list[ChatMessage]:
    """Full parse used by manual tools/tests, not by the live monitor hot path."""
    try:
        text = read_text_robust(path)
    except OSError:
        return []
    return parse_chat_text(text)
