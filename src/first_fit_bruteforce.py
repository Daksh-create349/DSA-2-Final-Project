from typing import Sequence

from src.models import Number, Session
from src.utils import make_stats, sort_sessions_by_start, validate_sessions


def allocate_rooms_bruteforce(
    sessions: Sequence[Session],
) -> tuple[dict[int, int], int, dict[str, int]]:
    """Assign sessions by linearly scanning open rooms; O(n log n + n*k) time."""
    ordered = sort_sessions_by_start(validate_sessions(sessions))
    if not ordered:
        return {}, 0, make_stats()

    room_finishes: list[Number] = []
    assignments: dict[int, int] = {}
    comparisons = 0

    for session in ordered:
        chosen_room = 0
        for index, finish_time in enumerate(room_finishes):
            comparisons += 1
            if finish_time <= session.start:
                chosen_room = index + 1
                room_finishes[index] = session.finish
                break

        if chosen_room == 0:
            room_finishes.append(session.finish)
            chosen_room = len(room_finishes)

        assignments[session.id] = chosen_room

    return assignments, len(room_finishes), make_stats(comparisons=comparisons)
