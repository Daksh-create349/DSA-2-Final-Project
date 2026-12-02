import heapq
from typing import Sequence

from src.models import Number, Session
from src.utils import make_stats, sort_sessions_by_start, validate_sessions


def _run_greedy_heap(
    sessions: Sequence[Session], allow_equal_boundary: bool
) -> tuple[dict[int, int], int, dict[str, int]]:
    ordered = sort_sessions_by_start(validate_sessions(sessions))
    if not ordered:
        return {}, 0, make_stats()

    # Heap stores (room_finish_time, room_id) so heap[0] is always the earliest-free room.
    free_heap: list[tuple[Number, int]] = []
    assignments: dict[int, int] = {}
    rooms_used = 0
    comparisons = 0
    heap_pushes = 0
    heap_pops = 0

    for session in ordered:
        can_reuse = False
        if free_heap:
            comparisons += 1
            earliest_finish = free_heap[0][0]
            if allow_equal_boundary:
                # <= because a room freeing at t can host a session starting at t.
                can_reuse = earliest_finish <= session.start
            else:
                can_reuse = earliest_finish < session.start

        if can_reuse:
            _, room_id = heapq.heappop(free_heap)
            heap_pops += 1
        else:
            rooms_used += 1
            room_id = rooms_used

        assignments[session.id] = room_id
        heapq.heappush(free_heap, (session.finish, room_id))
        heap_pushes += 1

    stats = make_stats(
        comparisons=comparisons,
        heap_pushes=heap_pushes,
        heap_pops=heap_pops,
    )
    return assignments, rooms_used, stats


def allocate_rooms_greedy(
    sessions: Sequence[Session],
) -> tuple[dict[int, int], int, dict[str, int]]:
    """Assign sessions to minimum rooms using start-time sorting and a min-heap.

    Args:
        sessions: Sequence of validated Session objects on [start, finish).

    Returns:
        Tuple of (session_id -> 1-based room_id, rooms_used, operation stats).

    Complexity:
        O(n log n) time, O(k) heap space plus O(n) for sorted list and output.
    """
    return _run_greedy_heap(sessions, allow_equal_boundary=True)


def allocate_rooms_strict_lt(
    sessions: Sequence[Session],
) -> tuple[dict[int, int], int, dict[str, int]]:
    """Demonstrate the flawed strict-< reuse rule that wastes rooms at touch points.

    Args:
        sessions: Sequence of Session objects.

    Returns:
        Tuple of (session_id -> 1-based room_id, rooms_used, operation stats).

    Complexity:
        O(n log n) time, O(n) space.
    """
    return _run_greedy_heap(sessions, allow_equal_boundary=False)
