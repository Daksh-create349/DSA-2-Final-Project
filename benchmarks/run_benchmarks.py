import csv
from dataclasses import dataclass
import json
from pathlib import Path
import platform
import statistics
import sys
import time
import tracemalloc
from typing import Callable, Sequence

import psutil

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.first_fit_bruteforce import allocate_rooms_bruteforce  # noqa: E402
from src.generators import (  # noqa: E402
    SEED,
    generate_fully_overlapping,
    generate_many_ties,
    generate_nested,
    generate_no_overlap,
    generate_random,
    generate_small_bounded,
    generate_sorted_and_shuffled,
)
from src.greedy_heap import allocate_rooms_greedy, allocate_rooms_strict_lt  # noqa: E402
from src.models import Session  # noqa: E402
from src.sweep_line import allocate_rooms_sweep, compute_max_concurrency  # noqa: E402
from src.validator import validate_allocation  # noqa: E402

SIZES = [100, 1_000, 10_000, 100_000, 1_000_000]
BRUTEFORCE_MAX_N = 10_000
REPEATS = 7
WARMUPS = 1

AlgorithmFn = Callable[
    [Sequence[Session]], tuple[dict[int, int], int, dict[str, int]]
]


@dataclass(frozen=True)
class BenchmarkRow:
    size: int
    dataset: str
    approach: str
    mean_ms: float
    median_ms: float
    std_ms: float
    comparisons: int
    heap_pushes: int
    heap_pops: int
    peak_memory_kb: float
    rooms_used: int
    max_concurrency: int
    validator_status: str


def _get_cpu_name() -> str:
    if platform.system() == "Windows":
        try:
            import winreg

            key = winreg.OpenKey(
                winreg.HKEY_LOCAL_MACHINE,
                r"HARDWARE\DESCRIPTION\System\CentralProcessor\0",
            )
            name, _ = winreg.QueryValueEx(key, "ProcessorNameString")
            return str(name).strip()
        except OSError:
            pass
    return platform.processor() or "Unknown CPU"


def collect_environment_info() -> dict[str, object]:
    """Collect hardware, OS, and Python details for reproducibility."""
    ram_gb = round(psutil.virtual_memory().total / (1024**3), 2)
    return {
        "cpu": _get_cpu_name(),
        "logical_cores": psutil.cpu_count(logical=True),
        "ram_gb": ram_gb,
        "os": platform.platform(),
        "python_version": platform.python_version(),
        "seed": SEED,
        "repeats": REPEATS,
        "warmups": WARMUPS,
        "bruteforce_max_n": BRUTEFORCE_MAX_N,
    }


def build_datasets(size: int) -> dict[str, list[Session]]:
    """Build all benchmark workloads of a given size with a fixed seed."""
    already_sorted, shuffled = generate_sorted_and_shuffled(size, seed=SEED)
    return {
        "random": generate_random(size, seed=SEED),
        "fully_overlapping": generate_fully_overlapping(size, seed=SEED),
        "no_overlap": generate_no_overlap(size, seed=SEED),
        "nested": generate_nested(size, seed=SEED),
        "many_ties": generate_many_ties(size, seed=SEED),
        "small_bounded": generate_small_bounded(size, seed=SEED),
        "already_sorted": already_sorted,
        "shuffled": shuffled,
    }


def benchmark_one(
    size: int,
    dataset_name: str,
    sessions: list[Session],
    approach_name: str,
    fn: AlgorithmFn,
    oracle_concurrency: int,
) -> BenchmarkRow:
    """Measure warmup-excluded timing, op counts, peak memory, and correctness."""
    # Warm-up run also verifies correctness and captures operation counts.
    for _ in range(WARMUPS):
        assignments, rooms_used, stats = fn(sessions)

    is_valid, _ = validate_allocation(
        sessions, assignments, rooms_used, oracle_concurrency
    )
    validator_status = "PASS" if is_valid else "FAIL"

    timings_ms: list[float] = []
    for _ in range(REPEATS):
        start_time = time.perf_counter()
        fn(sessions)
        elapsed_ms = (time.perf_counter() - start_time) * 1000.0
        timings_ms.append(elapsed_ms)

    # Measure memory in an isolated pass so tracemalloc does not skew timings.
    tracemalloc.start()
    fn(sessions)
    _, peak_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    return BenchmarkRow(
        size=size,
        dataset=dataset_name,
        approach=approach_name,
        mean_ms=round(statistics.mean(timings_ms), 4),
        median_ms=round(statistics.median(timings_ms), 4),
        std_ms=round(statistics.stdev(timings_ms), 4),
        comparisons=stats["comparisons"],
        heap_pushes=stats["heap_pushes"],
        heap_pops=stats["heap_pops"],
        peak_memory_kb=round(peak_bytes / 1024.0, 2),
        rooms_used=rooms_used,
        max_concurrency=oracle_concurrency,
        validator_status=validator_status,
    )


