# Resource Allocation with Interval Partitioning (Case Study No. 87)

| Field | Details |
|---|---|
| **Student Name** | Daksh Ranjan Srivastava |
| **Roll Number** | `150096725087` |
| **University** | ITM Skills University, School of Future Tech |
| **Programme** | B.Tech CSE 2025-29 |
| **Course & Semester** | Data Structures and Algorithm II (Semester III : Sprint II) |
| **Case Study & Topic** | Case Study No. 87 \| Greedy Algorithms & Min-Heaps |
| **Verification Status** | `32/32` pytest passed (`100%` `src/` coverage), `0` ruff warnings, `104/104` benchmark checks `PASS` |

---

## 1. Problem Overview & Formal Model

A university laboratory receives `n` session requests `S = {s_1, ..., s_n}`, each with a start time and finish time. Two sessions conflict if their intervals overlap, so they cannot share a room. The objective is to assign every session to a 1-based room number (`1..k`) such that zero overlaps occur inside any room and the total number of rooms `k` is minimized.

- **Interval Convention:** Half-open `[start, finish)` with `0 <= start < finish <= 10^9` and unique integer `id`.
- **Overlap Rule:** Two sessions `[a_i, b_i)` and `[a_j, b_j)` overlap iff `max(a_i, a_j) < min(b_i, b_j)`.
- **Reuse Rule:** Back-to-back sessions (`finish == next.start`) do not overlap and can share a room (`earliest_finish <= session.start`).
- **Optimality Target:** `rooms_used == max_concurrency (d)`, where `d = max_t |{s in S : s.start <= t < s.finish}|`.

---

## 2. System & Algorithm Flowcharts

### End-to-End Investigation Pipeline

```mermaid
flowchart LR
    A["Input Sessions\nSession(id, start, finish)"] --> B["Validation\nsrc/models.py & utils.py"]
    B --> C1["Approach A\nGreedy + Min-Heap\nO(n log n)"]
    B --> C2["Approach B\nFirst-Fit Brute Force\nO(n log n + n*k)"]
    B --> C3["Approach C\nSweep-Line + Stack\nO(n log n) Oracle"]
    C1 --> D["Validator\nsrc/validator.py\nOverlap + Bijection + k == d"]
    C2 --> D
    C3 --> D
    D --> E["Benchmarks (Seed 42)\n7 repeats + tracemalloc\nresults.csv"]
    E --> F["300-dpi Figures (G0-G7)\n& Unified Report / PPT"]
```

### Greedy Min-Heap Decision Flow (`src/greedy_heap.py`)

```mermaid
flowchart TD
    S["Start: validated sessions"] --> S1["Sort by (start, finish, id)\nInit free_heap = [], rooms_used = 0"]
    S1 --> L{"More sessions\nin ordered?"}
    L -- "No" --> R["Return assignments, rooms_used, stats"]
    L -- "Yes: take s" --> C{"free_heap non-empty\nAND heap[0].finish <= s.start?"}
    C -- "Yes" --> P["Pop earliest room:\n(_, room) = heappop(free_heap)"]
    C -- "No" --> N["Open new room:\nrooms_used += 1; room = rooms_used"]
    P --> U["assignments[s.id] = room\nheappush(free_heap, (s.finish, room))"]
    N --> U
    U --> L
```

![G0 Algorithm Flowchart](benchmarks/figures/G0_algorithm_flowchart.png)

---

## 3. Repository Structure

```text
.
├── .gitignore
├── README.md
├── pyproject.toml
├── requirements.txt
├── src/
│   ├── __init__.py
│   ├── models.py                # Session dataclass + numeric/bounds ValueError checks
│   ├── utils.py                 # Sequence validation, start sort, op-counter dict
│   ├── greedy_heap.py           # Approach A (<= rule) + allocate_rooms_strict_lt demo (< rule)
│   ├── first_fit_bruteforce.py  # Approach B (linear room scan baseline)
│   ├── sweep_line.py            # Approach C (max_concurrency oracle + free-room stack)
│   ├── validator.py             # Checks zero overlaps, bijection, contiguity, rooms == d
│   └── generators.py            # Seeded benchmark & edge-case dataset builders (SEED = 42)
├── tests/
│   ├── test_cases.py            # 32 pytest cases covering all 19 test categories
│   ├── hand_worked.md           # 7-session manual trace with exact heap states
│   ├── export_validation_results.py
│   └── validation_results.md    # Generated PASS/FAIL table for all 19 categories
├── benchmarks/
│   ├── run_benchmarks.py        # 7 repeats + 1 warm-up, op counts, isolated tracemalloc
│   ├── make_plots.py            # Reads CSVs and renders G1-G7 at 300 dpi
│   ├── results/
│   │   ├── results.csv          # All 104 measured benchmark cells
│   │   ├── summary_table.md     # Formatted markdown table of all 104 rows
│   │   ├── environment.json     # CPU, cores, RAM, OS, Python version, seed
│   │   └── convention_demo.csv  # <= vs < room counts on parallel back-to-back streams
│   └── figures/                 # G0_algorithm_flowchart.png and G1..G7 PNGs
└── docs/
    ├── Report/
    │   ├── Case87_Report_DakshRanjanSrivastava_150096725087.docx
    │   └── Case87_Report_DakshRanjanSrivastava_150096725087.pdf
    └── PPT/
        ├── Case87_Presentation_DakshRanjanSrivastava_150096725087.pptx
        └── Case87_Presentation_DakshRanjanSrivastava_150096725087.pdf
```

