from __future__ import annotations

from collections import defaultdict
from typing import Iterable
import uuid


def _money(value: object) -> float:
    try:
        return max(0.0, float(value or 0.0))
    except (TypeError, ValueError):
        return 0.0


def normalize_members(values: object) -> list[dict[str, object]]:
    if not isinstance(values, list):
        return []
    result: list[dict[str, object]] = []
    seen_ids: set[str] = set()
    for raw in values:
        if not isinstance(raw, dict):
            continue
        member_id = str(raw.get("id", "") or "").strip() or uuid.uuid4().hex
        if member_id in seen_ids:
            continue
        name = str(raw.get("name", "") or "").strip()
        if not name:
            continue
        aliases_raw = raw.get("aliases", [])
        aliases = []
        if isinstance(aliases_raw, (list, tuple, set)):
            for alias in aliases_raw:
                text = str(alias or "").strip()
                if text and text.casefold() not in {item.casefold() for item in aliases}:
                    aliases.append(text)
        character_ids_raw = raw.get("character_ids", [])
        character_ids: list[int] = []
        if isinstance(character_ids_raw, (list, tuple, set)):
            for value in character_ids_raw:
                try:
                    character_id = int(value)
                except (TypeError, ValueError):
                    continue
                if character_id > 0 and character_id not in character_ids:
                    character_ids.append(character_id)
        result.append({
            "id": member_id,
            "name": name,
            "aliases": aliases,
            "character_ids": character_ids,
            "active": bool(raw.get("active", True)),
        })
        seen_ids.add(member_id)
    return result


def normalize_escalations(values: object) -> list[dict[str, object]]:
    if not isinstance(values, list):
        return []
    result: list[dict[str, object]] = []
    seen_ids: set[str] = set()
    for raw in values:
        if not isinstance(raw, dict):
            continue
        entry_id = str(raw.get("id", "") or "").strip() or uuid.uuid4().hex
        if entry_id in seen_ids:
            continue
        participants_raw = raw.get("participants", [])
        participants: list[str] = []
        if isinstance(participants_raw, (list, tuple, set)):
            for value in participants_raw:
                member_id = str(value or "").strip()
                if member_id and member_id not in participants:
                    participants.append(member_id)
        result.append({
            "id": entry_id,
            "source_escalation_id": str(raw.get("source_escalation_id", "") or ""),
            "system": str(raw.get("system", "") or "").strip().upper(),
            "region": str(raw.get("region", "") or "").strip(),
            "status": str(raw.get("status", "active") or "active"),
            "payer_member_id": str(raw.get("payer_member_id", "") or ""),
            "participants": participants,
            "investment_millions": _money(raw.get("investment_millions", 0.0)),
            "loot_millions": _money(raw.get("loot_millions", 0.0)),
            "completed_at": str(raw.get("completed_at", "") or ""),
        })
        seen_ids.add(entry_id)
    return result



<<<<<<< HEAD
def apply_participant_standard(
    values: object,
    participant_ids: Iterable[str],
    *,
    only_unfinished: bool = True,
) -> tuple[list[dict[str, object]], int]:
    """Apply one participant set across the current run without rewriting closed rows by default."""
    participants: list[str] = []
    for value in participant_ids:
        member_id = str(value or "").strip()
        if member_id and member_id not in participants:
            participants.append(member_id)
    result = normalize_escalations(values)
    closed = {"completed", "failed", "removed", "expired"}
    changed = 0
    for entry in result:
        status = str(entry.get("status", "active") or "active").casefold()
        if only_unfinished and status in closed:
            continue
        entry["participants"] = list(participants)
        changed += 1
    return result, changed


=======
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
def complete_run_escalations(
    values: object, completed_at: str,
) -> list[dict[str, object]]:
    """Return a final run snapshot with every listed escalation completed."""
    timestamp = str(completed_at or "").strip()
    result = normalize_escalations(values)
    for entry in result:
        entry["status"] = "completed"
        if not str(entry.get("completed_at", "") or "").strip():
            entry["completed_at"] = timestamp
    return result


def route_membership_state(values: object) -> set[tuple[str, str, str]]:
    """Return only Teamwork state that can actually change routing.

    Open-state aliases such as ``purchased``, ``active`` and ``in_progress``
    are equivalent for navigation. Accounting/fuel synchronization is allowed
    to normalize those labels without invalidating the current suggested route.
    """
    state: set[tuple[str, str, str]] = set()
    closed = {"completed", "failed", "removed", "expired"}
    for item in normalize_escalations(values):
        source_id = str(item.get("source_escalation_id", "") or "")
        if not source_id:
            continue
        status = str(item.get("status", "active") or "active").casefold()
        state.add((
            source_id,
            str(item.get("system", "") or "").strip().upper(),
            "closed" if status in closed else "active",
        ))
    return state

