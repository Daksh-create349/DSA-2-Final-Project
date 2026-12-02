import csv
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.greedy_heap import allocate_rooms_greedy  # noqa: E402
from src.models import Session  # noqa: E402
from src.sweep_line import compute_max_concurrency  # noqa: E402

DPI = 300


def _hand_worked_sessions() -> list[Session]:
    return [
        Session(id=1, start=9, finish=12),
        Session(id=2, start=1, finish=4),
        Session(id=3, start=2, finish=6),
        Session(id=4, start=4, finish=7),
        Session(id=5, start=5, finish=9),
        Session(id=6, start=7, finish=10),
        Session(id=7, start=10, finish=12),
    ]


def plot_g1_runtime_vs_n(df: pd.DataFrame, out_dir: Path) -> None:
    """G1: Log-log runtime vs input size for all approaches on random data."""
    sub = df[df["dataset"] == "random"]
    fig, ax = plt.subplots(figsize=(7.5, 4.8))
    styles = {
        "greedy_heap": ("#1f77b4", "o", "Greedy + Min-Heap"),
        "first_fit_bruteforce": ("#d62728", "s", "First-Fit Brute Force (n <= 10^4)"),
        "sweep_line": ("#2ca02c", "^", "Sweep-Line + Free Stack"),
    }
    for approach, (color, marker, label) in styles.items():
        part = sub[sub["approach"] == approach].sort_values("size")
        ax.plot(
            part["size"],
            part["mean_ms"],
            marker=marker,
            color=color,
            linewidth=2,
            label=label,
        )
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_title("G1: Mean Runtime vs Input Size (Random Workload)")
    ax.set_xlabel("Number of Sessions (n)")
    ax.set_ylabel("Mean Runtime (ms)")
    ax.grid(True, which="both", linestyle="--", alpha=0.4)
    ax.legend()
    fig.tight_layout()
    fig.savefig(out_dir / "G1_runtime_vs_n.png", dpi=DPI)
    plt.close(fig)


def plot_g2_greedy_by_workload(df: pd.DataFrame, out_dir: Path) -> None:
    """G2: Greedy min-heap runtime across all input characteristics."""
    sub = df[df["approach"] == "greedy_heap"]
    fig, ax = plt.subplots(figsize=(8.0, 5.0))
    for dataset, group in sub.groupby("dataset"):
        ordered = group.sort_values("size")
        ax.plot(
            ordered["size"],
            ordered["mean_ms"],
            marker="o",
            linewidth=1.8,
            label=str(dataset).replace("_", " "),
        )
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_title("G2: Greedy Min-Heap Runtime Across Input Characteristics")
    ax.set_xlabel("Number of Sessions (n)")
    ax.set_ylabel("Mean Runtime (ms)")
    ax.grid(True, which="both", linestyle="--", alpha=0.4)
    ax.legend(ncol=2, fontsize=8.5)
    fig.tight_layout()
    fig.savefig(out_dir / "G2_greedy_workloads.png", dpi=DPI)
    plt.close(fig)


def plot_g3_operation_counts(df: pd.DataFrame, out_dir: Path) -> None:
    """G3: Measured operation counts vs theoretical n log2(n) and n^2 curves."""
    sub = df[df["dataset"] == "fully_overlapping"].copy()
    sub["total_ops"] = sub["comparisons"] + sub["heap_pushes"] + sub["heap_pops"]

    fig, ax = plt.subplots(figsize=(7.5, 4.8))
    for approach, color, marker, label in [
        ("greedy_heap", "#1f77b4", "o", "Greedy Loop + Heap Ops (measured)"),
        ("first_fit_bruteforce", "#d62728", "s", "Brute-Force Comparisons (measured)"),
        ("sweep_line", "#2ca02c", "^", "Sweep-Line Event Ops (measured)"),
    ]:
        part = sub[sub["approach"] == approach].sort_values("size")
        ax.plot(
            part["size"],
            part["total_ops"],
            marker=marker,
            color=color,
            linewidth=2,
            label=label,
        )

    n_vals = np.array([100, 1_000, 10_000, 100_000, 1_000_000], dtype=float)
    ax.plot(
        n_vals,
        n_vals * np.log2(n_vals),
        linestyle="--",
        color="#555555",
        label="Theoretical n log2(n)",
    )
    n_quad = np.array([100, 1_000, 10_000], dtype=float)
    ax.plot(
        n_quad,
        0.5 * (n_quad**2),
        linestyle=":",
        color="#9467bd",
        linewidth=2,
        label="Theoretical 0.5 * n^2",
    )

    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_title("G3: Operation Counts vs Growth Curves (Fully Overlapping)")
    ax.set_xlabel("Number of Sessions (n)")
    ax.set_ylabel("Operation Count")
    ax.grid(True, which="both", linestyle="--", alpha=0.4)
    ax.legend(fontsize=8.5)
    fig.tight_layout()
    fig.savefig(out_dir / "G3_operation_counts.png", dpi=DPI)
    plt.close(fig)


