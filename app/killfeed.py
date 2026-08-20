from __future__ import annotations

import json
import urllib.error
import urllib.request
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta, timezone
from typing import Iterable, Mapping

<<<<<<< HEAD
USER_AGENT = "PEARL/1.1.0 (regional kill feed; contact Plunder Skol in EVE Online)"
=======
USER_AGENT = "PEARL/1.0.6 (regional kill feed; contact Plunder Skol in EVE Online)"
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4


@dataclass(frozen=True)
class RegionalLoss:
    killmail_id: int
    timestamp: str
    solar_system_id: int
    ship_type_id: int
    character_id: int
    corporation_id: int
    alliance_id: int
    total_value: float
    ship_name: str = ""
    pilot_name: str = ""
    corporation_name: str = ""
    alliance_name: str = ""

    @property
    def url(self) -> str:
        return f"https://zkillboard.com/kill/{self.killmail_id}/"

    def to_dict(self) -> dict[str, object]:
        return asdict(self)

    @classmethod
    def from_dict(cls, value: Mapping[str, object]) -> RegionalLoss | None:
        try:
            loss = cls(
                killmail_id=int(value.get("killmail_id", 0) or 0),
                timestamp=str(value.get("timestamp", "") or ""),
                solar_system_id=int(value.get("solar_system_id", 0) or 0),
                ship_type_id=int(value.get("ship_type_id", 0) or 0),
                character_id=int(value.get("character_id", 0) or 0),
                corporation_id=int(value.get("corporation_id", 0) or 0),
                alliance_id=int(value.get("alliance_id", 0) or 0),
                total_value=float(value.get("total_value", 0) or 0),
                ship_name=str(value.get("ship_name", "") or ""),
                pilot_name=str(value.get("pilot_name", "") or ""),
                corporation_name=str(value.get("corporation_name", "") or ""),
                alliance_name=str(value.get("alliance_name", "") or ""),
            )
        except (TypeError, ValueError):
            return None
        if loss.killmail_id <= 0 or loss.character_id <= 0 or loss.ship_type_id <= 0:
            return None
        return loss


@dataclass(frozen=True)
class MiniBattleReport:
    """Compact cluster of recent losses shown as one anti-flood feed row."""

    losses: tuple[RegionalLoss, ...]
    start_timestamp: str
    end_timestamp: str
    primary_system_id: int
    affiliation_counts: tuple[tuple[str, int], ...]

    @property
    def title(self) -> str:
        # Victim affiliations are not authoritative combat sides.  In
        # particular, two allied groups can both lose ships in the same fight,
        # so never render the two largest victim affiliations as ``A × B``.
        # The UI can build an actual ally/hostile label when standings are
        # available; this neutral title is the safe fallback.
        name = next((name for name, _count in self.affiliation_counts if name), "")
        return f"Battle report · {name}" if name else "Battle report"

    @property
    def summary(self) -> str:
        values = [f"{count} {name}" for name, count in self.affiliation_counts[:4]]
        return " · ".join(values) if values else f"{len(self.losses)} losses"

    @property
    def related_url(self) -> str:
        stamp = _parse_timestamp(self.start_timestamp)
        if stamp is None or self.primary_system_id <= 0:
            return self.losses[0].url if self.losses else ""
        # zKill related pages use a UTC YYYYMMDDHHMM bucket. Five-minute
        # rounding keeps the generated link close to the beginning of the fight.
        minute = stamp.minute - (stamp.minute % 5)
        stamp = stamp.replace(minute=minute, second=0, microsecond=0)
        return (
            f"https://zkillboard.com/related/{self.primary_system_id}/"
            f"{stamp.strftime('%Y%m%d%H%M')}/"
        )


def _parse_timestamp(value: str) -> datetime | None:
    text = str(value or "").strip()
    if not text:
        return None
    try:
        parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def _loss_affiliation(loss: RegionalLoss) -> str:
    return (loss.alliance_name or loss.corporation_name or "Unknown").strip() or "Unknown"


def recent_player_losses(
    losses: Iterable[RegionalLoss],
    *,
    now: datetime | None = None,
    window_minutes: int = 120,
) -> list[RegionalLoss]:
    """Return player losses inside a bounded recent UTC window."""

    reference = now or datetime.now(timezone.utc)
    if reference.tzinfo is None:
        reference = reference.replace(tzinfo=timezone.utc)
    reference = reference.astimezone(timezone.utc)
    cutoff = reference - timedelta(minutes=max(1, int(window_minutes)))
    result: list[RegionalLoss] = []
    for loss in losses:
        timestamp = _parse_timestamp(loss.timestamp)
        if loss.character_id > 0 and timestamp is not None and timestamp >= cutoff:
            result.append(loss)
    return sorted(result, key=lambda item: item.timestamp, reverse=True)


