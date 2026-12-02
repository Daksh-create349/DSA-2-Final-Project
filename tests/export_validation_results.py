from pathlib import Path
import random

from src.first_fit_bruteforce import allocate_rooms_bruteforce
from src.generators import (
    SEED,
    generate_fully_overlapping,
    generate_no_overlap,
    generate_sorted_and_shuffled,
)
from src.greedy_heap import allocate_rooms_greedy, allocate_rooms_strict_lt
from src.models import MAX_TIME, Session
from src.sweep_line import allocate_rooms_sweep, compute_max_concurrency
from src.utils import validate_sessions
from src.validator import validate_allocation


def main() -> None:
    rows: list[tuple[str, str, str, str]] = []

    def record(name: str, expected: str, actual: str, passed: bool) -> None:
        rows.append((name, expected, actual, "PASS" if passed else "FAIL"))

    def check_all(name: str, sessions: list[Session], expected_rooms: int) -> None:
        oracle = compute_max_concurrency(sessions)
        g_map, g_rooms, _ = allocate_rooms_greedy(sessions)
        b_map, b_rooms, _ = allocate_rooms_bruteforce(sessions)
        s_map, s_rooms, _ = allocate_rooms_sweep(sessions)
        ok_g, _ = validate_allocation(sessions, g_map, g_rooms, oracle)
        ok_b, _ = validate_allocation(sessions, b_map, b_rooms, oracle)
        ok_s, _ = validate_allocation(sessions, s_map, s_rooms, oracle)
        passed = (
            oracle == expected_rooms
            and g_rooms == b_rooms == s_rooms == expected_rooms
            and ok_g
            and ok_b
            and ok_s
        )
        record(
            name,
            f"rooms={expected_rooms}, oracle={expected_rooms}",
            f"A={g_rooms}, B={b_rooms}, C={s_rooms}, oracle={oracle}",
            passed,
        )

    check_all("1. Empty input", [], 0)
    check_all("2. Single session", [Session(1, 10, 20)], 1)
    check_all(
        "3. Back-to-back [1,3),[3,5)",
        [Session(1, 1, 3), Session(2, 3, 5)],
        1,
    )

    _, wrong_rooms, _ = allocate_rooms_strict_lt(
        [Session(1, 1, 3), Session(2, 3, 5)]
    )
    record(
        "4. Strict-< convention demo",
        "rooms=2 (extra room)",
        f"strict_< rooms={wrong_rooms}",
        wrong_rooms == 2,
    )

    check_all(
        "5. Identical start times",
        [
            Session(1, 5, 8),
            Session(2, 5, 10),
            Session(3, 5, 6),
            Session(4, 5, 12),
        ],
        4,
    )
    check_all(
        "6. Duplicate intervals (n=5)",
        [Session(i, 10, 20) for i in range(1, 6)],
        5,
    )
    check_all(
        "7. Nested sessions",
        [Session(1, 1, 10), Session(2, 2, 3), Session(3, 4, 5)],
        2,
    )

    sorted_s, shuffled_s = generate_sorted_and_shuffled(40, seed=SEED)
    expected_unsorted = compute_max_concurrency(sorted_s)
    check_all("8. Unsorted vs sorted (n=40)", shuffled_s, expected_unsorted)

    check_all(
        "9. Fully overlapping (n=15)",
        generate_fully_overlapping(15, seed=SEED),
        15,
    )
    check_all(
        "10. No overlap (n=20)",
        generate_no_overlap(20, seed=SEED),
        1,
    )
    check_all(
        "11. Chain back-to-back (n=11)",
        [Session(i, i * 3, (i + 1) * 3) for i in range(1, 12)],
        1,
    )
    check_all(
        "12. Max boundary values (10^9)",
        [
            Session(1, 0, MAX_TIME),
            Session(2, 0, 500_000_000),
            Session(3, 500_000_000, MAX_TIME),
        ],
        2,
    )
    check_all(
        "13. Disjoint clusters",
        [
            Session(1, 0, 5),
            Session(2, 1, 4),
            Session(3, 2, 6),
            Session(4, 100, 110),
            Session(5, 102, 108),
        ],
        3,
    )

    invalid_raised = True
    try:
        Session(1, 10, 10)
        invalid_raised = False
    except ValueError:
        pass
    try:
        validate_sessions([Session(1, 0, 5), Session(1, 6, 10)])
        invalid_raised = False
    except ValueError:
        pass
    record(
        "14. Invalid inputs raise ValueError",
        "ValueError raised",
        "ValueError raised" if invalid_raised else "No error",
        invalid_raised,
    )

    check_all(
        "15. Float times with ties",
        [Session(1, 0.5, 1.25), Session(2, 1.25, 2.5), Session(3, 1.0, 2.0)],
        2,
    )
    check_all(
        "16. Hand-worked 7-session trace",
        [
            Session(1, 9, 12),
            Session(2, 1, 4),
            Session(3, 2, 6),
            Session(4, 4, 7),
            Session(5, 5, 9),
            Session(6, 7, 10),
            Session(7, 10, 12),
        ],
        3,
    )
    check_all(
        "17. Adversarial finish-descending",
        [
            Session(1, 1, 20),
            Session(2, 2, 15),
            Session(3, 3, 10),
            Session(4, 4, 5),
        ],
        4,
    )

    rng = random.Random(SEED)
    random_ok = 0
    for _ in range(550):
        n = rng.randint(0, 35)
        trial = [
            Session(sid, s := rng.randint(0, 40), s + rng.randint(1, 20))
            for sid in range(1, n + 1)
        ]
        oracle = compute_max_concurrency(trial)
        g_map, g_r, _ = allocate_rooms_greedy(trial)
        b_map, b_r, _ = allocate_rooms_bruteforce(trial)
        s_map, s_r, _ = allocate_rooms_sweep(trial)
        ok = (
            g_r == b_r == s_r == oracle
            and validate_allocation(trial, g_map, g_r, oracle)[0]
            and validate_allocation(trial, b_map, b_r, oracle)[0]
            and validate_allocation(trial, s_map, s_r, oracle)[0]
        )
        if ok:
            random_ok += 1
    record(
        "18. Random cross-check (550 cases)",
        "550/550 agree & valid",
        f"{random_ok}/550 agree & valid",
        random_ok == 550,
    )

    corrupted_ok, _ = validate_allocation(
        [Session(1, 0, 5), Session(2, 2, 7)], {1: 1, 2: 1}, 1
    )
    record(
        "19. Validator catches corruption",
        "is_valid=False",
        f"is_valid={corrupted_ok}",
        not corrupted_ok,
    )

    out_path = Path(__file__).resolve().parent / "validation_results.md"
    lines = [
        "# Validation Results Summary",
        "",
        "Generated directly from code execution (seed = 42).",
        "",
        "| Test Case | Expected | Actual | Status |",
        "|---|---|---|---|",
    ]
    for name, expected, actual, status in rows:
        lines.append(f"| {name} | {expected} | {actual} | {status} |")

    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {len(rows)} validation rows to {out_path}")


if __name__ == "__main__":
    main()
