# Hand-Worked Example (7 Sessions)

Student: Daksh Ranjan Srivastava | Roll No: 150096725087
Case Study No. 87: Resource Allocation with Interval Partitioning

## Input (Unsorted)

Intervals use the half-open convention `[start, finish)`.

| Session ID | Start | Finish |
|------------|-------|--------|
| 1          | 9     | 12     |
| 2          | 1     | 4      |
| 3          | 2     | 6      |
| 4          | 4     | 7      |
| 5          | 5     | 9      |
| 6          | 7     | 10     |
| 7          | 10    | 12     |

## Step 1: Sort by (start, finish, id)

Sorted order:
1. Session 2: `[1, 4)`
2. Session 3: `[2, 6)`
3. Session 4: `[4, 7)`
4. Session 5: `[5, 9)`
5. Session 6: `[7, 10)`
6. Session 1: `[9, 12)`
7. Session 7: `[10, 12)`

## Step 2: Trace Greedy Min-Heap

Heap entries are `(finish_time, room_id)`. Reuse rule: `heap[0][0] <= session.start`.

| Step | Session | Heap Before | Check (`min_finish <= start`) | Action | Room Assigned | Heap After (array order) |
|------|---------|-------------|-------------------------------|--------|---------------|--------------------------|
| 1 | S2 `[1, 4)` | `[]` | heap empty | Open Room 1, push `(4, 1)` | Room 1 | `[(4, 1)]` |
| 2 | S3 `[2, 6)` | `[(4, 1)]` | `4 <= 2` is False | Open Room 2, push `(6, 2)` | Room 2 | `[(4, 1), (6, 2)]` |
| 3 | S4 `[4, 7)` | `[(4, 1), (6, 2)]` | `4 <= 4` is True | Pop `(4, 1)`, push `(7, 1)` | Room 1 | `[(6, 2), (7, 1)]` |
| 4 | S5 `[5, 9)` | `[(6, 2), (7, 1)]` | `6 <= 5` is False | Open Room 3, push `(9, 3)` | Room 3 | `[(6, 2), (7, 1), (9, 3)]` |
| 5 | S6 `[7, 10)` | `[(6, 2), (7, 1), (9, 3)]` | `6 <= 7` is True | Pop `(6, 2)`, push `(10, 2)` | Room 2 | `[(7, 1), (9, 3), (10, 2)]` |
| 6 | S1 `[9, 12)` | `[(7, 1), (9, 3), (10, 2)]` | `7 <= 9` is True | Pop `(7, 1)`, push `(12, 1)` | Room 1 | `[(9, 3), (10, 2), (12, 1)]` |
| 7 | S7 `[10, 12)` | `[(9, 3), (10, 2), (12, 1)]` | `9 <= 10` is True | Pop `(9, 3)`, push `(12, 3)` | Room 3 | `[(10, 2), (12, 1), (12, 3)]` |

## Step 3: Final Room Schedule and Max Concurrency Check

- Room 1: S2 `[1, 4)`, S4 `[4, 7)`, S1 `[9, 12)`
- Room 2: S3 `[2, 6)`, S6 `[7, 10)`
- Room 3: S5 `[5, 9)`, S7 `[10, 12)`

Total rooms used = 3.

Sweep-line concurrency check:
- `t = 1`: +1 (active = 1)
- `t = 2`: +1 (active = 2)
- `t = 4`: -1 (S2 ends), +1 (S4 starts) -> active = 2
- `t = 5`: +1 (S5 starts) -> active = 3 (peak)
- `t = 6`: -1 (S3 ends) -> active = 2
- `t = 7`: -1 (S4 ends), +1 (S6 starts) -> active = 2
- `t = 9`: -1 (S5 ends), +1 (S1 starts) -> active = 2
- `t = 10`: -1 (S6 ends), +1 (S7 starts) -> active = 2
- `t = 12`: -2 (S1, S7 end) -> active = 0

Maximum concurrency = 3, which equals `rooms_used = 3`.