def compact_recent_losses(
    losses: Iterable[RegionalLoss],
    *,
    battle_threshold: int = 11,
    battle_window_minutes: int = 20,
    display_limit: int = 45,
) -> list[RegionalLoss | MiniBattleReport]:
    """Collapse dense *local* fights while leaving unrelated losses individual.

    A regional feed can contain several simultaneous fights.  Older PEARL
    builds clustered every consecutive regional loss by time alone, which
    could pull pilots from other systems into one report and even make allied
    victim affiliations look like opposing sides.

    Battle candidates are now isolated by solar system first.  Inside one
    system, a cluster is also capped to ``battle_window_minutes`` from its
    first loss, rather than allowing a long chain of small time gaps to grow
    indefinitely.  A cluster becomes a mini report only when one affiliation
    lost at least ``battle_threshold`` ships.
    """

    ordered = sorted(
        (loss for loss in losses if loss.character_id > 0),
        key=lambda item: item.timestamp,
    )
    if not ordered:
        return []

    window = timedelta(minutes=max(1, int(battle_window_minutes)))
    by_system: dict[int, list[RegionalLoss]] = defaultdict(list)
    standalone: list[RegionalLoss] = []
    for loss in ordered:
        parsed = _parse_timestamp(loss.timestamp)
        if loss.solar_system_id <= 0 or parsed is None:
            standalone.append(loss)
            continue
        by_system[int(loss.solar_system_id)].append(loss)

    clusters: list[list[RegionalLoss]] = [[loss] for loss in standalone]
    for _system_id, system_losses in by_system.items():
        system_losses.sort(key=lambda item: item.timestamp)
        current: list[RegionalLoss] = []
        first_time: datetime | None = None
        last_time: datetime | None = None
        for loss in system_losses:
            parsed = _parse_timestamp(loss.timestamp)
            if parsed is None:
                if current:
                    clusters.append(current)
                    current = []
                clusters.append([loss])
                first_time = None
                last_time = None
                continue

            outside_cluster = bool(
                current
                and first_time is not None
                and last_time is not None
                and (parsed - last_time > window or parsed - first_time > window)
            )
            if outside_cluster:
                clusters.append(current)
                current = []
                first_time = None

            if not current:
                first_time = parsed
            current.append(loss)
            last_time = parsed

        if current:
            clusters.append(current)

    feed: list[RegionalLoss | MiniBattleReport] = []
    threshold = max(2, int(battle_threshold))
    for cluster in clusters:
        counts = Counter(_loss_affiliation(loss) for loss in cluster)
        system_ids = {int(loss.solar_system_id) for loss in cluster if loss.solar_system_id > 0}
        if (
            cluster
            and len(system_ids) == 1
            and max(counts.values(), default=0) >= threshold
        ):
            primary_system = next(iter(system_ids))
            ranked = tuple(
                sorted(counts.items(), key=lambda item: (-item[1], item[0].casefold()))
            )
            feed.append(MiniBattleReport(
                losses=tuple(sorted(cluster, key=lambda item: item.timestamp, reverse=True)),
                start_timestamp=min(loss.timestamp for loss in cluster),
                end_timestamp=max(loss.timestamp for loss in cluster),
                primary_system_id=primary_system,
                affiliation_counts=ranked,
            ))
        else:
            feed.extend(cluster)

    def event_time(value: RegionalLoss | MiniBattleReport) -> str:
        return value.end_timestamp if isinstance(value, MiniBattleReport) else value.timestamp

    return sorted(feed, key=event_time, reverse=True)[: max(1, int(display_limit))]


def _request_json(url: str, *, data: bytes | None = None, timeout: float = 20.0) -> object:
    headers = {"User-Agent": USER_AGENT, "Accept": "application/json"}
    if data is not None:
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(url, data=data, headers=headers)
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def _bulk_names(ids: Iterable[int]) -> dict[int, str]:
    values = sorted({int(value) for value in ids if int(value) > 0})
    if not values:
        return {}
    try:
        payload = _request_json(
            "https://esi.evetech.net/latest/universe/names/?datasource=tranquility",
            data=json.dumps(values[:1000]).encode("utf-8"),
        )
    except (OSError, ValueError, urllib.error.URLError, json.JSONDecodeError):
        return {}
    result: dict[int, str] = {}
    if isinstance(payload, list):
        for item in payload:
            if not isinstance(item, dict):
                continue
            try:
                result[int(item.get("id", 0) or 0)] = str(item.get("name", "") or "")
            except (TypeError, ValueError):
                continue
    return result


def deduplicate_losses(
    values: Iterable[RegionalLoss],
    *,
    limit: int = 200,
) -> list[RegionalLoss]:
    """Return newest unique player losses, bounded for UI and config safety."""
    by_id: dict[int, RegionalLoss] = {}
    for loss in values:
        if loss.killmail_id > 0 and loss.character_id > 0:
            previous = by_id.get(loss.killmail_id)
            if previous is None or loss.timestamp > previous.timestamp:
                by_id[loss.killmail_id] = loss
    ordered = sorted(by_id.values(), key=lambda item: item.timestamp, reverse=True)
    return ordered[: max(1, min(1000, int(limit)))]


