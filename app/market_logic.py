from __future__ import annotations

import re
from typing import Iterable

def split_lines(text: str) -> list[str]:
    values: list[str] = []
    for line in text.replace(",", "\n").replace(";", "\n").splitlines():
        value = line.strip()
        if value and value not in values:
            values.append(value)
    return values

def alert_keywords(text: str) -> list[str]:
    return [value for value in split_lines(text) if value.casefold() not in {"motd", "wtb"}]

def message_marks_offer_unavailable(text: str, system: str, seller: str) -> bool:
    return message_selects_offer(text, system, seller, (system,))

def offer_reply_quantities(text: str, seller: str, offered_systems: Iterable[str]) -> dict[str, int]:
    normalized = text.casefold()
    if not re.search(r"(?<!\w)(?:x\s*\d{0,2}|\d{1,2}\s*x)(?!\w)", text, re.IGNORECASE):
        return {}
    offered = [str(value).upper() for value in offered_systems]
    available_counts: dict[str, int] = {}
    for value in offered:
        available_counts[value] = available_counts.get(value, 0) + 1
    tokens = list(re.finditer(r"[A-Z0-9-]{3,}", text.upper()))
    referenced: dict[str, int] = {}
    for token_match in tokens:
        token = token_match.group(0)
        matches = [system for system in available_counts if system.startswith(token)]
        if len(matches) != 1:
            continue
        system = matches[0]
        before = text[max(0, token_match.start() - 10):token_match.start()]
        after = text[token_match.end():token_match.end() + 10]
        quantity = 1
        before_match = re.search(r"(?:^|[\s,;])(\d{1,2})\s*x?\s*$", before, re.IGNORECASE)
        after_match = re.search(r"^\s*x\s*(\d{1,2})?", after, re.IGNORECASE)
        if after_match:
            quantity = int(after_match.group(1) or 1)
        elif before_match and re.search(r"x", before, re.IGNORECASE):
            quantity = int(before_match.group(1))
        referenced[system] = min(available_counts[system], referenced.get(system, 0) + max(1, quantity))
    if referenced:
        if len(referenced) == 1:
            global_quantity = re.search(r"(?<!\w)x\s*(\d{1,2})(?!\w)", text, re.IGNORECASE)
            if global_quantity:
                system = next(iter(referenced))
                referenced[system] = min(available_counts[system], int(global_quantity.group(1)))
        return referenced
    seller_name = seller.strip().casefold()
    if seller_name and seller_name in normalized:
        return dict(available_counts)
    return {}

def message_selects_offer(text: str, system: str, seller: str, offered_systems: Iterable[str]) -> bool:
    return offer_reply_quantities(text, seller, offered_systems).get(system.upper(), 0) > 0

def market_reply_action(
    text: str, author: str, buyer_characters: Iterable[str],
    system: str, seller: str, offered_systems: Iterable[str],
) -> str:
    if not message_selects_offer(text, system, seller, offered_systems):
        return ""
    buyers = {str(character).strip().casefold() for character in buyer_characters if str(character).strip()}
    return "purchased" if author.strip().casefold() in buyers else "unavailable"

def should_mark_offer_outdated(
    previous_channel: str, previous_seller: str, previous_state: str,
    new_channel: str, new_seller: str,
) -> bool:
    return (
        previous_state == "ready"
        and previous_channel == new_channel
        and bool(new_seller.strip())
        and previous_seller.strip().casefold() == new_seller.strip().casefold()
    )