def closed_teamwork_source_ids(values: object) -> set[str]:
    """Source escalation IDs closed inside the current Teamwork run."""
    result: set[str] = set()
    for entry in normalize_escalations(values):
        if str(entry.get("status", "active") or "active").casefold() not in {
            "completed", "failed", "removed", "expired"
        }:
            continue
        source_id = str(entry.get("source_escalation_id", "") or "")
        if source_id:
            result.add(source_id)
    return result


def merge_source_escalations_into_run(
    existing: object,
    source_escalations: object,
    *,
    active_member_ids: Iterable[str] = (),
    default_payer_member_id: str = "",
) -> tuple[list[dict[str, object]], int, int]:
    """Append/update source escalations without resetting the live Teamwork run.

    Existing payer/participant choices belong to the current run and are
    preserved. Newly discovered closed historical entries are ignored; an
    entry already tracked by the run may still receive its final completed or
    failed state from the source list.
    """

    entries = normalize_escalations(existing)
    by_source = {
        str(item.get("source_escalation_id", "")): item
        for item in entries
        if str(item.get("source_escalation_id", ""))
    }
    participants = [str(value) for value in active_member_ids if str(value)]
    participants = list(dict.fromkeys(participants))
    default_payer = str(default_payer_member_id or "")
    if default_payer and default_payer not in participants:
        participants.append(default_payer)
    added = 0
    updated = 0
    sources = source_escalations if isinstance(source_escalations, list) else []
    for raw in sources:
        if not isinstance(raw, dict):
            continue
        source_id = str(raw.get("id", "") or "")
        if not source_id:
            continue
        source_status = str(raw.get("status", "purchased") or "purchased").casefold()
        item = by_source.get(source_id)
        if item is None and source_status in {"completed", "failed", "removed", "expired"}:
            continue
        paid = _money(raw.get("price_paid_millions", 0.0))
        fuel = _money(raw.get("fuel_spent_cost_isk", 0.0)) / 1_000_000.0
        status = (
            "completed" if source_status == "completed"
            else "failed" if source_status == "failed"
            else "active"
        )
        if item is None:
            item = {
                "id": uuid.uuid4().hex,
                "source_escalation_id": source_id,
                "system": str(raw.get("system", "") or "").strip().upper(),
                "region": str(raw.get("region", "") or "").strip(),
                "status": status,
                "payer_member_id": default_payer,
                "participants": list(participants),
                "investment_millions": paid + fuel,
                "loot_millions": _money(raw.get("loot_millions", 0.0)),
                "completed_at": str(raw.get("completed_at", "") or ""),
            }
            entries.append(item)
            by_source[source_id] = item
            added += 1
            continue
        item["system"] = str(raw.get("system", item.get("system", "")) or "").strip().upper()
        item["region"] = str(raw.get("region", item.get("region", "")) or "").strip()
        item["status"] = status
        item["investment_millions"] = paid + fuel
        item["loot_millions"] = _money(raw.get("loot_millions", item.get("loot_millions", 0.0)))
        item["completed_at"] = str(raw.get("completed_at", item.get("completed_at", "")) or "")
        updated += 1
    return normalize_escalations(entries), added, updated


def member_for_character(
    members: Iterable[dict[str, object]],
    character_name: str,
    character_id: int | None = None,
) -> str | None:
    target = str(character_name or "").strip().casefold()
    for member in members:
        member_id = str(member.get("id", "") or "")
        if not member_id:
            continue
        if character_id:
            raw_ids = member.get("character_ids", [])
            if isinstance(raw_ids, (list, tuple, set)):
                try:
                    if int(character_id) in {int(value) for value in raw_ids}:
                        return member_id
                except (TypeError, ValueError):
                    pass
        names = [str(member.get("name", "") or "")]
        raw_aliases = member.get("aliases", [])
        if isinstance(raw_aliases, (list, tuple, set)):
            names.extend(str(value or "") for value in raw_aliases)
        if target and target in {value.strip().casefold() for value in names if value.strip()}:
            return member_id
    return None


