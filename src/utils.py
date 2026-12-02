from typing import Sequence

from src.models import MAX_SESSIONS, Session


def validate_sessions(sessions: Sequence[Session]) -> list[Session]:
    """Validate input collection, types, bounds, and id uniqueness.

    Args:
        sessions: Sequence of Session objects.

    Returns:
        A shallow list copy of the validated sessions.

    Complexity:
        O(n) time and O(n) auxiliary space for the seen-id set.
    """
    if isinstance(sessions, (str, bytes)) or not isinstance(sessions, Sequence):
        raise ValueError(
            f"sessions must be a sequence of Session, got {type(sessions).__name__}"
        )
    if len(sessions) > MAX_SESSIONS:
        raise ValueError(
            f"Too many sessions ({len(sessions)}); maximum allowed is {MAX_SESSIONS}"
        )
    seen_ids: set[int] = set()
    validated: list[Session] = []
    for index, item in enumerate(sessions):
        if not isinstance(item, Session):
            raise ValueError(
                f"Item at index {index} must be a Session, got {type(item).__name__}"
            )
        if item.id in seen_ids:
            raise ValueError(f"Duplicate session id: {item.id}")
        seen_ids.add(item.id)
        validated.append(item)
    return validated


def sort_sessions_by_start(sessions: Sequence[Session]) -> list[Session]:
    """Return sessions sorted by (start, finish, id) for deterministic runs.

    Args:
        sessions: Validated sequence of Session objects.

    Returns:
        New list sorted by start time, then finish time, then id.

    Complexity:
        O(n log n) time, O(n) space.
    """
    return sorted(sessions, key=lambda s: (s.start, s.finish, s.id))


def make_stats(
    comparisons: int = 0, heap_pushes: int = 0, heap_pops: int = 0
) -> dict[str, int]:
    """Create an operation-counter dictionary with standard keys."""
    return {
        "comparisons": comparisons,
        "heap_pushes": heap_pushes,
        "heap_pops": heap_pops,
    }