def merge_loss_cache(
    cached_values: Iterable[Mapping[str, object]],
    new_values: Iterable[RegionalLoss],
    *,
    limit: int = 200,
) -> list[RegionalLoss]:
    cached = [loss for value in cached_values if (loss := RegionalLoss.from_dict(value))]
    return deduplicate_losses((*new_values, *cached), limit=limit)


def fetch_regional_losses(
    region_id: int,
    *,
    limit: int = 100,
    skip_killmail_ids: Iterable[int] = (),
) -> list[RegionalLoss]:
    """Fetch only unseen recent player losses for one region.

    The regional endpoint is polled at a low frequency by the UI.  Existing
    killmail IDs are skipped before ESI name resolution, so repeat refreshes do
    not repeatedly resolve the same pilots, ships and organizations.
    """
    region = int(region_id)
    if region <= 0:
        return []
    skipped = {int(value) for value in skip_killmail_ids if int(value) > 0}
    url = f"https://zkillboard.com/api/kills/regionID/{region}/pastSeconds/7200/page/1/"
    payload = _request_json(url)
    if not isinstance(payload, list):
        return []
    raw_rows: list[dict[str, object]] = []
    ids: set[int] = set()
    max_rows = max(1, min(1000, int(limit)))
    for item in payload:
        if len(raw_rows) >= max_rows:
            break
        if not isinstance(item, dict):
            continue
        victim = item.get("victim", {})
        if not isinstance(victim, dict):
            continue
        try:
            character_id = int(victim.get("character_id", 0) or 0)
            ship_type_id = int(victim.get("ship_type_id", 0) or 0)
            killmail_id = int(item.get("killmail_id", 0) or 0)
            corporation_id = int(victim.get("corporation_id", 0) or 0)
            alliance_id = int(victim.get("alliance_id", 0) or 0)
            system_id = int(item.get("solar_system_id", 0) or 0)
        except (TypeError, ValueError):
            continue
        # Structures, NPC-only victims and already cached killmails are ignored.
        if (
            character_id <= 0
            or ship_type_id <= 0
            or killmail_id <= 0
            or killmail_id in skipped
        ):
            continue
        zkb = item.get("zkb", {})
        try:
            total_value = (
                float(zkb.get("totalValue", 0) or 0)
                if isinstance(zkb, dict)
                else 0.0
            )
        except (TypeError, ValueError):
            total_value = 0.0
        row = {
            "killmail_id": killmail_id,
            "timestamp": str(item.get("killmail_time", "") or ""),
            "solar_system_id": system_id,
            "ship_type_id": ship_type_id,
            "character_id": character_id,
            "corporation_id": corporation_id,
            "alliance_id": alliance_id,
            "total_value": total_value,
        }
        raw_rows.append(row)
        ids.update((ship_type_id, character_id, corporation_id, alliance_id, system_id))
    names = _bulk_names(ids)
    return deduplicate_losses(
        (
            RegionalLoss(
                **row,
                ship_name=names.get(int(row["ship_type_id"]), str(row["ship_type_id"])),
                pilot_name=names.get(int(row["character_id"]), str(row["character_id"])),
                corporation_name=names.get(int(row["corporation_id"]), ""),
                alliance_name=names.get(int(row["alliance_id"]), ""),
            )
            for row in raw_rows
        ),
        limit=max_rows,
    )


def fetch_character_affiliations(character_ids: Iterable[int]) -> dict[int, tuple[int, int]]:
    values = sorted({int(value) for value in character_ids if int(value) > 0})
    if not values:
        return {}
    try:
        payload = _request_json(
            "https://esi.evetech.net/latest/characters/affiliation/?datasource=tranquility",
            data=json.dumps(values[:1000]).encode("utf-8"),
        )
    except (OSError, ValueError, urllib.error.URLError, json.JSONDecodeError):
        return {}
    result: dict[int, tuple[int, int]] = {}
    if isinstance(payload, list):
        for item in payload:
            if not isinstance(item, dict):
                continue
            try:
                character_id = int(item.get("character_id", 0) or 0)
                corporation_id = int(item.get("corporation_id", 0) or 0)
                alliance_id = int(item.get("alliance_id", 0) or 0)
            except (TypeError, ValueError):
                continue
            if character_id > 0:
                result[character_id] = (corporation_id, alliance_id)
    return result


def positive_contact_ids(
    contacts: Iterable[Mapping[str, object]],
    *,
    threshold: float = 0.01,
) -> tuple[set[int], set[int], set[int]]:
    """Split positive standings into character, corporation and alliance IDs."""
    characters: set[int] = set()
    corporations: set[int] = set()
    alliances: set[int] = set()
    for contact in contacts:
        try:
            standing = float(contact.get("standing", 0) or 0)
            contact_id = int(contact.get("contact_id", 0) or 0)
        except (TypeError, ValueError):
            continue
        if contact_id <= 0 or standing < float(threshold):
            continue
        contact_type = str(contact.get("contact_type", "") or "").casefold()
        if contact_type == "character":
            characters.add(contact_id)
        elif contact_type == "corporation":
            corporations.add(contact_id)
        elif contact_type == "alliance":
            alliances.add(contact_id)
    return characters, corporations, alliances
