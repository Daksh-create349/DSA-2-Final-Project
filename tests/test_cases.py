import random

import pytest

from src.first_fit_bruteforce import allocate_rooms_bruteforce
from src.generators import (
    SEED,
    generate_disjoint_clusters,
    generate_fully_overlapping,
    generate_many_ties,
    generate_nested,
    generate_no_overlap,
    generate_random,
    generate_small_bounded,
    generate_sorted_and_shuffled,
)
from src.greedy_heap import allocate_rooms_greedy, allocate_rooms_strict_lt
from src.models import MAX_SESSIONS, MAX_TIME, Session
from src.sweep_line import allocate_rooms_sweep, compute_max_concurrency
from src.utils import validate_sessions
from src.validator import assert_valid_allocation, validate_allocation

ALGORITHMS = [
    ("greedy_heap", allocate_rooms_greedy),
    ("first_fit_bruteforce", allocate_rooms_bruteforce),
    ("sweep_line", allocate_rooms_sweep),
]


def _run_and_verify_all(
    sessions: list[Session], expected_rooms: int | None = None
) -> int:
    oracle = compute_max_concurrency(sessions)
    if expected_rooms is not None:
        assert oracle == expected_rooms, (
            f"Expected max concurrency {expected_rooms}, got {oracle}"
        )

    for name, fn in ALGORITHMS:
        assignments, rooms_used, _ = fn(sessions)
        assert rooms_used == oracle, (
            f"{name} used {rooms_used} rooms, expected {oracle}"
        )
        assert_valid_allocation(sessions, assignments, rooms_used, oracle)
    return oracle


def test_empty_input_uses_zero_rooms() -> None:
    _run_and_verify_all([], expected_rooms=0)


def test_single_session_uses_one_room() -> None:
    sessions = [Session(id=1, start=10, finish=20)]
    _run_and_verify_all(sessions, expected_rooms=1)


def test_back_to_back_sessions_share_one_room() -> None:
    sessions = [Session(id=1, start=1, finish=3), Session(id=2, start=3, finish=5)]
    _run_and_verify_all(sessions, expected_rooms=1)


def test_strict_lt_convention_wastes_room_on_back_to_back() -> None:
    sessions = [Session(id=1, start=1, finish=3), Session(id=2, start=3, finish=5)]
    _, rooms_correct, _ = allocate_rooms_greedy(sessions)
    _, rooms_wrong, _ = allocate_rooms_strict_lt(sessions)
    assert rooms_correct == 1, "Half-open [start, finish) should reuse at touch point"
    assert rooms_wrong == 2, "Strict < wrongly forces an extra room at boundary 3"


def test_identical_start_times_require_distinct_rooms() -> None:
    sessions = [
        Session(id=1, start=5, finish=8),
        Session(id=2, start=5, finish=10),
        Session(id=3, start=5, finish=6),
        Session(id=4, start=5, finish=12),
    ]
    _run_and_verify_all(sessions, expected_rooms=4)


def test_duplicate_intervals_need_n_rooms() -> None:
    sessions = [Session(id=i, start=10, finish=20) for i in range(1, 6)]
    _run_and_verify_all(sessions, expected_rooms=5)


def test_nested_sessions_reuse_inner_room() -> None:
    sessions = [
        Session(id=1, start=1, finish=10),
        Session(id=2, start=2, finish=3),
        Session(id=3, start=4, finish=5),
    ]
    _run_and_verify_all(sessions, expected_rooms=2)


def test_unsorted_input_matches_sorted_room_count() -> None:
    sorted_data, shuffled_data = generate_sorted_and_shuffled(40, seed=SEED)
    expected = _run_and_verify_all(sorted_data)
    _run_and_verify_all(shuffled_data, expected_rooms=expected)


def test_fully_overlapping_n_sessions_use_n_rooms() -> None:
    sessions = generate_fully_overlapping(15, seed=SEED)
    _run_and_verify_all(sessions, expected_rooms=15)


def test_no_overlap_sessions_use_one_room() -> None:
    sessions = generate_no_overlap(20, seed=SEED)
    _run_and_verify_all(sessions, expected_rooms=1)


def test_chain_of_back_to_back_sessions_uses_one_room() -> None:
    sessions = [Session(id=i, start=i * 3, finish=(i + 1) * 3) for i in range(1, 12)]
    _run_and_verify_all(sessions, expected_rooms=1)


def test_maximum_boundary_values_and_zero_start() -> None:
    sessions = [
        Session(id=1, start=0, finish=MAX_TIME),
        Session(id=2, start=0, finish=500_000_000),
        Session(id=3, start=500_000_000, finish=MAX_TIME),
    ]
    _run_and_verify_all(sessions, expected_rooms=2)


def test_disjoint_clusters_separated_by_gaps() -> None:
    # Clusters separated by gaps model disconnected timeline components.
    sessions = [
        Session(id=1, start=0, finish=5),
        Session(id=2, start=1, finish=4),
        Session(id=3, start=2, finish=6),
        Session(id=4, start=100, finish=110),
        Session(id=5, start=102, finish=108),
    ]
    _run_and_verify_all(sessions, expected_rooms=3)


@pytest.mark.parametrize(
    "kwargs",
    [
        {"id": 1, "start": 10, "finish": 10},
        {"id": 2, "start": 12, "finish": 8},
        {"id": 3, "start": -1, "finish": 5},
        {"id": 4, "start": 0, "finish": MAX_TIME + 1},
        {"id": "5", "start": 0, "finish": 5},
        {"id": True, "start": 0, "finish": 5},
        {"id": 6, "start": "0", "finish": 5},
        {"id": 7, "start": 0, "finish": float("inf")},
        {"id": 8, "start": float("nan"), "finish": 5},
        {"id": 9, "start": False, "finish": 5},
    ],
)
def test_invalid_session_raises_value_error(kwargs: dict[str, object]) -> None:
    with pytest.raises(ValueError):
        Session(**kwargs)  # type: ignore[arg-type]