def plot_g4_peak_memory(df: pd.DataFrame, out_dir: Path) -> None:
    """G4: Peak traced memory vs input size."""
    fig, ax = plt.subplots(figsize=(7.5, 4.8))
    series = [
        ("random", "greedy_heap", "#1f77b4", "o", "Greedy + Heap (random)"),
        (
            "fully_overlapping",
            "greedy_heap",
            "#ff7f0e",
            "D",
            "Greedy + Heap (fully overlapping, k=n)",
        ),
        (
            "random",
            "first_fit_bruteforce",
            "#d62728",
            "s",
            "First-Fit Brute Force (random)",
        ),
        ("random", "sweep_line", "#2ca02c", "^", "Sweep-Line (random)"),
    ]
    for dataset, approach, color, marker, label in series:
        part = df[
            (df["dataset"] == dataset) & (df["approach"] == approach)
        ].sort_values("size")
        ax.plot(
            part["size"],
            part["peak_memory_kb"] / 1024.0,
            marker=marker,
            color=color,
            linewidth=2,
            label=label,
        )
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_title("G4: Peak Auxiliary Memory vs Input Size")
    ax.set_xlabel("Number of Sessions (n)")
    ax.set_ylabel("Peak Memory (MB)")
    ax.grid(True, which="both", linestyle="--", alpha=0.4)
    ax.legend(fontsize=8.5)
    fig.tight_layout()
    fig.savefig(out_dir / "G4_peak_memory.png", dpi=DPI)
    plt.close(fig)


def plot_g5_gantt_example(out_dir: Path) -> None:
    """G5: Gantt-style room schedule for the 7-session hand-worked example."""
    sessions = _hand_worked_sessions()
    assignments, rooms_used, _ = allocate_rooms_greedy(sessions)
    colors = {1: "#1f77b4", 2: "#2ca02c", 3: "#ff7f0e"}

    fig, ax = plt.subplots(figsize=(7.5, 3.8))
    for session in sessions:
        room = assignments[session.id]
        width = session.finish - session.start
        ax.barh(
            y=room,
            width=width,
            left=session.start,
            height=0.55,
            color=colors[room],
            edgecolor="black",
            alpha=0.9,
        )
        ax.text(
            session.start + width / 2.0,
            room,
            f"S{session.id} [{session.start},{session.finish})",
            ha="center",
            va="center",
            color="white",
            fontsize=8.5,
            fontweight="bold",
        )

    ax.set_yticks(range(1, rooms_used + 1))
    ax.set_yticklabels([f"Room {r}" for r in range(1, rooms_used + 1)])
    ax.set_xlim(0, 13)
    ax.set_xticks(range(0, 14))
    ax.set_xlabel("Time (units)")
    ax.set_ylabel("Assigned Room")
    ax.set_title("G5: Room Assignment Gantt Chart (7-Session Hand-Worked Example)")
    ax.grid(True, axis="x", linestyle="--", alpha=0.4)
    fig.tight_layout()
    fig.savefig(out_dir / "G5_gantt_schedule.png", dpi=DPI)
    plt.close(fig)