---

## 4. Algorithms Compared

| Approach | Module | Time Complexity | Auxiliary Space (incl. output) | Behaviour Summary |
|---|---|---|---|---|
| **A: Greedy + Min-Heap** | `src/greedy_heap.py` | `O(n log n)` | `O(n)` total (`O(k)` heap) | Recommended default; `O(1)` root peek, `O(log k)` heap update |
| **B: First-Fit Brute Force** | `src/first_fit_bruteforce.py` | `O(n log n + n*k)`, `O(n^2)` worst | `O(n)` | Low constant at tiny `k`, collapses when `k` scales (`528x` slower at `10^4`) |
| **C: Sweep-Line + Stack** | `src/sweep_line.py` | `O(n log n)` | `O(n)` (`2n` event tuples) | Independent concurrency oracle; faster on large-`k` ties, `2.2x` RAM |

---

## 5. Setup & Reproducibility Commands

Tests and lint verified on **Python 3.11.16** (`Apple M4`, 10 logical cores, `16.0 GB` RAM, `macOS-27.0.1-arm64-arm-64bit`, fixed `SEED = 42`; also verified on **Python 3.14.5**). Reference benchmark results in `benchmarks/results/` were recorded on **Python 3.11.9** (`12th Gen Intel(R) Core(TM) i5-12450H`, 12 logical cores, `15.7 GB` RAM, `Windows-10-10.0.26300-SP0`).

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# Linux / macOS:
# source .venv/bin/activate
pip install -r requirements.txt
```

Run tests, coverage, lint, validation export, benchmarks, and plots:

```bash
pytest -v --cov=src --cov-report=term-missing
ruff check .
python -m tests.export_validation_results
python benchmarks/run_benchmarks.py    # ~15-20 min for n = 100..1,000,000 across 8 datasets
python benchmarks/make_plots.py
```

---

## 6. Verified Terminal Outputs

### Pytest & Coverage Output (`100%` on `src/`)

```text
$ pytest -v --cov=src --cov-report=term-missing
============================= test session starts ==============================
platform darwin -- Python 3.11.16, pytest-9.2.0, pluggy-1.7.0
plugins: cov-7.1.0
collected 32 items

tests/test_cases.py::test_empty_input_uses_zero_rooms PASSED             [  3%]
tests/test_cases.py::test_single_session_uses_one_room PASSED            [  6%]
tests/test_cases.py::test_back_to_back_sessions_share_one_room PASSED    [  9%]
tests/test_cases.py::test_strict_lt_convention_wastes_room_on_back_to_back PASSED [ 12%]
...
tests/test_cases.py::test_randomised_cross_check_500_cases PASSED        [ 93%]
tests/test_cases.py::test_generators_produce_valid_sessions PASSED       [ 96%]
tests/test_cases.py::test_validator_catches_corrupted_assignments PASSED [100%]

================================ tests coverage ================================
______________ coverage: platform darwin, python 3.11.16-final-0 _______________

