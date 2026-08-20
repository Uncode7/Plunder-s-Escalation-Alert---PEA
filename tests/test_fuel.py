from app.fuel import (
    BLACK_OPS_SHIPS,
    estimate_black_ops_fuel,
)


def test_solo_jump_uses_ship_isotope_and_jfc_reduction() -> None:
    estimate = estimate_black_ops_fuel(
        [4.0, 2.0],
        "Panther",
        jump_fuel_conservation_level=5,
        passenger_count=0,
        isotope_price=500.0,
    )
    assert estimate.ship == BLACK_OPS_SHIPS["Panther"]
    assert estimate.jump_units == 2100
    assert estimate.conduit_units == 0
    assert estimate.total_units == 2100
    assert estimate.estimated_cost_isk == 1_050_000.0


def test_conduit_cost_is_fixed_for_the_fleet_not_per_passenger() -> None:
    one_passenger = estimate_black_ops_fuel([3.25], "Redeemer", 4, 1)
    thirty_passengers = estimate_black_ops_fuel([3.25], "Redeemer", 4, 30)
    assert one_passenger.jump_units == thirty_passengers.jump_units
    assert one_passenger.conduit_units == 1000
    assert thirty_passengers.conduit_units == 1000
    assert one_passenger.total_units == thirty_passengers.total_units


def test_passenger_count_is_limited_to_current_ship_capacity() -> None:
    estimate = estimate_black_ops_fuel([1.0], "Sin", 0, 99)
    assert estimate.passenger_count == 30


def test_panther_example_uses_flat_conduit_charge() -> None:
    estimate = estimate_black_ops_fuel([3.843], "Panther", 5, 1)
    assert estimate.jump_units == 1346
    assert estimate.conduit_units == 1000
    assert estimate.total_units == 2346


def test_panther_jfc_four_matches_in_game_consumption_per_light_year() -> None:
    one_ly = estimate_black_ops_fuel([1.0], "Panther", 4, 0)
    route = estimate_black_ops_fuel([5.0, 5.0, 5.52], "Panther", 4, 1)
    assert one_ly.jump_units == 420
    assert route.jump_units == 6519
    assert route.conduit_units == 3000
    assert route.total_units == 9519


def test_jump_freighter_skill_stacks_with_jump_fuel_conservation() -> None:
    from app.fuel import FALLBACK_JUMP_SHIPS, estimate_jump_fuel

    rhea = FALLBACK_JUMP_SHIPS["Rhea"]
    estimate = estimate_jump_fuel(
        [1.0], rhea,
        jump_fuel_conservation_level=5,
        jump_freighters_level=5,
    )
    assert estimate.jump_fuel_conservation_level == 5
    assert estimate.jump_freighters_level == 5
    assert estimate.jump_units == 2500


def test_jump_freighters_skill_does_not_reduce_rorqual_fuel() -> None:
    from app.fuel import FALLBACK_JUMP_SHIPS, estimate_jump_fuel

    rorqual = FALLBACK_JUMP_SHIPS["Rorqual"]
    estimate = estimate_jump_fuel(
        [1.0], rorqual,
        jump_fuel_conservation_level=5,
        jump_freighters_level=5,
    )
    assert estimate.jump_freighters_level == 0
    assert estimate.jump_units == 2000