def calculate_teamwork(
    members: object,
    escalations: object,
    *,
    remaining_investments_millions: Iterable[float] = (),
    minimum_loot_millions: float = 220.0,
) -> dict[str, object]:
    normalized_members = normalize_members(members)
    normalized_escalations = normalize_escalations(escalations)
    member_ids = {str(member["id"]) for member in normalized_members}
    active_ids = [str(member["id"]) for member in normalized_members if bool(member.get("active", True))]

    rows: dict[str, dict[str, float]] = {
        member_id: {
            "investment_share": 0.0,
            "loot_share": 0.0,
            "gross_pay_now": 0.0,
            "gross_receive_reimbursement": 0.0,
            "pay_now": 0.0,
            "receive_reimbursement": 0.0,
        }
        for member_id in member_ids
    }
    transfers: dict[tuple[str, str], float] = defaultdict(float)
    total_investment = 0.0
    total_loot = 0.0

    for escalation in normalized_escalations:
        participants = [
            member_id for member_id in escalation["participants"]
            if member_id in member_ids
        ]
        participants = list(dict.fromkeys(participants))
        if not participants:
            continue
        investment = _money(escalation.get("investment_millions", 0.0))
        loot = _money(escalation.get("loot_millions", 0.0))
        status = str(escalation.get("status", "active") or "active")
        payer = str(escalation.get("payer_member_id", "") or "")
        share_investment = investment / len(participants)
        share_loot = loot / len(participants) if status == "completed" else 0.0
        total_investment += investment
        total_loot += loot if status == "completed" else 0.0
        for member_id in participants:
            row = rows[member_id]
            row["investment_share"] += share_investment
            row["loot_share"] += share_loot
            if payer and payer in member_ids and member_id != payer:
                row["gross_pay_now"] += share_investment
                rows[payer]["gross_receive_reimbursement"] += share_investment
                transfers[(member_id, payer)] += share_investment

    remaining = [_money(value) for value in remaining_investments_millions]
    remaining_total = sum(remaining)
    minimum_loot = _money(minimum_loot_millions)
    planned_minimum_loot_share: dict[str, float] = defaultdict(float)
    planned_count = 0
    for escalation in normalized_escalations:
        if str(escalation.get("status", "active") or "active") == "completed":
            continue
        participants = [
            member_id for member_id in escalation.get("participants", [])
            if member_id in member_ids
        ]
        participants = list(dict.fromkeys(participants))
        if not participants:
            continue
        planned_count += 1
        # The minimum drop belongs to the escalation, not to every participant.
        # Split the configured floor by the exact people attached to this run.
        share = minimum_loot / len(participants)
        for member_id in participants:
            planned_minimum_loot_share[member_id] += share
    remaining_count = len(remaining) + planned_count
    projected_investment_share = (
        remaining_total / len(active_ids) if active_ids else 0.0
    )

    # Net opposite reimbursements before displaying the settlement. If A owes
    # B 50 M and B owes A 70 M, only the 20 M difference is transferred.
    # This keeps the final payment list practical while preserving each
    # escalation's original buyer/share accounting above.
    net_transfers: dict[tuple[str, str], float] = {}
    visited_pairs: set[tuple[str, str]] = set()
    for debtor, creditor in transfers:
        if debtor == creditor:
            continue
        pair = tuple(sorted((debtor, creditor)))
        if pair in visited_pairs:
            continue
        visited_pairs.add(pair)
        first, second = pair
        first_to_second = float(transfers.get((first, second), 0.0))
        second_to_first = float(transfers.get((second, first), 0.0))
        difference = first_to_second - second_to_first
        if difference > 1e-9:
            net_transfers[(first, second)] = difference
        elif difference < -1e-9:
            net_transfers[(second, first)] = -difference

    for (debtor, creditor), amount in net_transfers.items():
        if debtor in rows:
            rows[debtor]["pay_now"] += amount
        if creditor in rows:
            rows[creditor]["receive_reimbursement"] += amount

    result_rows: list[dict[str, object]] = []
    by_id = {str(member["id"]): member for member in normalized_members}
    for member in normalized_members:
        member_id = str(member["id"])
        values = rows[member_id]
        active = member_id in active_ids
        future_investment = projected_investment_share if active else 0.0
        future_loot = planned_minimum_loot_share.get(member_id, 0.0)
        if active and active_ids:
            future_loot += minimum_loot * len(remaining) / len(active_ids)
        result_rows.append({
            "member_id": member_id,
            "name": str(member.get("name", "") or ""),
            "active": active,
            **values,
            "actual_profit": values["loot_share"] - values["investment_share"],
            "projected_remaining_investment_share": future_investment,
            "projected_minimum_loot_share": future_loot,
            "projected_minimum_profit": future_loot - future_investment,
            "minimum_run_result": values["loot_share"] + future_loot - values["investment_share"] - future_investment,
            "final_participation_cost": values["investment_share"] + future_investment,
        })

    transfer_rows = [
        {
            "from_member_id": debtor,
            "from_name": str(by_id.get(debtor, {}).get("name", debtor)),
            "to_member_id": creditor,
            "to_name": str(by_id.get(creditor, {}).get("name", creditor)),
            "amount_millions": amount,
        }
        for (debtor, creditor), amount in sorted(
            net_transfers.items(),
            key=lambda item: (
                str(by_id.get(item[0][0], {}).get("name", "")).casefold(),
                str(by_id.get(item[0][1], {}).get("name", "")).casefold(),
            ),
        )
        if amount > 1e-9
    ]

    return {
        "members": result_rows,
        "transfers": transfer_rows,
        "total_investment": total_investment,
        "total_loot": total_loot,
        "total_profit": total_loot - total_investment,
        "remaining_count": remaining_count,
        "remaining_investment": remaining_total,
        "minimum_loot_millions": minimum_loot,
        "projected_minimum_total_loot": minimum_loot * remaining_count,
    }
