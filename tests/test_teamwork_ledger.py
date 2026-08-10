from pathlib import Path

from app.teamwork import calculate_teamwork
from app.teamwork_ledger import TeamworkLedgerStore


def _members():
    return [
        {"id": "a", "name": "Alice", "active": True},
        {"id": "b", "name": "Bob", "active": True},
        {"id": "c", "name": "Carol", "active": True},
    ]


def _run_escalations():
    return [
        {
            "id": "1",
            "status": "completed",
            "payer_member_id": "a",
            "participants": ["a", "b", "c"],
            "investment_millions": 150,
            "loot_millions": 600,
        },
        {
            "id": "2",
            "status": "completed",
            "payer_member_id": "b",
            "participants": ["a", "b"],
            "investment_millions": 100,
            "loot_millions": 300,
        },
    ]


def test_archive_is_separate_atomic_ledger_and_backups(tmp_path: Path):
    store = TeamworkLedgerStore(tmp_path / "ledger.json", tmp_path / "backups")
    result = calculate_teamwork(_members(), _run_escalations())
    first = store.archive_run(
        name="Run 1",
        members=_members(),
        escalations=_run_escalations(),
        result=result,
        minimum_loot_millions=220,
    )
    assert first["name"] == "Run 1"
    assert store.path.exists()
    assert len(store.unsettled_runs()) == 1

    store.archive_run(
        name="Run 2",
        members=_members(),
        escalations=_run_escalations(),
        result=result,
        minimum_loot_millions=220,
    )
    backups = list((tmp_path / "backups").glob("teamwork-ledger-*.json"))
    assert backups, "the previous ledger must be snapshotted before mutation"


def test_actual_sale_is_distributed_by_recorded_loot_weight_exactly(tmp_path: Path):
    store = TeamworkLedgerStore(tmp_path / "ledger.json", tmp_path / "backups")
    result = calculate_teamwork(_members(), _run_escalations())
    run = store.archive_run(
        name="Run",
        members=_members(),
        escalations=_run_escalations(),
        result=result,
        minimum_loot_millions=220,
    )
    payouts = store.payout_preview([run], 1_000_000_001)
    by_name = {row["name"]: row for row in payouts}
    # Loot shares: Alice 350, Bob 350, Carol 200 = 900 total.
    assert round(by_name["Alice"]["share_percent"], 6) == round(350 / 900 * 100, 6)
    assert round(by_name["Carol"]["share_percent"], 6) == round(200 / 900 * 100, 6)
    assert sum(int(row["payout_isk"]) for row in payouts) == 1_000_000_001
    # Reimbursement changes the transfer only; 10/10 profit uses loot credit minus archived cost.
    assert by_name["Carol"]["actual_profit_isk"] == by_name["Carol"]["gross_payout_isk"] - 50_000_000


def test_settlement_marks_runs_paid_but_keeps_history(tmp_path: Path):
    store = TeamworkLedgerStore(tmp_path / "ledger.json", tmp_path / "backups")
    result = calculate_teamwork(_members(), _run_escalations())
    ids = []
    for index in range(3):
        run = store.archive_run(
            name=f"Run {index + 1}",
            members=_members(),
            escalations=_run_escalations(),
            result=result,
            minimum_loot_millions=220,
        )
        ids.append(run["id"])
    settlement = store.settle_runs(ids, net_sale_isk=2_500_000_000)
    assert sum(int(row["payout_isk"]) for row in settlement["payouts"]) == 2_500_000_000
    assert store.unsettled_runs() == []
    assert len(store.runs()) == 3
    assert len(store.settlements()) == 1


def test_csv_and_json_exports_are_available(tmp_path: Path):
    store = TeamworkLedgerStore(tmp_path / "ledger.json", tmp_path / "backups")
    result = calculate_teamwork(_members(), _run_escalations())
    store.archive_run(
        name="Run",
        members=_members(),
        escalations=_run_escalations(),
        result=result,
        minimum_loot_millions=220,
    )
    csv_path = store.export_csv(tmp_path / "history.csv")
    json_path = store.export_json(tmp_path / "history.json")
    csv_text = csv_path.read_text(encoding="utf-8-sig")
    assert "run_member" in csv_text
    assert '"runs"' in json_path.read_text(encoding="utf-8")


def test_csv_records_batch_payout_once_in_settlement_rows(tmp_path: Path):
    store = TeamworkLedgerStore(tmp_path / "ledger.json", tmp_path / "backups")
    result = calculate_teamwork(_members(), _run_escalations())
    run_ids = []
    for index in range(2):
        run = store.archive_run(
            name=f"Run {index + 1}", members=_members(), escalations=_run_escalations(),
            result=result, minimum_loot_millions=220,
        )
        run_ids.append(run["id"])
    settlement = store.settle_runs(run_ids, net_sale_isk=2_000_000_003)
    csv_path = store.export_csv(tmp_path / "history.csv")
    rows = __import__("csv").DictReader(csv_path.open(encoding="utf-8-sig", newline=""))
    exported = list(rows)
    settlement_rows = [row for row in exported if row["record_type"] == "settlement_member"]
    run_rows = [row for row in exported if row["record_type"] == "run_member"]
    assert sum(int(row["actual_payout_isk"]) for row in settlement_rows) == 2_000_000_003
    assert all(row["actual_payout_isk"] == "" for row in run_rows)
    assert len(settlement_rows) == len(settlement["payouts"])


def test_monthly_archive_survives_working_history_clear(tmp_path: Path):
    store = TeamworkLedgerStore(
        tmp_path / "ledger.json",
        tmp_path / "backups",
        tmp_path / "monthly",
    )
    result = calculate_teamwork(_members(), _run_escalations())
    run = store.archive_run(
        name="Monthly Run",
        members=_members(),
        escalations=_run_escalations(),
        result=result,
        minimum_loot_millions=220,
    )
    monthly_files = store.monthly_files()
    assert len(monthly_files) == 1
    monthly_before = __import__("json").loads(monthly_files[0].read_text(encoding="utf-8"))
    assert any(item.get("id") == run["id"] for item in monthly_before["runs"])

    backup = store.clear_history()
    assert backup is not None and backup.exists()
    assert store.runs() == []
    assert store.settlements() == []

    monthly_after = __import__("json").loads(monthly_files[0].read_text(encoding="utf-8"))
    assert any(item.get("id") == run["id"] for item in monthly_after["runs"])


def test_import_history_merges_without_duplicate_ids(tmp_path: Path):
    source_store = TeamworkLedgerStore(
        tmp_path / "source-ledger.json",
        tmp_path / "source-backups",
        tmp_path / "source-monthly",
    )
    result = calculate_teamwork(_members(), _run_escalations())
    source_store.archive_run(
        name="Imported Run",
        members=_members(),
        escalations=_run_escalations(),
        result=result,
        minimum_loot_millions=220,
    )
    exported = source_store.export_json(tmp_path / "exported.json")

    destination = TeamworkLedgerStore(
        tmp_path / "destination-ledger.json",
        tmp_path / "destination-backups",
        tmp_path / "destination-monthly",
    )
    first = destination.import_json(exported)
    second = destination.import_json(exported)
    assert first["runs"] == 1
    assert second["runs"] == 0
    assert len(destination.runs()) == 1
    assert destination.monthly_files()
