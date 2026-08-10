from __future__ import annotations

from typing import Iterable


DEFAULT_ALLOWED_ALLIANCE_NAMES = ("Brave Collective",)


def positive_id(value: object) -> int:
    try:
        result = int(value or 0)
    except (TypeError, ValueError):
        return 0
    return result if result > 0 else 0


def allowed_pharolux_alliance_ids(
    character_record: dict[str, object],
    public_character_info: dict[str, object] | None,
    named_alliance_ids: Iterable[int] = (),
) -> tuple[set[int], int]:
    """Return the alliances/corporation that may provide Pharolux access.

    PEARL intentionally does *not* treat every positive-standing structure as a
    usable Pharolux.  The current character's own alliance is allowed, plus the
    explicitly trusted alliance names configured by PEARL (BRAVE by default).
    The own corporation is returned separately so unaffiliated corporations
    continue to work for their own members.
    """

    info = public_character_info if isinstance(public_character_info, dict) else {}
    own_alliance_id = positive_id(
        info.get("alliance_id", character_record.get("alliance_id", 0))
    )
    own_corporation_id = positive_id(
        info.get("corporation_id", character_record.get("corporation_id", 0))
    )
    alliance_ids = {
        positive_id(value)
        for value in named_alliance_ids
        if positive_id(value) > 0
    }
    if own_alliance_id > 0:
        alliance_ids.add(own_alliance_id)
    return alliance_ids, own_corporation_id


def pharolux_owner_allowed(
    owner_corporation_id: object,
    owner_alliance_id: object,
    *,
    own_corporation_id: object,
    allowed_alliance_ids: Iterable[int],
) -> bool:
    owner_corp = positive_id(owner_corporation_id)
    owner_alliance = positive_id(owner_alliance_id)
    own_corp = positive_id(own_corporation_id)
    alliances = {positive_id(value) for value in allowed_alliance_ids if positive_id(value) > 0}
    if own_corp > 0 and owner_corp == own_corp:
        return True
    return owner_alliance > 0 and owner_alliance in alliances
