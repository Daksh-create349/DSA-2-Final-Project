# Resource Allocation with Interval Partitioning

- **Name:** Daksh Ranjan Srivastava
- **Roll No:** 150096725087
- **University:** ITM Skills University, School of Future Tech
- **Programme:** B.Tech CSE 2025-29
- **Course:** Data Structures and Algorithm II (Semester III : Sprint II)
- **Case Study:** No. 87 | **Topic:** Greedy Algorithms & Min-Heaps

## Overview

This repository investigates interval partitioning for scheduling lab sessions on half-open intervals `[start, finish)`. Two sessions overlap if their intervals intersect, and back-to-back sessions (`finish == next.start`) may share a room. I implemented three approaches (`greedy_heap`, `first_fit_bruteforce`, and `sweep_line`), checked every output with an independent concurrency oracle, and benchmarked them from `n = 100` to `n = 1,000,000` with fixed seed `42`.

## Folder Structure

```text
case87-interval-partitioning/
  src/
    models.py                Session dataclass and input bounds validation
    utils.py                 Sequence validation, deterministic start-time sort, stats
    greedy_heap.py           Approach A: sort + min-heap (and strict-< demo)
    first_fit_bruteforce.py  Approach B: linear scan baseline
    sweep_line.py            Approach C: sweep-line concurrency oracle + stack allocator
    validator.py             Checks overlaps, bijection, room contiguity, optimality
    generators.py            Seeded dataset builders (seed = 42)
  tests/
    test_cases.py            32 pytest cases covering 19 test categories
    hand_worked.md           7-session trace with heap states
    validation_results.md    Generated PASS/FAIL summary table
  benchmarks/
    run_benchmarks.py        Timing (7 repeats + 1 warm-up), op counts, tracemalloc
    make_plots.py            Generates 7 PNG charts (300 dpi) from saved CSV
    results/                 results.csv, summary_table.md, environment.json, convention_demo.csv
    figures/                 G1 through G7 PNG figures
  docs/
    01_Algorithm_Design_Document.{docx,pdf}
    03_Analytical_Report.{docx,pdf}
    04_Presentation.{pptx,pdf}
    05_Viva_Preparation.{docx,pdf}
```

## Setup

Tested on **Python 3.11.9** (Windows 10, 12th Gen Intel Core i5-12450H, 15.7 GB RAM).

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# Linux/macOS:
# source .venv/bin/activate
pip install -r requirements.txt
```

## Commands

Run tests and check coverage:

```bash
pytest -v --cov=src --cov-report=term-missing
```

Run lint checks:

```bash
ruff check src tests benchmarks docs
```

Run benchmarks (takes roughly 15-20 minutes because `n = 1,000,000` runs across 8 datasets with 7 repeats plus `tracemalloc`):

```bash
python benchmarks/run_benchmarks.py
```

Regenerate all 7 plots from `benchmarks/results/results.csv`:

```bash
python benchmarks/make_plots.py
```

Regenerate Word/PowerPoint/PDF documents (requires Microsoft Office on Windows):

```bash
python docs/generate_design_doc.py
python docs/generate_report.py
python docs/generate_slides.py
python docs/generate_viva.py
```

## Approaches Implemented

1. **Approach A (`src/greedy_heap.py`)**: Sorts by `(start, finish, id)` and stores `(finish_time, room_id)` in Python's `heapq` min-heap. Reuses `heap[0]` whenever `earliest_finish <= session.start`. Time `O(n log n)`, auxiliary heap space `O(k)` plus `O(n)` total.
2. **Approach B (`src/first_fit_bruteforce.py`)**: Sorts by start time and linearly scans all open room finish times. Time `O(n log n + n*k)`, degrading to `O(n^2)` when `k = n`. Capped at `n = 10,000` in benchmarks.
3. **Approach C (`src/sweep_line.py`)**: Sorts `2n` `(time, delta)` events with `-1` (finish) before `+1` (start) to compute `max_concurrency` independently, and allocates rooms with a free-room stack in `O(n log n)` time and `O(n)` event memory.

## Assumptions and Known Limitations

- Batch offline input (`0 <= n <= 10^6`, `0 <= start < finish <= 10^9`, unique integer ids).
- Rooms are interchangeable (no per-room capacity or equipment constraints) and require zero cleanup gap between back-to-back sessions.
- Float timestamps are supported with a precision caveat: rounding errors near boundary ties (such as `0.1 + 0.2`) can affect `<=` comparisons, so integers are preferred.

## Reproducibility and Mapping to Report

Every number in `docs/03_Analytical_Report.pdf` and all 7 plots come from `benchmarks/results/results.csv` and `benchmarks/results/convention_demo.csv` generated with `SEED = 42`. Hardware details are saved in `benchmarks/results/environment.json`.

## How to Verify

1. Run `pytest -v` and confirm all 32 tests pass.
2. Run `python -m tests.export_validation_results` and inspect `tests/validation_results.md`.
3. Inspect `benchmarks/results/summary_table.md` and confirm `Validator` is `PASS` on all 104 rows (`rooms_used == max_concurrency`).

## Author

Daksh Ranjan Srivastava | Roll No: 150096725087 | B.Tech CSE 2025-29 | ITM Skills University, School of Future Tech
