import random

from src.models import MAX_TIME, Session

SEED = 42


def generate_random(
    n: int, seed: int = SEED, max_start: int = 100_000, max_duration: int = 500
) -> list[Session]:
    """Generate n sessions with uniform random starts and durations."""
    rng = random.Random(seed)
    sessions: list[Session] = []
    for idx in range(1, n + 1):
        start = rng.randint(0, max_start)
        duration = rng.randint(1, max_duration)
        finish = min(start + duration, MAX_TIME)
        sessions.append(Session(id=idx, start=start, finish=finish))
    return sessions


def generate_fully_overlapping(n: int, seed: int = SEED) -> list[Session]:
    """Generate n sessions that all overlap at a common midpoint (k = n)."""
    rng = random.Random(seed)
    mid = n + 100
    sessions: list[Session] = []
    for idx in range(1, n + 1):
        start = rng.randint(0, mid - 1)
        finish = rng.randint(mid + 1, 2 * mid)
        sessions.append(Session(id=idx, start=start, finish=finish))
    rng.shuffle(sessions)
    return sessions


def generate_no_overlap(n: int, seed: int = SEED) -> list[Session]:
    """Generate n strictly non-overlapping sessions (k = 1), shuffled."""
    rng = random.Random(seed)
    sessions: list[Session] = []
    cursor = 0
    for idx in range(1, n + 1):
        duration = rng.randint(1, 20)
        gap = rng.randint(0, 5)
        start = cursor + gap
        finish = start + duration
        sessions.append(Session(id=idx, start=start, finish=finish))
        cursor = finish
    rng.shuffle(sessions)
    return sessions


def generate_nested(
    n: int, seed: int = SEED, block_depth: int = 32
) -> list[Session]:
    """Generate sessions arranged in nested blocks of depth up to block_depth."""
    rng = random.Random(seed)
    sessions: list[Session] = []
    block_span = block_depth * 2 + 10
    for idx in range(n):
        block = idx // block_depth
        depth = idx % block_depth
        base = block * block_span
        start = base + depth
        finish = base + (block_depth * 2) - depth + 1
        sessions.append(Session(id=idx + 1, start=start, finish=finish))
    rng.shuffle(sessions)
    return sessions


def generate_many_ties(
    n: int, seed: int = SEED, num_starts: int = 20
) -> list[Session]:
    """Generate n sessions sharing only a small set of start timestamps."""
    rng = random.Random(seed)
    start_choices = [i * 10 for i in range(num_starts)]
    sessions: list[Session] = []
    for idx in range(1, n + 1):
        start = rng.choice(start_choices)
        finish = start + rng.randint(5, 200)
        sessions.append(Session(id=idx, start=start, finish=finish))
    return sessions


def generate_small_bounded(
    n: int, seed: int = SEED, max_time_slot: int = 48
) -> list[Session]:
    """Generate n sessions with integer endpoints inside [0, max_time_slot]."""
    rng = random.Random(seed)
    sessions: list[Session] = []
    for idx in range(1, n + 1):
        start = rng.randint(0, max_time_slot - 1)
        finish = rng.randint(start + 1, max_time_slot)
        sessions.append(Session(id=idx, start=start, finish=finish))
    return sessions


def generate_disjoint_clusters(
    n: int, seed: int = SEED, cluster_size: int = 10
) -> list[Session]:
    """Generate clusters of sessions separated by wide empty time gaps."""
    rng = random.Random(seed)
    sessions: list[Session] = []
    cluster_gap = 1_000
    for idx in range(n):
        cluster_id = idx // cluster_size
        base = cluster_id * cluster_gap
        start = base + rng.randint(0, 50)
        finish = start + rng.randint(10, 80)
        sessions.append(Session(id=idx + 1, start=start, finish=finish))
    rng.shuffle(sessions)
    return sessions


def generate_sorted_and_shuffled(
    n: int, seed: int = SEED
) -> tuple[list[Session], list[Session]]:
    """Return an already-sorted dataset and its shuffled copy."""
    base = generate_random(n, seed=seed)
    already_sorted = sorted(base, key=lambda s: (s.start, s.finish, s.id))
    shuffled = list(already_sorted)
    random.Random(seed + 1).shuffle(shuffled)
    return already_sorted, shuffled
