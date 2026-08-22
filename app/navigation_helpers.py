from __future__ import annotations
from typing import Iterable

def find_route_segment(
    route_systems: Iterable[str], leg_distances: Iterable[float],
    origin: str, destination: str,
) -> tuple[int, int, tuple[float, ...]] | None:
    systems = [str(system).upper() for system in route_systems]
    legs = [float(distance) for distance in leg_distances]
    start_name = origin.strip().upper()
    end_name = destination.strip().upper()
    for start in range(len(systems) - 1):
        if systems[start] != start_name:
            continue
        for end in range(start + 1, len(systems)):
            if systems[end] != end_name:
                continue
            segment = tuple(legs[start:end])
            if len(segment) == end - start:
                return start, end, segment
    return None
