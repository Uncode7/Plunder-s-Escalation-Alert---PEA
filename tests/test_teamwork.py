from app.teamwork import calculate_teamwork, complete_run_escalations, member_for_character


def test_two_buyers_and_partial_participation_are_split_per_escalation():
    members = [
        {"id": "a", "name": "A", "active": True},
        {"id": "b", "name": "B", "active": True},
        {"id": "c", "name": "C", "active": True},
    ]
    escalations = [
        {"id": "1", "status": "completed", "payer_member_id": "a", "participants": ["a", "b", "c"], "investment_millions": 150, "loot_millions": 600},
        {"id": "2", "status": "completed", "payer_member_id": "b", "participants": ["a", "b"], "investment_millions": 100, "loot_millions": 300},
    ]
    result = calculate_teamwork(members, escalations)
    rows = {row["member_id"]: row for row in result["members"]}
    # A<->B reimbursements cancel each other, so only C still owes A.
    assert rows["a"]["pay_now"] == 0
    assert rows["b"]["pay_now"] == 0
    assert rows["c"]["pay_now"] == 50
    assert rows["a"]["receive_reimbursement"] == 50
    assert rows["b"]["receive_reimbursement"] == 0
    assert rows["c"]["investment_share"] == 50
    assert rows["c"]["loot_share"] == 200


def test_projection_uses_only_active_people_and_configurable_minimum_loot():
    members = [
        {"id": "a", "name": "A", "active": True},
        {"id": "b", "name": "B", "active": True},
        {"id": "c", "name": "C", "active": False},
    ]
    result = calculate_teamwork(
        members,
        [],
        remaining_investments_millions=[150, 150],
        minimum_loot_millions=220,
    )
    rows = {row["member_id"]: row for row in result["members"]}
    assert rows["a"]["projected_remaining_investment_share"] == 150
    assert rows["a"]["projected_minimum_loot_share"] == 220
    assert rows["a"]["projected_minimum_profit"] == 70
    assert rows["c"]["projected_remaining_investment_share"] == 0


def test_aliases_collapse_alts_into_one_person():
    members = [{"id": "a", "name": "Plunder", "aliases": ["Plunder Cyno"], "character_ids": [123]}]
    assert member_for_character(members, "Plunder Cyno") == "a"
    assert member_for_character(members, "Anything", 123) == "a"


def test_opposite_payments_are_netted_to_one_transfer():
    members = [
        {"id": "a", "name": "Alice", "active": True},
        {"id": "b", "name": "Bob", "active": True},
    ]
    escalations = [
        {
            "id": "1", "status": "completed", "payer_member_id": "b",
            "participants": ["a", "b"], "investment_millions": 100, "loot_millions": 0,
        },
        {
            "id": "2", "status": "completed", "payer_member_id": "a",
            "participants": ["a", "b"], "investment_millions": 140, "loot_millions": 0,
        },
    ]
    result = calculate_teamwork(members, escalations)
    assert result["transfers"] == [{
        "from_member_id": "b",
        "from_name": "Bob",
        "to_member_id": "a",
        "to_name": "Alice",
        "amount_millions": 20.0,
    }]
    rows = {row["member_id"]: row for row in result["members"]}
    assert rows["a"]["pay_now"] == 0
    assert rows["a"]["receive_reimbursement"] == 20
    assert rows["b"]["pay_now"] == 20
    assert rows["b"]["receive_reimbursement"] == 0


def test_pending_minimum_loot_is_split_per_person_not_duplicated_per_member():
    members = [
        {"id": "a", "name": "A", "active": True},
        {"id": "b", "name": "B", "active": True},
        {"id": "c", "name": "C", "active": True},
        {"id": "d", "name": "D", "active": True},
        {"id": "e", "name": "E", "active": True},
    ]
    escalations = [
        {
            "id": str(index), "status": "active", "payer_member_id": "a",
            "participants": ["a", "b", "c", "d", "e"],
            "investment_millions": 150, "loot_millions": 0,
        }
        for index in range(6)
    ]
    result = calculate_teamwork(members, escalations, minimum_loot_millions=220)
    rows = {row["member_id"]: row for row in result["members"]}
    assert result["projected_minimum_total_loot"] == 1320
    assert rows["a"]["projected_minimum_loot_share"] == 264
    assert rows["e"]["projected_minimum_loot_share"] == 264


def test_finishing_a_run_marks_every_teamwork_escalation_completed() -> None:
    values = [
        {"id": "a", "status": "active", "system": "AAA", "completed_at": ""},
        {"id": "b", "status": "failed", "system": "BBB", "completed_at": "2026-08-10T10:00:00"},
    ]
    completed = complete_run_escalations(values, "2026-08-11T01:00:00")
    assert [row["status"] for row in completed] == ["completed", "completed"]
    assert completed[0]["completed_at"] == "2026-08-11T01:00:00"
    assert completed[1]["completed_at"] == "2026-08-10T10:00:00"