Name                          Stmts   Miss  Cover   Missing
-----------------------------------------------------------
src/__init__.py                   0      0   100%
src/first_fit_bruteforce.py      23      0   100%
src/generators.py                83      0   100%
src/greedy_heap.py               36      0   100%
src/models.py                    27      0   100%
src/sweep_line.py                42      0   100%
src/utils.py                     21      0   100%
src/validator.py                 46      0   100%
-----------------------------------------------------------
TOTAL                           278      0   100%
============================== 32 passed in 0.17s ==============================
```

### Lint Check Output

```text
$ ruff check .
All checks passed!
```

### Validation Summary (`tests/validation_results.md`, 19/19 Categories `PASS`)

| Test Case | Expected | Actual | Status |
|---|---|---|---|
| 1. Empty input | `rooms=0, oracle=0` | `A=0, B=0, C=0, oracle=0` | PASS |
| 3. Back-to-back `[1,3),[3,5)` | `rooms=1, oracle=1` | `A=1, B=1, C=1, oracle=1` | PASS |
| 4. Strict-`<` convention demo | `rooms=2` (extra room) | `strict_< rooms=2` | PASS |
| 7. Nested sessions | `rooms=2, oracle=2` | `A=2, B=2, C=2, oracle=2` | PASS |
| 12. Max boundary values (`10^9`) | `rooms=2, oracle=2` | `A=2, B=2, C=2, oracle=2` | PASS |
| 13. Disjoint clusters | `rooms=3, oracle=3` | `A=3, B=3, C=3, oracle=3` | PASS |
| 14. Invalid inputs raise `ValueError` | `ValueError` raised | `ValueError` raised | PASS |
| 16. Hand-worked 7-session trace | `rooms=3, oracle=3` | `A=3, B=3, C=3, oracle=3` | PASS |
| 18. Random cross-check (550 cases) | `550/550` agree & valid | `550/550` agree & valid | PASS |
| 19. Validator catches corruption | `is_valid=False` | `is_valid=False` | PASS |

---

## 7. Benchmark Highlights & Visual Results

All **104/104** measured cells in `benchmarks/results/results.csv` passed validation (`rooms_used == max_concurrency`). Key rows (`mean_ms` over 7 repeats after 1 warm-up):

| Size | Dataset | Approach | Mean (ms) | Peak Mem (KB) | Rooms | Validator |
|---:|---|---|---:|---:|---:|---|
| 1,000 | `shuffled` | `greedy_heap` | 0.699 | 62.1 | 11 | PASS |
| 1,000 | `shuffled` | `first_fit_bruteforce` | 0.531 | 62.0 | 11 | PASS |
| 10,000 | `fully_overlapping` | `greedy_heap` | 10.729 | 1,292.1 | 10,000 | PASS |
| 10,000 | `fully_overlapping` | `first_fit_bruteforce` | 5,666.250 | 817.7 | 10,000 | PASS |
| 1,000,000 | `random` | `greedy_heap` | 3,613.225 | 94,062.9 | 2,715 | PASS |
| 1,000,000 | `random` | `sweep_line` | 5,390.160 | 211,369.4 | 2,715 | PASS |
| 1,000,000 | `fully_overlapping` | `greedy_heap` | 4,703.055 | 142,968.2 | 1,000,000 | PASS |
| 1,000,000 | `small_bounded` | `greedy_heap` | 3,538.630 | 105,298.1 | 381,936 | PASS |
| 1,000,000 | `small_bounded` | `sweep_line` | 2,564.218 | 223,439.0 | 381,936 | PASS |
| 1,000,000 | `already_sorted` | `greedy_heap` | 4,112.043 | 86,250.9 | 2,715 | PASS |

### G1 & G2: Runtime Scaling Across Sizes and Workloads

![G1 Runtime vs Input Size](benchmarks/figures/G1_runtime_vs_n.png)
![G2 Greedy Across Workloads](benchmarks/figures/G2_greedy_workloads.png)

- On `random` data up to `n = 1,000,000`, `greedy_heap` finishes in `3.61 s` (`5,390.2 ms` for `sweep_line`).
- Across all 8 workloads at `n = 1,000,000`, `greedy_heap` stays inside a `1.8x` runtime band because sorting dominates Python execution time.

### G3 & G4: Operation Counts & Peak Auxiliary Memory

![G3 Operation Counts](benchmarks/figures/G3_operation_counts.png)
![G4 Peak Auxiliary Memory](benchmarks/figures/G4_peak_memory.png)

- Brute-force comparisons on `fully_overlapping` reach `49,995,000` at `n = 10,000` (`0.5 * n^2`).
- At `n = 1,000,000` on `random` data, `greedy_heap` peaks at `91.9 MB` (`94,062.9 KB`), under half of `sweep_line`'s `206.4 MB` (`211,369.4 KB`).

### G5 & G6: Hand-Worked 7-Session Gantt & Concurrency Verification

![G5 Room Gantt Schedule](benchmarks/figures/G5_gantt_schedule.png)
![G6 Active Concurrency Step Chart](benchmarks/figures/G6_concurrency_step.png)

- Active concurrency peaks at `3` during `[5, 6)`, matching the `3` rooms assigned in `tests/hand_worked.md`.

### G7: Endpoint Convention Impact (`<=` vs `<`)

![G7 Endpoint Convention Demo](benchmarks/figures/G7_convention_demo.png)

- Using strict `<` instead of `<=` rejects reuse at exact boundaries and doubles allocated rooms across every tested stream count (`1 vs 2`, `5 vs 10`, `10 vs 20`, `25 vs 50`, `50 vs 100`).

---

## 8. Deliverables

- **Unified Case Study Report:** [`docs/Report/Case87_Report_DakshRanjanSrivastava_150096725087.pdf`](docs/Report/Case87_Report_DakshRanjanSrivastava_150096725087.pdf) ([DOCX](docs/Report/Case87_Report_DakshRanjanSrivastava_150096725087.docx))
- **Presentation Deck:** [`docs/PPT/Case87_Presentation_DakshRanjanSrivastava_150096725087.pdf`](docs/PPT/Case87_Presentation_DakshRanjanSrivastava_150096725087.pdf) ([PPTX](docs/PPT/Case87_Presentation_DakshRanjanSrivastava_150096725087.pptx))

## Author

**Daksh Ranjan Srivastava** | Roll No: `150096725087` | B.Tech CSE 2025-29 | ITM Skills University, School of Future Tech
