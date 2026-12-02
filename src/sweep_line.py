from typing import Sequence

from src.models import Number, Session
from src.utils import make_stats, validate_sessions


def compute_max_concurrency(sessions: Sequence[Session]) -> int:
    """Compute the maximum number of overlapping sessions at any instant.

    Args:
        sessions: Sequence of Session objects on [start, finish).

    Returns:
        Maximum number of active sessions simultaneously.

    Complexity:
        O(n log n) time, O(n) space for the event list.
    """
    validated = validate_sessions(sessions)
    if not validated:
        return 0

    events: list[tuple[Number, int]] = []
    for session in validated:
        # -1 < +1 ensures finish events run before start events at equal times.
        events.append((session.finish, -1))
        events.append((session.start, 1))
    events.sort()

    active = 0
    max_active = 0
    for _, delta in events:
        active += delta
        if active > max_active:
            max_active = active
    return max_active


def allocate_rooms_sweep(
    sessions: Sequence[Session],
) -> tuple[dict[int, int], int, dict[str, int]]:
    """Assign sessions to minimum rooms using sweep-line events and a free-room stack.

    Args:
        sessions: Sequence of Session objects on [start, finish).

    Returns:
        Tuple of (session_id -> 1-based room_id, rooms_used, operation stats).

    Complexity:
        O(n log n) time, O(n) space for events and output.
    """
    validated = validate_sessions(sessions)
    if not validated:
        return {}, 0, make_stats()

    events: list[tuple[Number, int, int]] = []
    for session in validated:
        events.append((session.finish, -1, session.id))
        events.append((session.start, 1, session.id))
    events.sort()

    free_rooms: list[int] = []
    assignments: dict[int, int] = {}
    rooms_used = 0
    comparisons = 0

    for _, delta, session_id in events:
        comparisons += 1
        if delta == -1:
            free_rooms.append(assignments[session_id])
        else:
            if free_rooms:
                room_id = free_rooms.pop()
            else:
                rooms_used += 1
                room_id = rooms_used
            assignments[session_id] = room_id

    return assignments, rooms_used, make_stats(comparisons=comparisons)