def plot_g6_concurrency_step(out_dir: Path) -> None:
    """G6: Concurrency-over-time step chart proving max concurrency == rooms used."""
    sessions = _hand_worked_sessions()
    max_conc = compute_max_concurrency(sessions)
    _, rooms_used, _ = allocate_rooms_greedy(sessions)

    times = sorted({s.start for s in sessions} | {s.finish for s in sessions} | {0, 13})
    counts = [sum(1 for s in sessions if s.start <= t < s.finish) for t in times]

    fig, ax = plt.subplots(figsize=(7.5, 3.8))
    ax.step(
        times,
        counts,
        where="post",
        color="#1f77b4",
        linewidth=2.2,
        label="Active sessions",
    )
    ax.axhline(
        y=rooms_used,
        color="#d62728",
        linestyle="--",
        linewidth=1.8,
        label=f"Max concurrency = {max_conc}, Rooms used = {rooms_used}",
    )
    ax.set_xlim(0, 13)
    ax.set_xticks(range(0, 14))
    ax.set_yticks(range(0, max_conc + 2))
    ax.set_xlabel("Time (units)")
    ax.set_ylabel("Concurrent Sessions (count)")
    ax.set_title("G6: Active Concurrency Over Time (Half-Open [start, finish))")
    ax.grid(True, linestyle="--", alpha=0.4)
    ax.legend(loc="upper right")
    fig.tight_layout()
    fig.savefig(out_dir / "G6_concurrency_step.png", dpi=DPI)
    plt.close(fig)


def plot_g7_convention_demo(demo_csv: Path, out_dir: Path) -> None:
    """G7: Room count under <= (half-open) vs < (strict) on back-to-back sessions."""
    labels: list[str] = []
    le_rooms: list[int] = []
    lt_rooms: list[int] = []
    with demo_csv.open("r", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            streams = int(row["parallel_streams"])
            n_sess = int(row["sessions"])
            labels.append(f"k={streams}\n(n={n_sess})")
            le_rooms.append(int(row["rooms_half_open_le"]))
            lt_rooms.append(int(row["rooms_strict_lt"]))

    x = np.arange(len(labels))
    width = 0.36
    fig, ax = plt.subplots(figsize=(7.5, 4.4))
    bars_le = ax.bar(
        x - width / 2,
        le_rooms,
        width,
        color="#2ca02c",
        label="Half-open [start, finish) using <=",
    )
    bars_lt = ax.bar(
        x + width / 2,
        lt_rooms,
        width,
        color="#d62728",
        label="Strict < rule (poor convention)",
    )
    for bar in list(bars_le) + list(bars_lt):
        height = bar.get_height()
        ax.text(
            bar.get_x() + bar.get_width() / 2.0,
            height + 1.5,
            f"{int(height)}",
            ha="center",
            va="bottom",
            fontsize=8.5,
        )

    ax.set_ylim(0, max(lt_rooms) * 1.18)
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_xlabel("Concurrent Back-to-Back Streams (k) and Total Sessions (n)")
    ax.set_ylabel("Rooms Allocated (count)")
    ax.set_title("G7: Effect of Endpoint Reuse Convention on Back-to-Back Sessions")
    ax.grid(True, axis="y", linestyle="--", alpha=0.4)
    ax.legend(loc="upper left")
    fig.tight_layout()
    fig.savefig(out_dir / "G7_convention_demo.png", dpi=DPI)
    plt.close(fig)


def main() -> None:
    results_dir = PROJECT_ROOT / "benchmarks" / "results"
    figures_dir = PROJECT_ROOT / "benchmarks" / "figures"
    figures_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(results_dir / "results.csv")
    plot_g1_runtime_vs_n(df, figures_dir)
    plot_g2_greedy_by_workload(df, figures_dir)
    plot_g3_operation_counts(df, figures_dir)
    plot_g4_peak_memory(df, figures_dir)
    plot_g5_gantt_example(figures_dir)
    plot_g6_concurrency_step(figures_dir)
    plot_g7_convention_demo(results_dir / "convention_demo.csv", figures_dir)
    print(f"Generated 7 figures in {figures_dir}")


if __name__ == "__main__":
    main()