def test_invalid_collections_raise_value_error() -> None:
    dup = [Session(id=1, start=0, finish=5), Session(id=1, start=6, finish=10)]
    with pytest.raises(ValueError, match="Duplicate session id: 1"):
        validate_sessions(dup)

    with pytest.raises(ValueError, match="must be a sequence"):
        validate_sessions("not a list")  # type: ignore[arg-type]

    with pytest.raises(ValueError, match="must be a Session"):
        validate_sessions([("bad", 0, 5)])  # type: ignore[list-item]

    too_many = [Session(id=1, start=0, finish=1)] * (MAX_SESSIONS + 1)
    with pytest.raises(ValueError, match="Too many sessions"):
        validate_sessions(too_many)


def test_float_times_with_boundary_ties() -> None:
    sessions = [
        Session(id=1, start=0.5, finish=1.25),
        Session(id=2, start=1.25, finish=2.5),
        Session(id=3, start=1.0, finish=2.0),
    ]
    _run_and_verify_all(sessions, expected_rooms=2)


def test_hand_worked_example_matches_exact_assignments() -> None:
    sessions = [
        Session(id=1, start=9, finish=12),
        Session(id=2, start=1, finish=4),
        Session(id=3, start=2, finish=6),
        Session(id=4, start=4, finish=7),
        Session(id=5, start=5, finish=9),
        Session(id=6, start=7, finish=10),
        Session(id=7, start=10, finish=12),
    ]
    assignments, rooms_used, stats = allocate_rooms_greedy(sessions)
    assert rooms_used == 3
    assert assignments == {2: 1, 3: 2, 4: 1, 5: 3, 6: 2, 1: 1, 7: 3}
    assert stats["heap_pushes"] == 7
    assert stats["heap_pops"] == 4
    _run_and_verify_all(sessions, expected_rooms=3)


@pytest.mark.parametrize(
    "sessions,expected",
    [
        # Sorted by finish descending
        (
            [
                Session(id=1, start=1, finish=20),
                Session(id=2, start=2, finish=15),
                Session(id=3, start=3, finish=10),
                Session(id=4, start=4, finish=5),
            ],
            4,
        ),
        # Staircase overlap of width 2
        (
            [
                Session(id=i, start=i * 2, finish=i * 2 + 3)
                for i in range(1, 8)
            ],
            2,
        ),
        # Many equal starts with staggered finishes
        (
            [
                Session(id=1, start=10, finish=11),
                Session(id=2, start=10, finish=15),
                Session(id=3, start=10, finish=20),
                Session(id=4, start=11, finish=14),
                Session(id=5, start=15, finish=18),
            ],
            3,
        ),
    ],
)
def test_adversarial_patterns(sessions: list[Session], expected: int) -> None:
    _run_and_verify_all(sessions, expected_rooms=expected)


def test_randomised_cross_check_500_cases() -> None:
    rng = random.Random(SEED)
    for trial in range(550):
        n = rng.randint(0, 35)
        sessions: list[Session] = []
        for sid in range(1, n + 1):
            start = rng.randint(0, 40)
            finish = start + rng.randint(1, 20)
            sessions.append(Session(id=sid, start=start, finish=finish))
        _run_and_verify_all(sessions)


def test_generators_produce_valid_sessions() -> None:
    for gen_fn in [
        generate_random,
        generate_fully_overlapping,
        generate_no_overlap,
        generate_nested,
        generate_many_ties,
        generate_small_bounded,
        generate_disjoint_clusters,
    ]:
        data = gen_fn(50, seed=SEED)
        assert len(data) == 50
        _run_and_verify_all(data)


def test_validator_catches_corrupted_assignments() -> None:
    sessions = [
        Session(id=1, start=0, finish=5),
        Session(id=2, start=2, finish=7),
        Session(id=3, start=5, finish=9),
    ]
    # Overlap corruption: place overlapping sessions 1 and 2 in room 1.
    ok, errs = validate_allocation(sessions, {1: 1, 2: 1, 3: 2}, 2)
    assert not ok and any("overlaps" in e for e in errs)

    # Missing session key.
    ok, errs = validate_allocation(sessions, {1: 1, 2: 2}, 2)
    assert not ok and any("mismatch" in e for e in errs)

    # Non-contiguous room numbering (skips room 1, uses rooms 2 and 3).
    ok, errs = validate_allocation(sessions, {1: 2, 2: 3, 3: 2}, 3)
    assert not ok and any("contiguous" in e for e in errs)

    # Out-of-range room id and invalid type.
    ok, errs = validate_allocation(sessions, {1: 1, 2: 5, 3: 1}, 2)
    assert not ok and any("outside" in e for e in errs)

    ok, errs = validate_allocation(sessions, {1: 1, 2: True, 3: 2}, 2)  # type: ignore[dict-item]
    assert not ok and any("must be int" in e for e in errs)

    # Wrong rooms_used count (invalid type / suboptimal).
    ok, _ = validate_allocation(sessions, {1: 1, 2: 2, 3: 1}, -1)
    assert not ok

    with pytest.raises(AssertionError):
        assert_valid_allocation(sessions, {1: 1, 2: 1, 3: 2}, 2)
