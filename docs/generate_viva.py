import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from docs.doc_helpers import (  # noqa: E402
    add_body_para,
    add_bullet_para,
    add_bw_table,
    add_cover_block,
    add_heading_bw,
    convert_docx_to_pdf,
    setup_a4_bw_document,
)

VIVA_QA: list[tuple[str, str]] = [
    (
        "1. Why does the greedy min-heap algorithm always give the minimum number of "
        "rooms?",
        "Any instant where d sessions overlap requires at least d rooms because "
        "overlapping sessions cannot share a room. Greedy opens a new room r only "
        "when the earliest-finishing open room finishes after the new session "
        "starts, meaning all r - 1 existing rooms plus the new session overlap at "
        "that start time. Therefore r <= d, so total rooms equals d.",
    ),
    (
        "2. What changes if <= becomes strict < in the reuse check?",
        "Back-to-back sessions such as [1, 3) and [3, 5) can no longer reuse the "
        "same room because 3 < 3 is False. On a single pair, rooms jump from 1 to 2. "
        "On k parallel back-to-back streams, the room requirement doubles from k to "
        "2k, as verified in convention_demo.csv.",
    ),
    (
        "3. Why is each heap operation O(log k) and what does k represent?",
        "Here k is the number of rooms opened so far, which equals the maximum "
        "concurrency at or before the current session (and at most n). Each room "
        "sits in the heap at most once at any moment, so the heap has at most k "
        "elements, and heapq.heappop and heapq.heappush each take O(log k) time.",
    ),
    (
        "4. What is the total time and auxiliary space complexity, including output?",
        "Total time is O(n log n): sorting n sessions takes O(n log n), and up to n "
        "heap pushes and pops take O(n log k) <= O(n log n). Auxiliary space is "
        "O(n): O(n) for the sorted copy, O(k) for the heap, and Theta(n) for the "
        "output dictionary mapping each session id to a room.",
    ),
    (
        "5. Why was brute force faster than greedy at small n in the benchmarks?",
        "At n = 100 (shuffled: 0.037 ms vs 0.043 ms) and n = 1,000 (shuffled: 0.531 "
        "ms vs 0.699 ms), only 3 to 11 rooms were open. Scanning a flat Python list "
        "of 3 to 11 floats has less constant overhead than calling heapq.heappop and "
        "heapq.heappush tuple operations on every session.",
    ),
    (
        "6. Why must we sort sessions by start time?",
        "Sorting by start time ensures that when a session s starts at a_i, every "
        "room already in the heap holds sessions that started at or before a_i. If "
        "no open room is free by a_i, all of them genuinely overlap at instant a_i.",
    ),
    (
        "7. Why not sort by finish time instead of start time?",
        "Finish-time sorting fails when a short later session steals a room before "
        "an earlier-starting long session is processed. On [(0, 4), (2, 6), (6, 7), "
        "(4, 8), (4, 8)], depth is 3, but sorting by finish processes (6, 7) before "
        "(4, 8), putting (6, 7) into Room 1 (ending at 7) and forcing 4 rooms.",
    ),
    (
        "8. Can your implementation handle floating-point times, and what is the "
        "caveat?",
        "Yes, Session accepts int or finite float. However, binary floats cannot "
        "represent values like 0.1 or 0.3 exactly, so arithmetic such as 0.1 + 0.2 "
        "produces 0.30000000000000004, which can cause earliest_finish <= "
        "session.start to fail when two times look equal in decimal. Integer minutes "
        "or seconds avoid this.",
    ),
    (
        "9. What if sessions arrive online one by one instead of all at once?",
        "Online interval partitioning cannot sort by start time in advance. If "
        "sessions do not arrive in start-time order, no online algorithm can always "
        "match the offline minimum; in the competitive-analysis setting where they "
        "arrive in start order, the min-heap loop still works on the fly.",
    ),
    (
        "10. What if rooms have different capacities or special lab equipment?",
        "A single min-heap keyed only by finish time no longer suffices because a "
        "room freeing earliest might be too small or lack required lab hardware. You "
        "would need room-eligibility filtering, turning the problem toward "
        "constrained scheduling or integer programming.",
    ),
    (
        "11. How do you find maximum concurrency without assigning rooms?",
        "Use compute_max_concurrency in src/sweep_line.py: emit (finish, -1) and "
        "(start, +1) for each session, sort by (time, delta) so -1 runs before +1 at "
        "equal timestamps, then scan once keeping a running sum and its peak.",
    ),
    (
        "12. What is the difference between interval partitioning and interval "
        "scheduling?",
        "Interval scheduling (activity selection) has one room and selects the "
        "maximum number of non-overlapping sessions, so it sorts by earliest finish "
        "time. Interval partitioning must schedule every session and minimizes "
        "rooms, so it sorts by earliest start time.",
    ),
    (
        "13. Why is heapq in Python a min-heap, and what does it store here?",
        "Python's heapq module implements a binary min-heap on top of a regular "
        "list, so index 0 is always the smallest item. In greedy_heap.py we push "
        "tuples (session.finish, room_id), so Python compares finish time first and "
        "room_id on ties.",
    ),
    (
        "14. How do you break ties when two sessions have the same start time?",
        "sort_sessions_by_start sorts by (s.start, s.finish, s.id). Any tie-break "
        "among equal start times gives the same minimum room count because all "
        "sessions starting at the same time overlap on [s, s + epsilon) and need "
        "distinct rooms anyway, while adding s.finish and s.id keeps runs "
        "deterministic.",
    ),
    (
        "15. What happens when all n sessions are exact duplicates of [10, 20)?",
        "All n intervals share [10, 20), so max concurrency is n. Every check sees "
        "20 <= 10 is False, so the algorithm opens n distinct rooms and never pops "
        "from the heap.",
    ),
    (
        "16. How much memory did the approaches use at n = 1,000,000?",
        "On random data at n = 1,000,000, greedy_heap peaked at 94,062.9 KB (91.9 "
        "MB) while sweep_line peaked at 211,369.4 KB (206.4 MB) because sweep_line "
        "builds 2n three-element tuples. On fully_overlapping (k = 10^6), "
        "greedy_heap grew to 142,968.2 KB due to the 10^6-element heap.",
    ),
    (
        "17. Where did the benchmark results surprise you?",
        "Two places: brute force beat greedy up to n = 1,000 on shuffled data where "
        "k = 11, and sweep_line beat greedy on n = 1,000,000 small_bounded (2,564.2 "
        "ms vs 3,538.6 ms) because repeated timestamps let Timsort merge sorted runs "
        "quickly while stack pop is O(1) vs O(log k) heap sifts.",
    ),
    (
        "18. Why did you cap first-fit brute force at n = 10,000?",
        "At n = 10,000 on fully_overlapping, brute force already took 5,666.25 ms "
        "per repeat (about 45 seconds for warm-up plus 7 repeats) and ran 49,995,000 "
        "comparisons. At n = 100,000 it would take roughly 100 times longer, around "
        "75 minutes for one dataset.",
    ),
    (
        "19. How does your model handle disconnected or unreachable states?",
        "True graph unreachability does not exist on a 1D timeline. Instead, I "
        "mapped disconnected components to disjoint session clusters separated by "
        "wide time gaps. When the gap passes, all rooms finish before the next "
        "cluster starts, so existing rooms are reused cleanly.",
    ),
    (
        "20. Why did you explicitly reject bool in Session validation?",
        "In Python, bool is a subclass of int, so isinstance(True, int) returns "
        "True. Checking isinstance(value, bool) explicitly ensures Session(id=True, "
        "...) or start=False raises ValueError instead of silently acting like 1 or "
        "0.",
    ),
    (
        "21. Why does validate_allocation check contiguous room numbers 1..rooms_used?",
        "Contiguity ensures the algorithm does not inflate rooms_used or leave empty "
        "phantom room numbers behind, guaranteeing every reported room actually "
        "hosts at least one session.",
    ),
    (
        "22. Why did you measure tracemalloc in a separate pass from timing?",
        "tracemalloc hooks every Python memory allocation and slows execution down "
        "significantly. Running it in an isolated pass after the 7 timed runs keeps "
        "runtime measurements clean.",
    ),
    (
        "23. Why discard one warm-up run before the 7 timed repeats?",
        "The first run populates CPU caches, triggers lazy module lookups, and "
        "stabilizes Python memory pools. Discarding it reduces noise in mean and "
        "standard deviation.",
    ),
    (
        "24. Why does sweep_line sort (-1) finish events before (+1) start events?",
        "Because -1 < +1, tuple comparison processes all sessions ending at time t "
        "before any session starting at time t. Under [start, finish), a room "
        "freeing at t becomes available for reuse at t, so peak active count is "
        "never overstated.",
    ),
    (
        "25. Could a counting array beat O(n log n) in any dataset?",
        "Yes, if timestamps are small integers in [0, T] with T << n log n (like our "
        "small_bounded workload with T = 48 and n = 10^6), a difference array of "
        "size T + 1 finds max concurrency in O(n + T) time without sorting, and "
        "bucketed lists can even assign rooms in O(n + T).",
    ),
    (
        "26. Why does pre-sorted input run faster than shuffled input in your "
        "benchmarks?",
        "At n = 1,000,000, greedy_heap ran in 4,112.0 ms on already_sorted vs "
        "6,025.5 ms on shuffled. Python's Timsort detects existing sorted runs in "
        "O(n) comparisons instead of doing full O(n log n) merges.",
    ),
    (
        "27. What happens if two rooms free up at different times before s.start?",
        "The greedy min-heap pops the earliest-finishing room (the root), not "
        "necessarily the most recently freed room. Both choices keep rooms_used "
        "equal to d, though picking the earliest-finishing room is O(log k) with one "
        "root check.",
    ),
    (
        "28. How would you add a 15-minute cleanup gap between lab sessions?",
        "Store (session.finish + 15, room_id) in the heap instead of "
        "(session.finish, room_id), or transform each session to [start, finish + "
        "15) before running the exact same code.",
    ),
    (
        "29. What happens if free_heap holds tuples with equal finish times?",
        "Python compares the second element of the tuple, room_id, which is always a "
        "unique integer among open rooms. No tie can cause a comparison error, and "
        "picking the smaller room_id is deterministic.",
    ),
    (
        "30. How did you verify that your benchmark script did not break correctness?",
        "During the warm-up pass of every benchmark cell, run_benchmarks.py runs "
        "validate_allocation against compute_max_concurrency. Every single one of "
        "the 104 rows in results.csv recorded PASS.",
    ),
    (
        "31. Why did your Python operation counter stay around 2n at n = 10^6 "
        "instead of n log n?",
        "My counter counts Python-level loop comparisons and heappush/heappop calls "
        "(at most n comparisons, n pops, and n pushes). The internal comparisons "
        "inside C-implemented list.sort() (Timsort) and heapq C sifts run in C and "
        "are not intercepted by Python counters.",
    ),
    (
        "32. What is the single biggest takeaway from Case Study 87?",
        "Formalizing the interval convention first ([start, finish) vs closed) and "
        "picking the min-heap key (earliest finish) gives an O(n log n) algorithm "
        "that is simple enough to prove in five lines, verified by an independent "
        "sweep-line oracle, and practical up to one million sessions.",
    ),
]


