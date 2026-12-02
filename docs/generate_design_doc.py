import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from docs.doc_helpers import (  # noqa: E402
    add_body_para,
    add_bullet_para,
    add_bw_table,
    add_code_block,
    add_cover_block,
    add_heading_bw,
    convert_docx_to_pdf,
    setup_a4_bw_document,
)


def build_design_document(out_dir: Path) -> Path:
    doc = setup_a4_bw_document(
        header_text="Case Study 87: Algorithm Design Document | DSA II"
    )
    add_cover_block(
        doc,
        title="Algorithm Design Document",
        subtitle="Case Study No. 87: Resource Allocation with Interval Partitioning",
        full_page=True,
    )

    add_heading_bw(doc, "1. Problem Definition")
    add_body_para(
        doc,
        "A university laboratory receives a batch of n session requests, each with a "
        "start time and a finish time. Two sessions conflict if they overlap in time, "
        "so they cannot share a lab room. The goal is to assign every session to a "
        "room"
        "such that no two sessions in the same room overlap and the total number of "
        "rooms used is as small as possible. I treat this problem as an algorithmic "
        "investigation: I define the computational model, compare three algorithms, "
        "prove why the greedy min-heap algorithm uses the minimum rooms, and validate "
        "every implementation against an independent concurrency oracle.",
    )

    add_heading_bw(doc, "2. Formal Computational Model")
    add_body_para(
        doc,
        "Let S = {s_1, s_2, ..., s_n} be a finite set of n sessions. Each session s_i "
        "is represented by a half-open interval [a_i, b_i) where a_i < b_i. Under the "
        "half-open convention, two intervals [a_i, b_i) and [a_j, b_j) overlap if and "
        "only if max(a_i, a_j) < min(b_i, b_j). Equivalently, they are compatible (can "
        "share a room) if b_i <= a_j or b_j <= a_i.",
    )
    add_body_para(
        doc,
        "A valid room assignment is a partition of S into k non-empty subsets "
        "R_1, R_2, ..., R_k (rooms) such that every pair of distinct sessions inside "
        "the same subset R_r is compatible. Let c(t) = |{s_i in S : a_i <= t < b_i}| "
        "denote the number of active sessions at instant t. The depth (maximum "
        "concurrency) of S is d = max over all real t of c(t). The objective is to "
        "minimize k, and we will prove that the minimum k equals d.",
    )

    add_heading_bw(doc, "3. Input Specification")
    add_body_para(
        doc,
        "Input is a Python sequence (list or tuple) of Session objects defined in "
        "src/models.py as Session(id: int, start: int | float, finish: int | float).",
    )
    add_bullet_para(
        doc, "id: unique integer identifying the session (booleans rejected).", "id: "
    )
    add_bullet_para(
        doc,
        "start: non-negative finite integer or float, with 0 <= start < finish.",
        "start: ",
    )
    add_bullet_para(
        doc, "finish: finite integer or float up to MAX_TIME = 10^9.", "finish: "
    )
    add_bullet_para(
        doc, "n: number of sessions, with 0 <= n <= MAX_SESSIONS = 10^6.", "n: "
    )

    add_heading_bw(doc, "4. Output Specification")
    add_body_para(
        doc,
        "Each allocator returns a 3-tuple (assignments, rooms_used, stats):",
    )
    add_bullet_para(
        doc,
        "assignments: dict[int, int] mapping each session.id to a 1-based room "
        "number in 1..rooms_used.",
        "assignments: ",
    )
    add_bullet_para(
        doc,
        "rooms_used: integer k >= 0 giving the count of allocated rooms (0 when "
        "input is empty).",
        "rooms_used: ",
    )
    add_bullet_para(
        doc,
        "stats: dict[str, int] with keys comparisons, heap_pushes, and heap_pops.",
        "stats: ",
    )

    add_heading_bw(doc, "5. Assumptions")
    add_bullet_para(
        doc, "All session requests are known up front (offline batch scheduling)."
    )
    add_bullet_para(
        doc,
        "All rooms are identical in capacity and equipment, so any session fits in "
        "any room.",
    )
    add_bullet_para(
        doc,
        "Zero changeover or cleaning buffer is needed between back-to-back sessions; "
        "a room ending at t is free at t.",
    )
    add_bullet_para(
        doc,
        "Session times are exact numeric values on one shared timeline. When float "
        "inputs are supplied, binary floating-point representation must represent "
        "exact ties accurately (for example 1.25 = 5/4 is exact, whereas values like "
        "0.1 + 0.2 = 0.30000000000000004 can break equality checks).",
    )

    add_heading_bw(doc, "6. Constraints and Safeguards")
    add_body_para(
        doc,
        "The model enforces 0 <= n <= 10^6, 0 <= start < finish <= 10^9, finite "
        "numbers,"
        "non-boolean numeric types, and unique integer ids. Invalid inputs raise a "
        "descriptive ValueError naming the offending session id and field (for "
        "example:"
        '"Session 7: start (10) must be less than finish (10)"). Duplicate ids raise '
        '"Duplicate session id: <id>".',
    )

    add_heading_bw(doc, "7. Success Criteria")
    add_bullet_para(
        doc,
        "Every session id appears in assignments exactly once with a room id in "
        "1..rooms_used.",
    )
    add_bullet_para(
        doc, "Room ids are contiguous from 1 to rooms_used with no empty room numbers."
    )
    add_bullet_para(
        doc,
        "Within every room, sorted consecutive sessions satisfy prev.finish <= "
        "curr.start.",
    )
    add_bullet_para(
        doc,
        "For every test and benchmark input, rooms_used equals max_concurrency "
        "computed by the independent sweep-line oracle.",
    )
    add_bullet_para(
        doc, "All 19 test groups pass with >= 95% statement coverage on src/."
    )

    add_heading_bw(doc, "8. Pseudocode for All Approaches")
    add_heading_bw(
        doc, "8.1 Approach A: Greedy with Min-Heap (allocate_rooms_greedy)", level=2
    )
    add_code_block(
        doc,
        [
            " 1: function ALLOCATE_GREEDY_HEAP(sessions):",
            " 2:     validate sessions (types, bounds, unique ids)",
            " 3:     if sessions is empty: return {}, 0, zero_stats",
            " 4:     ordered <- sort sessions by (start, finish, id)",
            " 5:     free_heap <- empty min-heap of (finish_time, room_id)",
            " 6:     assignments <- empty map; rooms_used <- 0",
            " 7:     for each session s in ordered:",
            " 8:         if free_heap is non-empty and free_heap[0].finish <= s.start:",
            " 9:             (_, room) <- POP_MIN(free_heap)",
            "10:         else:",
            "11:             rooms_used <- rooms_used + 1",
            "12:             room <- rooms_used",
            "13:         assignments[s.id] <- room",
            "14:         PUSH(free_heap, (s.finish, room))",
            "15:     return assignments, rooms_used, stats",
        ],
    )

    add_heading_bw(
        doc,
        "8.2 Approach B: First-Fit Brute Force (allocate_rooms_bruteforce)",
        level=2,
    )
    add_code_block(
        doc,
        [
            " 1: function ALLOCATE_FIRST_FIT(sessions):",
            " 2:     validate sessions; if empty: return {}, 0, zero_stats",
            " 3:     ordered <- sort sessions by (start, finish, id)",
            " 4:     room_finishes <- empty list; assignments <- empty map",
            " 5:     for each session s in ordered:",
            " 6:         chosen <- 0",
            " 7:         for idx from 0 to len(room_finishes) - 1:",
            " 8:             if room_finishes[idx] <= s.start:",
            " 9:                 chosen <- idx + 1",
            "10:                 room_finishes[idx] <- s.finish; break",
            "11:         if chosen == 0:",
            "12:             append s.finish to room_finishes",
            "13:             chosen <- len(room_finishes)",
            "14:         assignments[s.id] <- chosen",
            "15:     return assignments, len(room_finishes), stats",
        ],
    )

    add_heading_bw(
        doc,
        "8.3 Approach C: Sweep-Line Oracle and Free-Room Stack (allocate_rooms_sweep)",
        level=2,
    )
    add_code_block(
        doc,
        [
            " 1: function COMPUTE_MAX_CONCURRENCY(sessions):",
            " 2:     events <- [(s.finish, -1) and (s.start, +1) for each s]",
            " 3:     sort events by (time, delta)   // -1 before +1 at equal times",
            " 4:     active <- 0; max_active <- 0",
            " 5:     for each (_, delta) in events:",
            " 6:         active <- active + delta",
            " 7:         max_active <- max(max_active, active)",
            " 8:     return max_active",
            " 9:",
            "10: function ALLOCATE_SWEEP(sessions):",
            "11:     events <- [(s.finish, -1, s.id) and (s.start, +1, s.id) for "
            "each s]",
            "12:     sort events by (time, delta, id)",
            "13:     free_rooms <- empty stack; assignments <- empty map; rooms_used "
            "<- 0",
            "14:     for each (_, delta, sid) in events:",
            "15:         if delta == -1: PUSH_STACK(free_rooms, assignments[sid])",
            "16:         else:",
            "17:             if free_rooms non-empty: room <- POP_STACK(free_rooms)",
            "18:             else: rooms_used <- rooms_used + 1; room <- rooms_used",
            "19:             assignments[sid] <- room",
            "20:     return assignments, rooms_used, stats",
        ],
    )

    add_heading_bw(doc, "9. Correctness Reasoning")
    add_body_para(
        doc,
        "At any instant t where d sessions are active simultaneously, every pair of "
        "those d sessions overlaps at t. Because no two overlapping sessions can share "
        "a room, any valid schedule must use at least d distinct rooms. Hence k >= d "
        "is"
        "a universal lower bound.",
        bold_prefix="(a) Lower Bound (k >= d): ",
    )
    add_body_para(
        doc,
        "Suppose the greedy algorithm opens room r when processing session s_i = "
        "[a_i, b_i)."
        "Because sessions are sorted by start time, every session already placed in "
        "rooms"
        "1 through r - 1 started at or before a_i. Room r is opened only when the "
        "earliest-finishing room among 1..r - 1 has finish time > a_i. Therefore every "
        "single one of the r - 1 already-open rooms holds a session whose interval "
        "contains [a_i, a_i + epsilon) and thus covers instant a_i. Together with s_i "
        "itself, at least r sessions are active at instant a_i. Since the maximum "
        "concurrency at any instant is d, we have r <= d. Applying this to the last "
        "room opened gives k <= d. Combining k >= d and k <= d proves k = d.",
        bold_prefix="(b) Upper Bound and Loop Invariant (k <= d): ",
    )
    add_body_para(
        doc,
        "Consider the loop invariant before each iteration for session s_i: (1) every "
        "room 1..r contains pairwise non-overlapping sessions, and (2) the min-heap "
        "contains one entry (f_m, m) per open room m, where f_m is the finish time of "
        "the latest session in room m. At step i, if the minimum entry (f_min, m) "
        "satisfies f_min <= a_i, then s_i starts after every session already in room m "
        "finishes, so placing s_i in room m keeps room m overlap-free and updates its "
        "latest finish to b_i. Any optimal schedule could exchange the suffix of "
        "room m"
        "with another valid room without increasing total rooms, because any room free "
        "at a_i remains free for later sessions sorted by start time.",
        bold_prefix="(c) Invariant and Exchange Argument: ",
    )
    add_body_para(
        doc,
        "Sorting by start time guarantees that when we check f_m <= a_i, no future "
        "session can start before a_i and sneak into an earlier gap. Sorting by finish "
        "time instead can fail. Consider the five intervals [0, 4), [2, 6), [6, 7), "
        "[4, 8), and [4, 8). The true depth is 3 (at t = 4 and t = 6). When processed "
        "in finish order, [0, 4) gets Room 1, [2, 6) gets Room 2, and [6, 7) reuses "
        "Room 1 (updating Room 1 finish to 7) before either [4, 8) is seen. Both "
        "[4, 8) sessions then see Room 1 busy until 7 and Room 2 busy until 6, forcing "
        "4 rooms instead of 3.",
        bold_prefix="(d) Why Sorting by Start Time Is Needed: ",
    )
    add_body_para(
        doc,
        "The min-heap stores each room's current finish time as its priority key so "
        "that"
        "heap[0] is always the room that becomes available earliest. If the earliest "
        "room has finish_time > s.start, then every other open room also has "
        "finish_time >= earliest > s.start, so no existing room can host s. Checking "
        "only the root is both necessary and sufficient to decide whether to reuse or "
        "open a new room.",
        bold_prefix="(e) Why Earliest-Finish Availability Is the Heap Key: ",
    )
    add_body_para(
        doc,
        "Because intervals are half-open [start, finish), a session ending at t does "
        "not contain t. Thus a room with finish == s.start has zero overlap with s and "
        "can be reused safely using <=. Using strict < rejects back-to-back reuse and "
        "forces extra rooms.",
        bold_prefix="(f) Why <= Is Correct: ",
    )

    add_heading_bw(doc, "10. Hand-Worked Example with Heap State Table")
    add_body_para(
        doc,
        "Consider 7 unsorted sessions: S1 [9,12), S2 [1,4), S3 [2,6), S4 [4,7), "
        "S5 [5,9), S6 [7,10), and S7 [10,12). After sorting by (start, finish, id), "
        "the order is S2, S3, S4, S5, S6, S1, S7. The trace matches "
        "tests/hand_worked.md.",
    )
    add_bw_table(
        doc,
        ["Step", "Session", "Check (min <= start)", "Action", "Room", "Heap After"],
        [
            ["1", "S2 [1, 4)", "heap empty", "Open Room 1", "1", "[(4, 1)]"],
            [
                "2",
                "S3 [2, 6)",
                "4 <= 2 (False)",
                "Open Room 2",
                "2",
                "[(4, 1), (6, 2)]",
            ],
            [
                "3",
                "S4 [4, 7)",
                "4 <= 4 (True)",
                "Pop (4,1), push (7,1)",
                "1",
                "[(6, 2), (7, 1)]",
            ],
            [
                "4",
                "S5 [5, 9)",
                "6 <= 5 (False)",
                "Open Room 3",
                "3",
                "[(6, 2), (7, 1), (9, 3)]",
            ],
            [
                "5",
                "S6 [7, 10)",
                "6 <= 7 (True)",
                "Pop (6,2), push (10,2)",
                "2",
                "[(7, 1), (9, 3), (10, 2)]",
            ],
            [
                "6",
                "S1 [9, 12)",
                "7 <= 9 (True)",
                "Pop (7,1), push (12,1)",
                "1",
                "[(9, 3), (10, 2), (12, 1)]",
            ],
            [
                "7",
                "S7 [10, 12)",
                "9 <= 10 (True)",
                "Pop (9,3), push (12,3)",
                "3",
                "[(10, 2), (12, 1), (12, 3)]",
            ],
        ],
        font_size=8.8,
    )

    add_heading_bw(doc, "11. Time and Auxiliary Space Complexity")
    add_bw_table(
        doc,
        [
            "Approach",
            "Best Time",
            "Average Time",
            "Worst Time",
            "Auxiliary Space (incl. output)",
        ],
        [
            [
                "Greedy + Min-Heap",
                "O(n log n)",
                "O(n log n)",
                "O(n log n)",
                "O(n + k) = O(n); heap uses O(k)",
            ],
            [
                "First-Fit Brute Force",
                "O(n log n) when k=1",
                "O(n log n + n*k)",
                "O(n^2) when k=n",
                "O(n + k) = O(n)",
            ],
            [
                "Sweep-Line + Stack",
                "O(n log n)",
                "O(n log n)",
                "O(n log n)",
                "O(n) for 2n events + output",
            ],
        ],
        font_size=9.0,
    )
    add_body_para(
        doc,
        "Note on pre-sorted input: Python's Timsort runs in O(n) comparisons when the "
        "input is already sorted by start time. If k = O(1) (for example no_overlap "
        "where k = 1), greedy heap takes O(n) total time on already-sorted input; in "
        "general with unsorted input or large k, sorting or heap operations keep the "
        "worst-case bound at O(n log n). Output assignments always require Theta(n) "
        "space.",
    )

    add_heading_bw(doc, "12. Data-Structure Choice Justification")
    add_bw_table(
        doc,
        [
            "Structure for Room Ends",
            "Find Earliest / Free",
            "Update Room End",
            "Total Schedule Time",
            "Verdict",
        ],
        [
            [
                "Min-Heap (heapq)",
                "O(1) peek root",
                "O(log k) pop + push",
                "O(n log n)",
                "Chosen: simple, fast, stdlib",
            ],
            [
                "Unsorted List (First-Fit)",
                "O(k) linear scan",
                "O(1) overwrite",
                "O(n log n + n*k)",
                "Baseline: degrades to O(n^2)",
            ],
            [
                "Sorted List (insort)",
                "O(1) index 0",
                "O(k) list shift",
                "O(n log n + n*k)",
                "Poor: O(k) array shifts",
            ],
            [
                "Balanced BST (e.g. AVL)",
                "O(log k)",
                "O(log k)",
                "O(n log n)",
                "Overkill: not in Python stdlib",
            ],
            [
                "Counting / Bucket Array",
                "O(1) sweep over T",
                "O(1) bucket update",
                "O(n + T)",
                "Only good when integer T << n log n",
            ],
        ],
        font_size=8.8,
    )

    add_heading_bw(doc, "13. Edge Cases and Disconnected States")
    add_body_para(
        doc,
        "True graph unreachability does not apply directly because intervals lie on a "
        "1D timeline rather than a general graph. However, disconnected components map "
        "naturally to disjoint clusters of sessions separated by wide empty time gaps "
        "(for example Cluster 1 in [0, 6) and Cluster 2 in [100, 110)). When the gap "
        "is crossed, all prior rooms have finish <= next.start, so rooms from "
        "Cluster 1"
        "are reused cleanly by Cluster 2 without inflating rooms_used. Other tested "
        "edge cases include empty input (0 rooms), single session (1 room), duplicate "
        "intervals (n rooms), identical start times, nested sessions, boundary values "
        "at 0 and 10^9, and float boundary ties.",
    )

    add_heading_bw(doc, "14. Limitations and Safeguards")
    add_bullet_para(
        doc,
        "Input validation rejects non-finite numbers, booleans, start >= finish, "
        "negative starts, values above 10^9, and duplicate ids before scheduling "
        "begins.",
        "Safeguards: ",
    )
    add_bullet_para(
        doc,
        "Float inputs can suffer rounding error near exact boundaries (such as 0.1 + "
        "0.2 > 0.3); integer timestamps are safer in production.",
        "Float precision: ",
    )
    add_bullet_para(
        doc,
        "The model assumes offline batch knowledge and zero room-changeover delay; "
        "adding a buffer g is handled by mapping [a, b) to [a, b + g).",
        "Model limits: ",
    )

    add_heading_bw(doc, "15. References")
    add_bullet_para(
        doc,
        "J. Kleinberg and E. Tardos, Algorithm Design, Pearson, Chapter 4 (Greedy "
        "Algorithms: Interval Partitioning).",
    )
    add_bullet_para(
        doc,
        "T. H. Cormen, C. E. Leiserson, R. L. Rivest, and C. Stein, Introduction to "
        "Algorithms (CLRS), 4th ed., MIT Press.",
    )
    add_bullet_para(
        doc,
        "Python 3.11 Standard Library Documentation, heapq: Heap queue algorithm "
        "(docs.python.org/3/library/heapq.html).",
    )

    docx_path = out_dir / "01_Algorithm_Design_Document.docx"
    pdf_path = out_dir / "01_Algorithm_Design_Document.pdf"
    doc.save(str(docx_path))
    convert_docx_to_pdf(docx_path, pdf_path)
    return pdf_path


if __name__ == "__main__":
    out = PROJECT_ROOT / "docs"
    out.mkdir(parents=True, exist_ok=True)
    pdf = build_design_document(out)
    print(f"Generated {pdf}")