def save_csv(rows: list[BenchmarkRow], path: Path) -> None:
    """Write benchmark rows to CSV."""
    fieldnames = [
        "size",
        "dataset",
        "approach",
        "mean_ms",
        "median_ms",
        "std_ms",
        "comparisons",
        "heap_pushes",
        "heap_pops",
        "peak_memory_kb",
        "rooms_used",
        "max_concurrency",
        "validator_status",
    ]
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row.__dict__)


def save_summary_markdown(rows: list[BenchmarkRow], path: Path) -> None:
    """Write a readable markdown summary table from measured benchmark rows."""
    lines = [
        "# Benchmark Summary Table",
        "",
        f"Seed: {SEED}, Repeats: {REPEATS} (1 warm-up discarded).",
        "",
        "| Size | Dataset | Approach | Mean (ms) | Median (ms) | Std (ms) "
        "| Comparisons | Heap Ops | Peak Mem (KB) | Rooms | Max Concurrency | Validator |",
        "|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for row in rows:
        heap_ops = row.heap_pushes + row.heap_pops
        lines.append(
            f"| {row.size:,} | {row.dataset} | {row.approach} | "
            f"{row.mean_ms:.3f} | {row.median_ms:.3f} | {row.std_ms:.3f} | "
            f"{row.comparisons:,} | {heap_ops:,} | {row.peak_memory_kb:,.1f} | "
            f"{row.rooms_used:,} | {row.max_concurrency:,} | {row.validator_status} |"
        )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def run_convention_demo(out_path: Path) -> None:
    """Compare <= vs < reuse rule on k parallel back-to-back session pairs."""
    stream_counts = [1, 5, 10, 25, 50]
    with out_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["parallel_streams", "sessions", "rooms_half_open_le", "rooms_strict_lt"])
        for streams in stream_counts:
            sessions: list[Session] = []
            sid = 1
            for _ in range(streams):
                sessions.append(Session(id=sid, start=0, finish=5))
                sessions.append(Session(id=sid + 1, start=5, finish=10))
                sid += 2
            _, le_rooms, _ = allocate_rooms_greedy(sessions)
            _, lt_rooms, _ = allocate_rooms_strict_lt(sessions)
            writer.writerow([streams, len(sessions), le_rooms, lt_rooms])


def main() -> None:
    results_dir = PROJECT_ROOT / "benchmarks" / "results"
    results_dir.mkdir(parents=True, exist_ok=True)

    env_info = collect_environment_info()
    print("Machine environment:")
    for key, val in env_info.items():
        print(f"  {key}: {val}")

    (results_dir / "environment.json").write_text(
        json.dumps(env_info, indent=2) + "\n", encoding="utf-8"
    )

    approaches: list[tuple[str, AlgorithmFn]] = [
        ("greedy_heap", allocate_rooms_greedy),
        ("first_fit_bruteforce", allocate_rooms_bruteforce),
        ("sweep_line", allocate_rooms_sweep),
    ]

    all_rows: list[BenchmarkRow] = []
    for size in SIZES:
        print(f"\nGenerating datasets for n = {size:,}...")
        datasets = build_datasets(size)
        for dataset_name, sessions in datasets.items():
            oracle = compute_max_concurrency(sessions)
            for approach_name, fn in approaches:
                if (
                    approach_name == "first_fit_bruteforce"
                    and size > BRUTEFORCE_MAX_N
                ):
                    continue
                print(
                    f"  Running {approach_name} on {dataset_name} (n={size:,})...",
                    flush=True,
                )
                row = benchmark_one(
                    size, dataset_name, sessions, approach_name, fn, oracle
                )
                all_rows.append(row)
                print(
                    f"    mean={row.mean_ms:.3f} ms, rooms={row.rooms_used}, "
                    f"mem={row.peak_memory_kb:.1f} KB, {row.validator_status}"
                )

    save_csv(all_rows, results_dir / "results.csv")
    save_summary_markdown(all_rows, results_dir / "summary_table.md")
    run_convention_demo(results_dir / "convention_demo.csv")
    print(f"\nSaved {len(all_rows)} rows to {results_dir / 'results.csv'}")


if __name__ == "__main__":
    main()
