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
