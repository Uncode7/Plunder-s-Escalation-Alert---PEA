from __future__ import annotations

import csv
import json
import os
import shutil
import tempfile
import uuid
from datetime import datetime
from pathlib import Path
from typing import Iterable

from .app_paths import teamwork_backup_dir, teamwork_ledger_path, teamwork_monthly_dir
from .teamwork import normalize_escalations, normalize_members

LEDGER_SCHEMA = "pearl-teamwork-ledger-v1"
LEDGER_VERSION = 1
MAX_BACKUPS = 80


def _default_ledger() -> dict[str, object]:
    return {
        "schema": LEDGER_SCHEMA,
        "version": LEDGER_VERSION,
        "runs": [],
        "settlements": [],
    }


def _safe_float(value: object) -> float:
    try:
        return float(value or 0.0)
    except (TypeError, ValueError):
        return 0.0


def _safe_int(value: object) -> int:
    try:
        return int(round(float(value or 0)))
    except (TypeError, ValueError):
        return 0


class TeamworkLedgerStore:
    """Persistent Teamwork FC run ledger with atomic writes and snapshots.

    The live Teamwork tab remains in config.json, while closed runs and sale
    settlements live in their own file. Every mutating operation snapshots the
    previous ledger first, so a bad edit/reset never destroys the accounting
    history.
    """

    def __init__(
        self,
        path: Path | None = None,
        backup_dir: Path | None = None,
        monthly_dir: Path | None = None,
    ) -> None:
        self.path = Path(path) if path is not None else teamwork_ledger_path()
        self.backup_dir = Path(backup_dir) if backup_dir is not None else teamwork_backup_dir()
        self.monthly_dir = (
            Path(monthly_dir)
            if monthly_dir is not None
            else (self.path.parent / "teamwork_monthly" if path is not None else teamwork_monthly_dir())
        )
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.backup_dir.mkdir(parents=True, exist_ok=True)
        self.monthly_dir.mkdir(parents=True, exist_ok=True)

    def load(self) -> dict[str, object]:
        if not self.path.exists():
            return _default_ledger()
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            self._preserve_corrupt_file()
            return _default_ledger()
        if not isinstance(raw, dict):
            self._preserve_corrupt_file()
            return _default_ledger()
        runs = raw.get("runs", [])
        settlements = raw.get("settlements", [])
        return {
            "schema": LEDGER_SCHEMA,
            "version": LEDGER_VERSION,
            "runs": [dict(item) for item in runs if isinstance(item, dict)] if isinstance(runs, list) else [],
            "settlements": [dict(item) for item in settlements if isinstance(item, dict)] if isinstance(settlements, list) else [],
        }

    def _preserve_corrupt_file(self) -> None:
        if not self.path.exists():
            return
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
        destination = self.backup_dir / f"teamwork-ledger-CORRUPT-{stamp}.json"
        try:
            shutil.copy2(self.path, destination)
        except OSError:
            pass

    def backup(self, reason: str = "change") -> Path | None:
        if not self.path.exists():
            return None
        clean_reason = "".join(
            character if character.isalnum() or character in {"-", "_"} else "-"
            for character in str(reason or "change").strip()
        ).strip("-") or "change"
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
        destination = self.backup_dir / f"teamwork-ledger-{stamp}-{clean_reason}.json"
        try:
            shutil.copy2(self.path, destination)
        except OSError:
            return None
        self._trim_backups()
        return destination

    def _trim_backups(self) -> None:
        try:
            backups = sorted(
                self.backup_dir.glob("teamwork-ledger-*.json"),
                key=lambda item: item.stat().st_mtime,
                reverse=True,
            )
        except OSError:
            return
        for old in backups[MAX_BACKUPS:]:
            try:
                old.unlink()
            except OSError:
                pass

    @staticmethod
    def _normalize_ledger(raw: object) -> dict[str, object]:
        if not isinstance(raw, dict):
            raise ValueError("Invalid Teamwork ledger")
        runs = raw.get("runs", [])
        settlements = raw.get("settlements", [])
        if not isinstance(runs, list) or not isinstance(settlements, list):
            raise ValueError("Invalid Teamwork ledger contents")
        return {
            "schema": LEDGER_SCHEMA,
            "version": LEDGER_VERSION,
            "runs": [dict(item) for item in runs if isinstance(item, dict)],
            "settlements": [dict(item) for item in settlements if isinstance(item, dict)],
        }

    @staticmethod
    def _month_key(value: object) -> str:
        text = str(value or "").strip()
        if len(text) >= 7 and text[4:5] == "-" and text[:4].isdigit() and text[5:7].isdigit():
            month = int(text[5:7])
            if 1 <= month <= 12:
                return text[:7]
        return datetime.now().strftime("%Y-%m")

    @staticmethod
    def _merge_records(existing: object, incoming: object) -> list[dict[str, object]]:
        merged: list[dict[str, object]] = []
        index_by_id: dict[str, int] = {}
        for source in (existing, incoming):
            if not isinstance(source, list):
                continue
            for raw in source:
                if not isinstance(raw, dict):
                    continue
                item = dict(raw)
                record_id = str(item.get("id", "") or "").strip()
                if record_id and record_id in index_by_id:
                    merged[index_by_id[record_id]] = item
                else:
                    if record_id:
                        index_by_id[record_id] = len(merged)
                    merged.append(item)
        return merged

    @staticmethod
    def _atomic_write_path(path: Path, data: dict[str, object]) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        payload = json.dumps(data, ensure_ascii=False, indent=2, sort_keys=False)
        fd, temp_name = tempfile.mkstemp(
            prefix=f".{path.name}.", suffix=".tmp", dir=str(path.parent)
        )
        temp_path = Path(temp_name)
        try:
            with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
                handle.write(payload)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temp_path, path)
        finally:
            if temp_path.exists():
                try:
                    temp_path.unlink()
                except OSError:
                    pass

    def _atomic_write(self, data: dict[str, object]) -> None:
        self._atomic_write_path(self.path, data)

    def _update_monthly_archives(self, data: dict[str, object]) -> None:
        """Merge each run/settlement into a durable YYYY-MM archive.

        Monthly archives are deliberately independent from the current ledger.
        Clearing the working history therefore cannot erase earlier monthly data.
        """
        buckets: dict[str, dict[str, list[dict[str, object]]]] = {}
        runs = data.get("runs", [])
        if isinstance(runs, list):
            for raw in runs:
                if not isinstance(raw, dict):
                    continue
                month = self._month_key(raw.get("closed_at"))
                buckets.setdefault(month, {"runs": [], "settlements": []})["runs"].append(dict(raw))
        settlements = data.get("settlements", [])
        if isinstance(settlements, list):
            for raw in settlements:
                if not isinstance(raw, dict):
                    continue
                month = self._month_key(raw.get("created_at"))
                buckets.setdefault(month, {"runs": [], "settlements": []})["settlements"].append(dict(raw))

        for month, bucket in buckets.items():
            target = self.monthly_dir / f"teamwork-{month}.json"
            existing = _default_ledger()
            if target.exists():
                try:
                    existing = self._normalize_ledger(json.loads(target.read_text(encoding="utf-8")))
                except (OSError, json.JSONDecodeError, ValueError):
                    stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
                    try:
                        shutil.copy2(target, self.backup_dir / f"teamwork-monthly-CORRUPT-{month}-{stamp}.json")
                    except OSError:
                        pass
                    existing = _default_ledger()
            monthly = {
                "schema": LEDGER_SCHEMA,
                "version": LEDGER_VERSION,
                "month": month,
                "runs": self._merge_records(existing.get("runs", []), bucket["runs"]),
                "settlements": self._merge_records(existing.get("settlements", []), bucket["settlements"]),
            }
            self._atomic_write_path(target, monthly)

    def monthly_files(self) -> list[Path]:
        try:
            return sorted(self.monthly_dir.glob("teamwork-????-??.json"))
        except OSError:
            return []

    def save(self, data: dict[str, object], *, reason: str = "change") -> None:
        had_existing = self.path.exists()
        self.backup(reason)
        normalized = self._normalize_ledger(data if isinstance(data, dict) else self.load())
        # Archive first. If the primary write fails, the monthly copy still keeps
        # the accounting data recoverable instead of silently losing a run.
        self._update_monthly_archives(normalized)
        self._atomic_write(normalized)
        # The very first archive has no previous file to snapshot. Preserve an
        # immediate post-write copy so even the first closed run has a backup.
        if not had_existing:
            self.backup(f"{reason}-initial")

    def clear_history(self) -> Path | None:
        """Reset the working ledger while retaining backups and monthly archives."""
        current = self.load()
        self._update_monthly_archives(current)
        backup = self.backup("clear-history")
        self._atomic_write(_default_ledger())
        return backup

    def delete_runs(self, run_ids: Iterable[str]) -> dict[str, int]:
        """Delete selected history runs without leaving partial settlements.

        If a deleted run belonged to a multi-run settlement, that complete
        settlement is invalidated and the surviving runs return to the unpaid
        pool. A payout allocation cannot remain trustworthy after one of its
        accounting inputs has been removed.
        """
        ids = {str(value or "").strip() for value in run_ids if str(value or "").strip()}
        if not ids:
            return {"runs": 0, "settlements": 0, "reopened_runs": 0}
        ledger = self.load()
        raw_runs = ledger.get("runs", [])
        runs = [dict(item) for item in raw_runs if isinstance(item, dict)] if isinstance(raw_runs, list) else []
        deleted_runs = [run for run in runs if str(run.get("id", "") or "") in ids]
        if not deleted_runs:
            return {"runs": 0, "settlements": 0, "reopened_runs": 0}
        affected_settlements = {
            str(run.get("settlement_id", "") or "").strip()
            for run in deleted_runs
            if str(run.get("settlement_id", "") or "").strip()
        }
        kept_runs = [run for run in runs if str(run.get("id", "") or "") not in ids]
        reopened = 0
        for run in kept_runs:
            if str(run.get("settlement_id", "") or "") in affected_settlements:
                run["settled"] = False
                run["settlement_id"] = ""
                reopened += 1
        raw_settlements = ledger.get("settlements", [])
        settlements = [
            dict(item) for item in raw_settlements
            if isinstance(item, dict) and str(item.get("id", "") or "") not in affected_settlements
        ] if isinstance(raw_settlements, list) else []
        removed_settlements = (
            len([item for item in raw_settlements if isinstance(item, dict)]) - len(settlements)
            if isinstance(raw_settlements, list) else 0
        )
        ledger["runs"] = kept_runs
        ledger["settlements"] = settlements
        self.save(ledger, reason="delete-runs")
        return {"runs": len(deleted_runs), "settlements": removed_settlements, "reopened_runs": reopened}

    def import_json(self, source: Path) -> dict[str, int]:
        """Safely merge a chosen PEARL ledger/backup into the working history."""
        source = Path(source)
        raw = json.loads(source.read_text(encoding="utf-8"))
        imported = self._normalize_ledger(raw)
        current = self.load()
        before_runs = len(current.get("runs", []))
        before_settlements = len(current.get("settlements", []))
        merged = {
            "schema": LEDGER_SCHEMA,
            "version": LEDGER_VERSION,
            "runs": self._merge_records(current.get("runs", []), imported.get("runs", [])),
            "settlements": self._merge_records(current.get("settlements", []), imported.get("settlements", [])),
        }
        self.save(merged, reason="import-history")
        return {
            "runs": max(0, len(merged["runs"]) - before_runs),
            "settlements": max(0, len(merged["settlements"]) - before_settlements),
            "total_runs": len(merged["runs"]),
            "total_settlements": len(merged["settlements"]),
        }

    def archive_run(
        self,
        *,
        name: str,
        members: object,
        escalations: object,
        result: dict[str, object],
        minimum_loot_millions: float,
    ) -> dict[str, object]:
        normalized_members = normalize_members(members)
        normalized_escalations = normalize_escalations(escalations)
        result_members = result.get("members", []) if isinstance(result, dict) else []
        result_transfers = result.get("transfers", []) if isinstance(result, dict) else []
        member_snapshots: list[dict[str, object]] = []
        if isinstance(result_members, list):
            for row in result_members:
                if not isinstance(row, dict):
                    continue
                member_snapshots.append({
                    "member_id": str(row.get("member_id", "") or ""),
                    "name": str(row.get("name", "") or ""),
                    "investment_share_millions": _safe_float(row.get("investment_share")),
                    "estimated_loot_share_millions": _safe_float(row.get("loot_share")),
                    "estimated_profit_millions": _safe_float(row.get("actual_profit")),
                    "reimbursement_pay_millions": _safe_float(row.get("pay_now")),
                    "reimbursement_receive_millions": _safe_float(row.get("receive_reimbursement")),
                })
        now = datetime.now().isoformat(timespec="seconds")
        run = {
            "id": uuid.uuid4().hex,
            "name": str(name or "").strip() or datetime.now().strftime("Run %Y-%m-%d %H:%M"),
            "closed_at": now,
            "settled": False,
            "settlement_id": "",
            "minimum_loot_millions": max(0.0, _safe_float(minimum_loot_millions)),
            "total_investment_millions": _safe_float(result.get("total_investment")),
            "total_recorded_loot_millions": _safe_float(result.get("total_loot")),
            "total_estimated_profit_millions": _safe_float(result.get("total_profit")),
            "members": member_snapshots,
            "member_directory": normalized_members,
            "escalations": normalized_escalations,
            "reimbursement_transfers": [dict(item) for item in result_transfers if isinstance(item, dict)] if isinstance(result_transfers, list) else [],
        }
        ledger = self.load()
        runs = ledger.get("runs", [])
        if not isinstance(runs, list):
            runs = []
        runs.append(run)
        ledger["runs"] = runs
        self.save(ledger, reason="archive-run")
        return dict(run)

    def runs(self) -> list[dict[str, object]]:
        ledger = self.load()
        values = ledger.get("runs", [])
        return [dict(item) for item in values if isinstance(item, dict)] if isinstance(values, list) else []

    def settlements(self) -> list[dict[str, object]]:
        ledger = self.load()
        values = ledger.get("settlements", [])
        return [dict(item) for item in values if isinstance(item, dict)] if isinstance(values, list) else []

    def unsettled_runs(self) -> list[dict[str, object]]:
        return [run for run in self.runs() if not bool(run.get("settled", False))]

    @staticmethod
    def credit_history_rows(runs: Iterable[dict[str, object]]) -> list[dict[str, object]]:
        """Flatten immutable per-run member credits for audit/display.

        The loot sold after a fleet session is physically pooled, but the weight
        that earns each pilot a share is created run by run.  Keep those original
        credits visible so the final pooled payment can always be explained.
        """
        rows: list[dict[str, object]] = []
        for run in runs:
            if not isinstance(run, dict):
                continue
            run_id = str(run.get("id", "") or "")
            run_name = str(run.get("name", "") or "")
            closed_at = str(run.get("closed_at", "") or "")
            settled = bool(run.get("settled", False))
            settlement_id = str(run.get("settlement_id", "") or "")
            escalations = run.get("escalations", [])
            escalation_count = len(escalations) if isinstance(escalations, list) else 0
            members = run.get("members", [])
            if not isinstance(members, list):
                continue
            for member in members:
                if not isinstance(member, dict):
                    continue
                name = str(member.get("name", "") or "").strip()
                member_id = str(member.get("member_id", "") or "").strip()
                if not name and not member_id:
                    continue
                loot_credit = _safe_float(member.get("estimated_loot_share_millions"))
                profit_credit = _safe_float(member.get("estimated_profit_millions"))
                investment_credit = _safe_float(member.get("investment_share_millions"))
                if (
                    abs(loot_credit) <= 1e-9
                    and abs(profit_credit) <= 1e-9
                    and abs(investment_credit) <= 1e-9
                ):
                    continue
                rows.append({
                    "run_id": run_id,
                    "run_name": run_name,
                    "closed_at": closed_at,
                    "settled": settled,
                    "settlement_id": settlement_id,
                    "escalation_count": escalation_count,
                    "member_id": member_id,
                    "name": name or member_id,
                    "estimated_loot_millions": loot_credit,
                    "estimated_profit_millions": profit_credit,
                    "investment_share_millions": investment_credit,
                })
        rows.sort(key=lambda row: (str(row.get("closed_at", "")), str(row.get("run_name", "")), str(row.get("name", "")).casefold()), reverse=True)
        return rows

    def outstanding_credit_history(self) -> list[dict[str, object]]:
        return self.credit_history_rows(self.unsettled_runs())

    def outstanding_payout_preview(self, net_sale_isk: int) -> list[dict[str, object]]:
        """Return one global credit balance per pilot across every unpaid run."""
        return self.payout_preview(self.unsettled_runs(), net_sale_isk)

    def settle_outstanding_runs(
        self, *, net_sale_isk: int, note: str = ""
    ) -> dict[str, object]:
        """Settle the complete unpaid pool as one real-sale accounting event."""
        runs = self.unsettled_runs()
        return self.settle_runs(
            [str(run.get("id", "") or "") for run in runs],
            net_sale_isk=net_sale_isk,
            note=note,
        )

    @staticmethod
    def aggregate_member_weights(runs: Iterable[dict[str, object]]) -> list[dict[str, object]]:
        rows: dict[str, dict[str, object]] = {}
        for run in runs:
            members = run.get("members", [])
            if not isinstance(members, list):
                continue
            for member in members:
                if not isinstance(member, dict):
                    continue
                member_id = str(member.get("member_id", "") or "").strip()
                name = str(member.get("name", "") or "").strip()
                key = member_id or f"name:{name.casefold()}"
                if not key or not name:
                    continue
                row = rows.setdefault(key, {
                    "member_id": member_id,
                    "name": name,
                    "estimated_loot_millions": 0.0,
                    "estimated_profit_millions": 0.0,
                    "investment_share_millions": 0.0,
                })
                row["estimated_loot_millions"] = _safe_float(row.get("estimated_loot_millions")) + _safe_float(member.get("estimated_loot_share_millions"))
                row["estimated_profit_millions"] = _safe_float(row.get("estimated_profit_millions")) + _safe_float(member.get("estimated_profit_millions"))
                row["investment_share_millions"] = _safe_float(row.get("investment_share_millions")) + _safe_float(member.get("investment_share_millions"))
        meaningful = [
            row for row in rows.values()
            if abs(_safe_float(row.get("estimated_loot_millions"))) > 1e-9
            or abs(_safe_float(row.get("estimated_profit_millions"))) > 1e-9
            or abs(_safe_float(row.get("investment_share_millions"))) > 1e-9
        ]
        return sorted(meaningful, key=lambda row: str(row.get("name", "")).casefold())

    @staticmethod
    def aggregate_reimbursements(runs: Iterable[dict[str, object]]) -> dict[str, dict[str, object]]:
        """Net archived run reimbursements into one zero-sum balance per pilot.

        A positive ``balance_isk`` means the pilot must receive reimbursement in
        addition to the loot-sale credit. A negative balance means that amount
        is deducted from the pilot's sale payment instead of being paid up-front.
        Opposite transfers across different runs cancel automatically.
        """
        rows: dict[str, dict[str, object]] = {}

        def ensure(member_id: object, name: object) -> tuple[str, dict[str, object]]:
            clean_id = str(member_id or "").strip()
            clean_name = str(name or "").strip()
            key = clean_id or f"name:{clean_name.casefold()}"
            row = rows.setdefault(key, {
                "member_id": clean_id,
                "name": clean_name or clean_id,
                "balance_isk": 0,
            })
            if clean_name and not str(row.get("name", "") or "").strip():
                row["name"] = clean_name
            return key, row

        for run in runs:
            if not isinstance(run, dict):
                continue
            transfers = run.get("reimbursement_transfers", [])
            if not isinstance(transfers, list):
                continue
            for transfer in transfers:
                if not isinstance(transfer, dict):
                    continue
                amount_isk = int(round(max(0.0, _safe_float(transfer.get("amount_millions"))) * 1_000_000.0))
                if amount_isk <= 0:
                    continue
                _from_key, from_row = ensure(transfer.get("from_member_id"), transfer.get("from_name"))
                _to_key, to_row = ensure(transfer.get("to_member_id"), transfer.get("to_name"))
                from_row["balance_isk"] = _safe_int(from_row.get("balance_isk")) - amount_isk
                to_row["balance_isk"] = _safe_int(to_row.get("balance_isk")) + amount_isk
        return rows

    @classmethod
    def payout_preview(
        cls,
        runs: Iterable[dict[str, object]],
        net_sale_isk: int,
    ) -> list[dict[str, object]]:
        selected_runs = [dict(run) for run in runs if isinstance(run, dict)]
        amount = max(0, _safe_int(net_sale_isk))
        rows = cls.aggregate_member_weights(selected_runs)
        reimbursements = cls.aggregate_reimbursements(selected_runs)

        # A reimbursement-only participant still needs to appear in the final
        # settlement even when their loot weight is zero.
        row_keys = {
            (str(row.get("member_id", "") or "") or f"name:{str(row.get('name', '')).casefold()}")
            for row in rows
        }
        for key, reimbursement in reimbursements.items():
            if key in row_keys:
                continue
            rows.append({
                "member_id": str(reimbursement.get("member_id", "") or ""),
                "name": str(reimbursement.get("name", "") or ""),
                "estimated_loot_millions": 0.0,
                "estimated_profit_millions": 0.0,
                "investment_share_millions": 0.0,
            })
        rows.sort(key=lambda row: str(row.get("name", "")).casefold())

        positive = [row for row in rows if _safe_float(row.get("estimated_loot_millions")) > 0]
        total_weight = sum(_safe_float(row.get("estimated_loot_millions")) for row in positive)
        payout_by_key: dict[str, int] = {}
        if total_weight > 0 and amount > 0:
            allocations: list[tuple[dict[str, object], int, float]] = []
            allocated = 0
            for row in positive:
                weight = _safe_float(row.get("estimated_loot_millions"))
                exact = amount * weight / total_weight
                floor_value = int(exact)
                allocated += floor_value
                allocations.append((row, floor_value, exact - floor_value))
            remainder = amount - allocated
            allocations.sort(key=lambda item: (-item[2], str(item[0].get("name", "")).casefold()))
            for index in range(remainder):
                row, floor_value, fraction = allocations[index % len(allocations)]
                allocations[index % len(allocations)] = (row, floor_value + 1, fraction)
            for row, payout, _fraction in allocations:
                key = str(row.get("member_id", "") or "") or f"name:{str(row.get('name', '')).casefold()}"
                payout_by_key[key] = payout

        for row in rows:
            weight = _safe_float(row.get("estimated_loot_millions"))
            key = str(row.get("member_id", "") or "") or f"name:{str(row.get('name', '')).casefold()}"
            gross = int(payout_by_key.get(key, 0))
            balance = _safe_int(reimbursements.get(key, {}).get("balance_isk"))
            deduction = max(0, -balance)
            reimbursement = max(0, balance)
            final_payment = gross - deduction + reimbursement
            row["share_percent"] = (weight / total_weight * 100.0) if total_weight > 0 else 0.0
            row["gross_payout_isk"] = gross
            row["reimbursement_deduction_isk"] = deduction
            row["reimbursement_receive_isk"] = reimbursement
            row["reimbursement_balance_isk"] = balance
            row["payout_isk"] = final_payment
            # Profit belongs to the 10/10 result itself. Reimbursement only
            # changes the transfer that settles who fronted the purchase; it
            # must never inflate or reduce the run profit.
            investment_isk = int(round(_safe_float(row.get("investment_share_millions")) * 1_000_000.0))
            row["actual_profit_isk"] = gross - investment_isk

        # Reimbursements are zero-sum. If legacy/incomplete data breaks that
        # invariant, preserve the real-sale amount rather than silently creating
        # or destroying ISK in the settlement.
        delta = amount - sum(_safe_int(row.get("payout_isk")) for row in rows)
        if rows and delta:
            candidates = sorted(rows, key=lambda row: (-_safe_int(row.get("gross_payout_isk")), str(row.get("name", "")).casefold()))
            candidates[0]["payout_isk"] = max(0, _safe_int(candidates[0].get("payout_isk")) + delta)
            # Keep profit based on the allocated loot credit, not on any
            # reimbursement correction applied to the transfer.
        return rows

    def settle_runs(
        self,
        run_ids: Iterable[str],
        *,
        net_sale_isk: int,
        note: str = "",
        receipt_text: str = "",
    ) -> dict[str, object]:
        ids = {str(value or "").strip() for value in run_ids if str(value or "").strip()}
        if not ids:
            raise ValueError("No runs selected")
        amount = max(0, _safe_int(net_sale_isk))
        if amount <= 0:
            raise ValueError("Net sale must be greater than zero")
        ledger = self.load()
        raw_runs = ledger.get("runs", [])
        runs = [dict(item) for item in raw_runs if isinstance(item, dict)] if isinstance(raw_runs, list) else []
        selected = [run for run in runs if str(run.get("id", "")) in ids and not bool(run.get("settled", False))]
        if not selected:
            raise ValueError("Selected runs are already settled or unavailable")
        payouts = self.payout_preview(selected, amount)
        if not any(int(row.get("payout_isk", 0) or 0) > 0 for row in payouts):
            raise ValueError("Selected runs have no recorded loot shares")
        settlement_id = uuid.uuid4().hex
        settlement = {
            "id": settlement_id,
            "created_at": datetime.now().isoformat(timespec="seconds"),
            "run_ids": [str(run.get("id", "")) for run in selected],
            "run_names": [str(run.get("name", "")) for run in selected],
            "net_sale_isk": amount,
            "note": str(note or "").strip(),
            "payouts": payouts,
            "receipt_text": str(receipt_text or "").strip(),
        }
        for run in runs:
            if str(run.get("id", "")) in settlement["run_ids"]:
                run["settled"] = True
                run["settlement_id"] = settlement_id
        raw_settlements = ledger.get("settlements", [])
        settlements = [dict(item) for item in raw_settlements if isinstance(item, dict)] if isinstance(raw_settlements, list) else []
        settlements.append(settlement)
        ledger["runs"] = runs
        ledger["settlements"] = settlements
        self.save(ledger, reason="settle-loot")
        return settlement

    def export_json(self, destination: Path) -> Path:
        destination = Path(destination)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(
            json.dumps(self.load(), ensure_ascii=False, indent=2), encoding="utf-8"
        )
        return destination

    def export_csv(self, destination: Path) -> Path:
        """Export an Excel-friendly audit table without duplicating sale payouts.

        ``run_member`` rows preserve the per-run estimate/history. Actual sale
        payouts belong to a settlement that can span several runs, so they are
        emitted once as ``settlement_member`` rows instead of being repeated on
        every run row (which would make spreadsheet sums dangerously wrong).
        """
        destination = Path(destination)
        destination.parent.mkdir(parents=True, exist_ok=True)
        ledger = self.load()
        settlements = [
            dict(item) for item in ledger.get("settlements", []) if isinstance(item, dict)
        ] if isinstance(ledger.get("settlements", []), list) else []
        fields = [
            "record_type", "run_id", "run_name", "run_closed_at", "run_settled",
            "member_id", "member_name", "estimated_loot_millions",
            "investment_share_millions", "estimated_profit_millions",
            "settlement_id", "net_sale_isk", "actual_payout_isk", "actual_profit_isk",
        ]
        with destination.open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields)
            writer.writeheader()
            runs = ledger.get("runs", [])
            if isinstance(runs, list):
                for run in runs:
                    if not isinstance(run, dict):
                        continue
                    members = run.get("members", [])
                    if not isinstance(members, list):
                        members = []
                    for member in members:
                        if not isinstance(member, dict):
                            continue
                        writer.writerow({
                            "record_type": "run_member",
                            "run_id": str(run.get("id", "") or ""),
                            "run_name": str(run.get("name", "") or ""),
                            "run_closed_at": str(run.get("closed_at", "") or ""),
                            "run_settled": bool(run.get("settled", False)),
                            "member_id": str(member.get("member_id", "") or ""),
                            "member_name": str(member.get("name", "") or ""),
                            "estimated_loot_millions": _safe_float(member.get("estimated_loot_share_millions")),
                            "investment_share_millions": _safe_float(member.get("investment_share_millions")),
                            "estimated_profit_millions": _safe_float(member.get("estimated_profit_millions")),
                            "settlement_id": str(run.get("settlement_id", "") or ""),
                            "net_sale_isk": "",
                            "actual_payout_isk": "",
                            "actual_profit_isk": "",
                        })
            for settlement in settlements:
                run_names = settlement.get("run_names", [])
                joined_names = " | ".join(str(value) for value in run_names) if isinstance(run_names, list) else ""
                payouts = settlement.get("payouts", [])
                if not isinstance(payouts, list):
                    continue
                for payout in payouts:
                    if not isinstance(payout, dict):
                        continue
                    writer.writerow({
                        "record_type": "settlement_member",
                        "run_id": "",
                        "run_name": joined_names,
                        "run_closed_at": str(settlement.get("created_at", "") or ""),
                        "run_settled": True,
                        "member_id": str(payout.get("member_id", "") or ""),
                        "member_name": str(payout.get("name", "") or ""),
                        "estimated_loot_millions": _safe_float(payout.get("estimated_loot_millions")),
                        "investment_share_millions": _safe_float(payout.get("investment_share_millions")),
                        "estimated_profit_millions": _safe_float(payout.get("estimated_profit_millions")),
                        "settlement_id": str(settlement.get("id", "") or ""),
                        "net_sale_isk": int(settlement.get("net_sale_isk", 0) or 0),
                        "actual_payout_isk": int(payout.get("payout_isk", 0) or 0),
                        "actual_profit_isk": int(payout.get("actual_profit_isk", 0) or 0),
                    })
        return destination
