from collections import defaultdict
from typing import Sequence

from src.models import Session
from src.sweep_line import compute_max_concurrency
from src.utils import validate_sessions


def _check_room_overlaps(by_room: dict[int, list[Session]]) -> list[str]:
    errors: list[str] = []
    for room_id, room_sessions in sorted(by_room.items()):
        ordered = sorted(room_sessions, key=lambda s: (s.start, s.finish, s.id))
        for prev_session, curr_session in zip(ordered, ordered[1:]):
            if prev_session.finish > curr_session.start:
                errors.append(
                    f"Room {room_id}: session {prev_session.id} "
                    f"[{prev_session.start}, {prev_session.finish}) overlaps "
                    f"session {curr_session.id} [{curr_session.start}, "
                    f"{curr_session.finish})"
                )
    return errors


def validate_allocation(
    sessions: Sequence[Session],
    assignments: dict[int, int],
    rooms_used: int,
    expected_max_concurrency: int | None = None,
) -> tuple[bool, list[str]]:
    """Verify overlap safety, bijection, room contiguity, and optimality.

    Args:
        sessions: Input Session sequence.
        assignments: Mapping of session.id to 1-based room number.
        rooms_used: Total number of rooms reported by the algorithm.
        expected_max_concurrency: Optional precomputed concurrency oracle.

    Returns:
        (True, []) if valid, otherwise (False, list_of_error_messages).

    Complexity:
        O(n log n) time, O(n) space.
    """
    validated = validate_sessions(sessions)
    errors: list[str] = []

    if (
        isinstance(rooms_used, bool)
        or not isinstance(rooms_used, int)
        or rooms_used < 0
    ):
        return False, [f"Invalid rooms_used: {rooms_used}"]

    expected_ids = {s.id for s in validated}
    assigned_ids = set(assignments.keys())
    if expected_ids != assigned_ids:
        missing = sorted(expected_ids - assigned_ids)
        extra = sorted(assigned_ids - expected_ids)
        errors.append(
            f"Assignment key mismatch: missing={missing[:5]}, extra={extra[:5]}"
        )
        return False, errors

    by_room: dict[int, list[Session]] = defaultdict(list)
    for session in validated:
        room_id = assignments[session.id]
        if isinstance(room_id, bool) or not isinstance(room_id, int):
            errors.append(f"Session {session.id}: room id must be int, got {room_id}")
            continue
        if room_id < 1 or room_id > rooms_used:
            errors.append(
                f"Session {session.id}: room {room_id} outside 1..{rooms_used}"
            )
            continue
        by_room[room_id].append(session)

    if rooms_used > 0 and set(by_room.keys()) != set(range(1, rooms_used + 1)):
        errors.append(
            f"Room ids are not contiguous 1..{rooms_used}: got {sorted(by_room.keys())}"
        )

    errors.extend(_check_room_overlaps(by_room))

    oracle = (
        compute_max_concurrency(validated)
        if expected_max_concurrency is None
        else expected_max_concurrency
    )
    if rooms_used != oracle:
        errors.append(
            f"Room count {rooms_used} does not equal max concurrency {oracle}"
        )

    return len(errors) == 0, errors


def assert_valid_allocation(
    sessions: Sequence[Session],
    assignments: dict[int, int],
    rooms_used: int,
    expected_max_concurrency: int | None = None,
) -> None:
    """Raise AssertionError if the room allocation fails any validation rule."""
    is_valid, errors = validate_allocation(
        sessions, assignments, rooms_used, expected_max_concurrency
    )
    if not is_valid:
        raise AssertionError("; ".join(errors))
