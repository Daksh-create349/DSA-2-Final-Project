# Validation Results Summary

Generated directly from code execution (seed = 42).

| Test Case | Expected | Actual | Status |
|---|---|---|---|
| 1. Empty input | rooms=0, oracle=0 | A=0, B=0, C=0, oracle=0 | PASS |
| 2. Single session | rooms=1, oracle=1 | A=1, B=1, C=1, oracle=1 | PASS |
| 3. Back-to-back [1,3),[3,5) | rooms=1, oracle=1 | A=1, B=1, C=1, oracle=1 | PASS |
| 4. Strict-< convention demo | rooms=2 (extra room) | strict_< rooms=2 | PASS |
| 5. Identical start times | rooms=4, oracle=4 | A=4, B=4, C=4, oracle=4 | PASS |
| 6. Duplicate intervals (n=5) | rooms=5, oracle=5 | A=5, B=5, C=5, oracle=5 | PASS |
| 7. Nested sessions | rooms=2, oracle=2 | A=2, B=2, C=2, oracle=2 | PASS |
| 8. Unsorted vs sorted (n=40) | rooms=2, oracle=2 | A=2, B=2, C=2, oracle=2 | PASS |
| 9. Fully overlapping (n=15) | rooms=15, oracle=15 | A=15, B=15, C=15, oracle=15 | PASS |
| 10. No overlap (n=20) | rooms=1, oracle=1 | A=1, B=1, C=1, oracle=1 | PASS |
| 11. Chain back-to-back (n=11) | rooms=1, oracle=1 | A=1, B=1, C=1, oracle=1 | PASS |
| 12. Max boundary values (10^9) | rooms=2, oracle=2 | A=2, B=2, C=2, oracle=2 | PASS |
| 13. Disjoint clusters | rooms=3, oracle=3 | A=3, B=3, C=3, oracle=3 | PASS |
| 14. Invalid inputs raise ValueError | ValueError raised | ValueError raised | PASS |
| 15. Float times with ties | rooms=2, oracle=2 | A=2, B=2, C=2, oracle=2 | PASS |
| 16. Hand-worked 7-session trace | rooms=3, oracle=3 | A=3, B=3, C=3, oracle=3 | PASS |
| 17. Adversarial finish-descending | rooms=4, oracle=4 | A=4, B=4, C=4, oracle=4 | PASS |
| 18. Random cross-check (550 cases) | 550/550 agree & valid | 550/550 agree & valid | PASS |
| 19. Validator catches corruption | is_valid=False | is_valid=False | PASS |