def build_viva_document(out_dir: Path) -> Path:
    doc = setup_a4_bw_document(header_text="Case Study 87: Viva Preparation | DSA II")
    add_cover_block(
        doc,
        title="Viva Preparation and Code Walkthrough",
        subtitle="Case Study No. 87: Resource Allocation with Interval Partitioning",
        full_page=True,
    )

    add_heading_bw(doc, "1. Thirty-Two Viva Questions and Model Answers")
    for question, answer in VIVA_QA:
        add_body_para(doc, answer, bold_prefix=f"{question} ")

    add_heading_bw(doc, "2. Line-by-Line Source Code Walkthrough")
    add_body_para(
        doc,
        "Below is a plain-English summary of every file in src/ so I can explain "
        "every function during the viva.",
    )
    add_bullet_para(
        doc,
        "Defines MAX_SESSIONS = 1,000,000, MAX_TIME = 1,000,000,000, and the frozen "
        "Session(id, start, finish) dataclass. _check_number rejects booleans and "
        "non-finite numbers (NaN, inf). __post_init__ checks integer id, "
        "non-negative start, finish <= MAX_TIME, and start < finish, raising "
        "descriptive ValueError messages.",
        bold_prefix="src/models.py: ",
    )
    add_bullet_para(
        doc,
        "validate_sessions verifies the container is a sequence (not str or bytes), "
        "enforces len <= MAX_SESSIONS, checks each item is a Session, and catches "
        "duplicate ids using a seen_ids set. sort_sessions_by_start sorts "
        "deterministically by (s.start, s.finish, s.id). make_stats creates the "
        "counter dictionary.",
        bold_prefix="src/utils.py: ",
    )
    add_bullet_para(
        doc,
        "_run_greedy_heap validates and sorts sessions, then iterates once. If "
        "free_heap is non-empty and free_heap[0][0] <= session.start (when "
        "allow_equal_boundary=True), it pops the earliest-finishing room and reuses "
        "it; otherwise it increments rooms_used. It assigns the room and pushes "
        "(session.finish, room_id). allocate_rooms_greedy passes True; "
        "allocate_rooms_strict_lt passes False to demonstrate the broken < rule.",
        bold_prefix="src/greedy_heap.py: ",
    )
    add_bullet_para(
        doc,
        "allocate_rooms_bruteforce validates and sorts sessions, maintains a list "
        "room_finishes of latest finish times, and scans index 0..k-1 linearly for "
        "the first room with finish_time <= session.start. If none is free, it "
        "appends a new room.",
        bold_prefix="src/first_fit_bruteforce.py: ",
    )
    add_bullet_para(
        doc,
        "compute_max_concurrency creates (finish, -1) and (start, +1) events, sorts "
        "them so -1 precedes +1 at equal timestamps, and returns the peak running "
        "sum. allocate_rooms_sweep uses (time, delta, id) events and a stack "
        "free_rooms of freed room ids to build a full assignment in O(n log n).",
        bold_prefix="src/sweep_line.py: ",
    )
    add_bullet_para(
        doc,
        "validate_allocation checks rooms_used >= 0, exact id match between sessions "
        "and assignments, valid contiguous room ids 1..rooms_used, zero overlaps "
        "inside each room via _check_room_overlaps, and rooms_used == "
        "compute_max_concurrency. assert_valid_allocation raises AssertionError if "
        "any check fails.",
        bold_prefix="src/validator.py: ",
    )
    add_bullet_para(
        doc,
        "Contains seeded dataset builders (SEED = 42): generate_random, "
        "generate_fully_overlapping, generate_no_overlap, generate_nested (depth "
        "32), generate_many_ties (20 start values), generate_small_bounded (slots "
        "0..48), generate_disjoint_clusters, and generate_sorted_and_shuffled.",
        bold_prefix="src/generators.py: ",
    )

    doc.add_page_break()
    add_heading_bw(doc, "3. One-Page Viva Cheat Sheet")
    add_bw_table(
        doc,
        ["Item", "Key Fact / Formula"],
        [
            [
                "Interval Convention",
                "Half-open [start, finish); reuse when room_finish <= next.start",
            ],
            ["Lower Bound", "d overlapping sessions at peak instant t need >= d rooms"],
            [
                "Upper Bound",
                "Opening room r means r-1 open rooms + new session overlap at start "
                "=> r <= d",
            ],
            [
                "Greedy + Min-Heap",
                "Time O(n log n), Aux Space O(n) total / O(k) heap; 3,613.2 ms, 91.9 "
                "MB at n=10^6 random",
            ],
            [
                "First-Fit Brute Force",
                "Time O(n log n + n*k), O(n^2) worst; 5,666.3 ms at n=10^4 "
                "fully_overlapping",
            ],
            [
                "Sweep-Line + Stack",
                "Time O(n log n), Aux Space O(n) for 2n tuples; 5,390.2 ms, 206.4 MB "
                "at n=10^6 random",
            ],
            [
                "Start vs Finish Sort",
                "Finish sort fails on [(0,4), (2,6), (6,7), (4,8), (4,8)]: 4 rooms "
                "vs optimal 3",
            ],
            [
                "Test & Lint Proof",
                "32/32 pytest passed, 100% src/ coverage, 0 ruff warnings, 104/104 "
                "benchmark PASS",
            ],
        ],
        font_size=9.5,
    )

    docx_path = out_dir / "05_Viva_Preparation.docx"
    pdf_path = out_dir / "05_Viva_Preparation.pdf"
    doc.save(str(docx_path))
    convert_docx_to_pdf(docx_path, pdf_path)
    return pdf_path


if __name__ == "__main__":
    out = PROJECT_ROOT / "docs"
    out.mkdir(parents=True, exist_ok=True)
    pdf = build_viva_document(out)
    print(f"Generated {pdf}")
