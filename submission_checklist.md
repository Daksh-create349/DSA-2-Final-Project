# Submission Checklist (Case Study No. 87)

- **Student:** Daksh Ranjan Srivastava | **Roll No:** 150096725087
- **Course:** Data Structures and Algorithm II | **Semester III : Sprint II**

| # | Requirement | Status | Evidence / File |
|---|---|---|---|
| 1 | Name and Roll No on every document and slide footer | PASS | `docs/01_Algorithm_Design_Document.pdf`, `docs/03_Analytical_Report.pdf`, `docs/04_Presentation.pdf`, `docs/05_Viva_Preparation.pdf`, `README.md` |
| 2 | Input, output, assumptions, constraints, success criteria before code | PASS | `docs/01_Algorithm_Design_Document.pdf` Sections 1-7 |
| 3 | Pseudocode + correctness proof (lower bound, upper bound, invariant) | PASS | `docs/01_Algorithm_Design_Document.pdf` Sections 8-9 |
| 4 | At least 2 approaches implemented (3 implemented) agreeing on all tests | PASS | `src/greedy_heap.py`, `src/first_fit_bruteforce.py`, `src/sweep_line.py` |
| 5 | Validator passes everywhere; rooms == max concurrency | PASS | `src/validator.py`, `tests/validation_results.md`, `benchmarks/results/results.csv` (104/104 PASS) |
| 6 | All 19 test categories exist and pass | PASS | `tests/test_cases.py`, `tests/validation_results.md` (32/32 pytest passed) |
| 7 | Test coverage on `src/` >= 95% | PASS | `pytest --cov=src` = 100% (278/278 statements) |
| 8 | Zero lint warnings (`ruff`), consistent formatting, no dead code | PASS | `ruff check .` = All checks passed |
| 9 | Type hints on all functions, short public docstrings, WHY comments | PASS | Checked across `src/` |
| 10 | Simple, explainable student-level code | PASS | `src/*.py`, walkthrough in `docs/05_Viva_Preparation.pdf` |
| 11 | Disconnected / unreachable state mapping explained | PASS | `docs/01_Algorithm_Design_Document.pdf` Section 13, `tests/test_cases.py` |
| 12 | Benchmarks: same datasets, 7 repeats, mean/median/std, op counts, memory | PASS | `benchmarks/run_benchmarks.py`, `benchmarks/results/results.csv` |
| 13 | 7 high-res graphs with titles, labelled axes, units, legends | PASS | `benchmarks/figures/G1_*.png` through `G7_*.png` (300 dpi) |
| 14 | Results table with size, dataset, approach, runtime, memory, correctness | PASS | `benchmarks/results/summary_table.md`, `docs/03_Analytical_Report.pdf` Section 6 |
| 15 | Theoretical complexity and measured performance discussed separately | PASS | `docs/03_Analytical_Report.pdf` Section 4 vs Section 7 |
| 16 | Both scenario-specific questions answered with concrete numbers | PASS | `docs/03_Analytical_Report.pdf` Section 9 |
| 17 | Failure case + safeguards + supporting/challenging experimental evidence | PASS | `docs/03_Analytical_Report.pdf` Section 9 |
| 18 | Surprising results explained honestly | PASS | `docs/03_Analytical_Report.pdf` Section 10 |
| 19 | Analytical report is 5-7 pages | PASS | `docs/03_Analytical_Report.pdf` = 5 pages |
| 20 | Slide deck has exactly 4 slides with hyperlink placeholders and notes | PASS | `docs/04_Presentation.pptx` / `.pdf` = 4 slides, `LINKS_TO_UPDATE.md` |
| 21 | All documents black and white only; figures/diagrams coloured | PASS | Verified on rendered PDFs and slides |
| 22 | Zero fabricated numbers; traceable to `results.csv` | PASS | All tables/charts generated from `results.csv` and `convention_demo.csv` |
| 23 | Human-style writing check (0 banned words, no emojis/em-dashes) | PASS | Automated scan: 0 issues across all docs |
| 24 | Reproducible README | PASS | `README.md`, `requirements.txt`, `SEED = 42` |
| 25 | Viva document with 30+ Q&A plus line-by-line code walkthrough | PASS | `docs/05_Viva_Preparation.pdf` (32 Q&As + walkthrough + cheat sheet) |
| 26 | Zip package created | PASS | `Case87_DakshRanjanSrivastava_150096725087.zip` |
