import sys
import time
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

BLACK = RGBColor(0, 0, 0)
WHITE = RGBColor(255, 255, 255)
LIGHT_GREY = RGBColor(230, 230, 230)
CODE_BG = RGBColor(245, 245, 245)
FONT_MAIN = "Arial"
FONT_MONO = "Consolas"


def _set_white_background(slide) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = WHITE


def _force_black_hyperlinks(prs: Presentation) -> None:
    """Set presentation theme hyperlink colors to black to obey B&W text rules."""
    theme_part = prs.slide_masters[0].part.part_related_by(
        "http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme"
    )
    from lxml import etree

    root = etree.fromstring(theme_part.blob)
    for tag in ("hlink", "folHlink"):
        el = root.find(
            f".//{{http://schemas.openxmlformats.org/drawingml/2006/main}}{tag}"
        )
        if el is not None:
            for child in list(el):
                el.remove(child)
            srgb = etree.SubElement(
                el, "{http://schemas.openxmlformats.org/drawingml/2006/main}srgbClr"
            )
            srgb.set("val", "000000")
    theme_part._blob = etree.tostring(root)


def _add_header_and_footer(slide, title_text: str, slide_num: int) -> None:
    # Top title
    title_box = slide.shapes.add_textbox(
        Inches(0.6), Inches(0.3), Inches(12.1), Inches(0.75)
    )
    tf = title_box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    run = p.add_run()
    run.text = title_text
    run.font.name = FONT_MAIN
    run.font.size = Pt(24)
    run.font.bold = True
    run.font.color.rgb = BLACK

    # Thin black rule under title
    line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(1.02), Inches(12.1), Inches(0.02)
    )
    line.fill.solid()
    line.fill.fore_color.rgb = BLACK
    line.line.fill.background()

    # Footer
    ftr_box = slide.shapes.add_textbox(
        Inches(0.6), Inches(7.02), Inches(12.1), Inches(0.35)
    )
    tf_f = ftr_box.text_frame
    p_f = tf_f.paragraphs[0]
    run_f = p_f.add_run()
    run_f.text = (
        f"Daksh Ranjan Srivastava | Roll No: 150096725087 | "
        f"ITM Skills University | Case Study 87   |   Slide {slide_num} / 4"
    )
    run_f.font.name = FONT_MAIN
    run_f.font.size = Pt(10)
    run_f.font.color.rgb = BLACK


def _add_bullets(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    items: list[str],
    font_size: int = 16,
) -> None:
    box = slide.shapes.add_textbox(
        Inches(left), Inches(top), Inches(width), Inches(height)
    )
    tf = box.text_frame
    tf.word_wrap = True
    for idx, text in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(10)
        run = p.add_run()
        run.text = f"- {text}"
        run.font.name = FONT_MAIN
        run.font.size = Pt(font_size)
        run.font.color.rgb = BLACK


def _add_bw_table(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    headers: list[str],
    rows: list[list[str]],
    font_size: int = 12,
) -> None:
    shape = slide.shapes.add_table(
        len(rows) + 1,
        len(headers),
        Inches(left),
        Inches(top),
        Inches(width),
        Inches(height),
    )
    table = shape.table
    for c_idx, head in enumerate(headers):
        cell = table.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = LIGHT_GREY
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT
        run = p.add_run()
        run.text = head
        run.font.name = FONT_MAIN
        run.font.size = Pt(font_size)
        run.font.bold = True
        run.font.color.rgb = BLACK

    for r_idx, row in enumerate(rows, start=1):
        for c_idx, val in enumerate(row):
            cell = table.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = WHITE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT
            run = p.add_run()
            run.text = val
            run.font.name = FONT_MAIN
            run.font.size = Pt(font_size)
            run.font.color.rgb = BLACK


def _set_notes(slide, text: str) -> None:
    slide.notes_slide.notes_text_frame.text = text


def convert_pptx_to_pdf(pptx_path: Path, pdf_path: Path) -> None:
    """Convert PPTX to PDF using PowerPoint COM automation."""
    import win32com.client  # type: ignore[import-untyped]

    ppt = win32com.client.DispatchEx("PowerPoint.Application")
    ppt.Visible = 1
    try:
        pres = ppt.Presentations.Open(str(pptx_path.resolve()), WithWindow=False)
        pres.SaveAs(str(pdf_path.resolve()), 32)  # ppSaveAsPDF = 32
        pres.Close()
    finally:
        ppt.Quit()
        time.sleep(0.3)


def build_presentation(out_dir: Path) -> Path:
    figures_dir = PROJECT_ROOT / "benchmarks" / "figures"
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    _force_black_hyperlinks(prs)
    blank = prs.slide_layouts[6]

    # Slide 1: Scenario and Problem Model
    s1 = prs.slides.add_slide(blank)
    _set_white_background(s1)
    _add_header_and_footer(s1, "1. Scenario and Problem Model", 1)
    _add_bullets(
        s1,
        0.6,
        1.35,
        5.5,
        5.2,
        [
            "Input: n sessions as [start, finish), 0 <= start < finish <= 10^9",
            "Output: session -> room (1..k) and minimum rooms_used",
            "Half-open convention: finish <= next.start allows reuse",
            "Goal: zero room overlaps and rooms_used == max concurrency",
            "Validation: rejects bad types, start >= finish, duplicate ids",
        ],
        font_size=16,
    )
    s1.shapes.add_picture(
        str(figures_dir / "G5_gantt_schedule.png"),
        Inches(6.6),
        Inches(1.18),
        width=Inches(5.7),
    )
    s1.shapes.add_picture(
        str(figures_dir / "G6_concurrency_step.png"),
        Inches(6.6),
        Inches(4.12),
        width=Inches(5.7),
    )
    _set_notes(
        s1,
        "Good morning. This is Case Study 87 on Resource Allocation with Interval "
        "Partitioning. A university lab receives n session requests, each with a start "
        "and finish time, and we want to assign every session to a room using the "
        "fewest"
        "possible rooms. I model each session as a half-open interval [start, finish). "
        "Because the finish endpoint is excluded, two sessions like [1, 4) and [4, "
        "7) do"
        "not overlap and can share Room 1, as shown in the Gantt chart on the top "
        "right."
        "On the bottom right, the active concurrency step chart shows that at time 5 "
        "three sessions run together, so at least 3 rooms are always needed. Our "
        "goal is"
        "to match that lower bound of 3 rooms every time, while catching invalid "
        "inputs"
        "early with clear errors.",
    )

    # Slide 2: Algorithms and Complexity
    s2 = prs.slides.add_slide(blank)
    _set_white_background(s2)
    _add_header_and_footer(s2, "2. Algorithms and Complexity", 2)

    code_box = s2.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(1.25), Inches(5.9), Inches(2.85)
    )
    code_box.fill.solid()
    code_box.fill.fore_color.rgb = CODE_BG
    code_box.line.color.rgb = BLACK
    tf_c = code_box.text_frame
    tf_c.word_wrap = True
    p_c = tf_c.paragraphs[0]
    r_c = p_c.add_run()
    r_c.text = (
        "sort sessions by (start, finish, id)\n"
        "for s in ordered:\n"
        "  if heap and heap[0][0] <= s.start:\n"
        "    _, room = heappop(heap)\n"
        "  else:\n"
        "    rooms_used += 1; room = rooms_used\n"
        "  assignments[s.id] = room\n"
        "  heappush(heap, (s.finish, room))"
    )
    r_c.font.name = FONT_MONO
    r_c.font.size = Pt(13)
    r_c.font.color.rgb = BLACK

    _add_bullets(
        s2,
        6.8,
        1.3,
        5.9,
        2.7,
        [
            "Heap key = earliest finish time across open rooms",
            "If earliest room is busy (> start), all rooms are busy",
            "Sorting by start ensures no earlier session arrives later",
            "Counterexample to finish sorting: 4 rooms vs optimal 3",
        ],
        font_size=15,
    )

    _add_bw_table(
        s2,
        0.6,
        4.35,
        12.1,
        2.3,
        ["Approach", "Time Complexity", "Auxiliary Space", "Key Trade-off"],
        [
            [
                "A: Greedy + Min-Heap",
                "O(n log n)",
                "O(n) total, O(k) heap",
                "Fast across all k; stdlib heapq",
            ],
            [
                "B: First-Fit Brute Force",
                "O(n log n + n*k), O(n^2) worst",
                "O(n)",
                "Low constant at tiny k; collapses at large k",
            ],
            [
                "C: Sweep-Line + Stack",
                "O(n log n)",
                "O(n) for 2n events",
                "Independent concurrency oracle; 2.2x RAM",
            ],
        ],
        font_size=13,
    )
    _set_notes(
        s2,
        "I implemented three approaches to compare theory against measured behaviour. "
        "Approach A is the greedy min-heap algorithm shown at the top left. We sort "
        "sessions by start time, then keep a min-heap keyed by each room's earliest "
        "finish time. Why earliest finish? Because if the room that becomes free first "
        "is still busy when the next session starts, then every other open room is "
        "also"
        "busy, so opening a new room is forced. We only need O(1) to inspect the root "
        "and O(log k) to update it, giving O(n log n) total time. Approach B scans "
        "rooms"
        "linearly, which is simple but degrades to O(n squared) when concurrency k is "
        "large. Approach C sorts 2n start and finish events; it serves as an "
        "independent"
        "oracle for max concurrency and also assigns rooms using a free-room stack.",
    )

    # Slide 3: Experimental Evidence
    s3 = prs.slides.add_slide(blank)
    _set_white_background(s3)
    _add_header_and_footer(
        s3, "3. Experimental Evidence (rooms == max concurrency in 100% of tests)", 3
    )
    s3.shapes.add_picture(
        str(figures_dir / "G1_runtime_vs_n.png"),
        Inches(0.8),
        Inches(1.15),
        width=Inches(5.45),
    )
    s3.shapes.add_picture(
        str(figures_dir / "G7_convention_demo.png"),
        Inches(6.85),
        Inches(1.15),
        width=Inches(5.65),
    )
    _add_bw_table(
        s3,
        0.6,
        4.92,
        12.1,
        1.9,
        [
            "Workload (n)",
            "Greedy Mean",
            "Brute Force Mean",
            "Sweep-Line Mean",
            "Correctness",
        ],
        [
            [
                "random (n=1,000,000)",
                "3,613.2 ms (91.9 MB)",
                "cutoff > 10^4",
                "5,390.2 ms (206.4 MB)",
                "rooms == 2,715 (PASS)",
            ],
            [
                "fully_overlapping (n=10,000)",
                "10.7 ms",
                "5,666.3 ms (528x slower)",
                "17.3 ms",
                "rooms == 10,000 (PASS)",
            ],
            [
                "small_bounded (n=1,000,000)",
                "3,538.6 ms",
                "cutoff > 10^4",
                "2,564.2 ms",
                "rooms == 381,936 (PASS)",
            ],
        ],
        font_size=12,
    )
    _set_notes(
        s3,
        "All 32 pytest cases and all 104 benchmark cells passed validation, meaning "
        "rooms used equaled max concurrency in 100% of runs. On the top left graph, "
        "greedy and sweep-line scale smoothly to one million sessions, where greedy "
        "takes 3.61 seconds and 91.9 MB on random data compared to 5.39 seconds and "
        "206.4 MB for sweep-line. Brute force had to be stopped at n = 10,000 "
        "because on"
        "fully overlapping sessions it already took 5.67 seconds, 528 times slower "
        "than"
        "greedy. Two surprises stood out: at n = 100 and 1,000 on shuffled data, brute "
        "force slightly beat greedy because k was small, and at one million sessions "
        "on"
        "small bounded timestamps, sweep-line beat greedy due to Timsort runs on ties. "
        "Finally, the chart on the top right proves that using strict < instead of <= "
        "doubles room demand on back-to-back sessions.",
    )

    # Slide 4: Recommendation, Limitations, and Links
    s4 = prs.slides.add_slide(blank)
    _set_white_background(s4)
    _add_header_and_footer(
        s4, "4. Recommendation, Limitations, and Deliverable Links", 4
    )
    _add_bullets(
        s4,
        0.6,
        1.25,
        6.1,
        5.3,
        [
            "Recommend Greedy + Min-Heap for general lab scheduling",
            "Optimal k = d verified in 100% of tests (100% src coverage)",
            "Less than half the memory of sweep-line at n = 10^6",
            "Limitations: assumes offline batch and identical rooms",
            "Real labs need gap buffers, room capacities, float care",
        ],
        font_size=16,
    )

    # Links box on right
    links_box = s4.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(6.9), Inches(1.25), Inches(5.8), Inches(5.3)
    )
    links_box.fill.solid()
    links_box.fill.fore_color.rgb = CODE_BG
    links_box.line.color.rgb = BLACK
    tf_l = links_box.text_frame
    tf_l.vertical_anchor = MSO_ANCHOR.TOP
    tf_l.word_wrap = True

    p_head = tf_l.paragraphs[0]
    p_head.space_after = Pt(12)
    r_head = p_head.add_run()
    r_head.text = "Links to Complete Deliverables"
    r_head.font.name = FONT_MAIN
    r_head.font.size = Pt(17)
    r_head.font.bold = True
    r_head.font.color.rgb = BLACK

    links = [
        (
            "GitHub Repository",
            "https://github.com/<username>/case87-interval-partitioning",
        ),
        (
            "1. Algorithm Design Document",
            "https://github.com/<username>/case87-interval-partitioning/blob/main/docs/01_Algorithm_Design_Document.pdf",
        ),
        (
            "2. Source Code and Tests",
            "https://github.com/<username>/case87-interval-partitioning/tree/main/src",
        ),
        (
            "3. Analytical Report (5 pages)",
            "https://github.com/<username>/case87-interval-partitioning/blob/main/docs/03_Analytical_Report.pdf",
        ),
        (
            "4. Benchmark Package (CSV + Plots)",
            "https://github.com/<username>/case87-interval-partitioning/tree/main/benchmarks",
        ),
    ]
    for label, url in links:
        p_lbl = tf_l.add_paragraph()
        p_lbl.space_after = Pt(2)
        r_lbl = p_lbl.add_run()
        r_lbl.text = label
        r_lbl.font.name = FONT_MAIN
        r_lbl.font.size = Pt(13)
        r_lbl.font.bold = True
        r_lbl.font.color.rgb = BLACK

        p_url = tf_l.add_paragraph()
        p_url.space_after = Pt(10)
        r_url = p_url.add_run()
        r_url.text = url
        r_url.hyperlink.address = url
        r_url.font.name = FONT_MONO
        r_url.font.size = Pt(9.5)
        r_url.font.underline = True
        r_url.font.color.rgb = BLACK

    _set_notes(
        s4,
        "Based on both theory and benchmark evidence, I recommend Greedy with Min-Heap "
        "as the default allocator. It matches the theoretical optimum in every "
        "single test"
        "and benchmark run, handles one million random sessions in 3.6 seconds, and "
        "uses"
        "less than half the memory of the sweep-line method. For deployment in a real "
        "university lab, three limitations matter: cleaning buffers between sessions "
        "can be added by extending finish times by a gap g, differing room capacities "
        "require a constrained matching model instead of one heap, and online arrivals "
        "require handling requests before future start times are known. The panel on "
        "the"
        "right links directly to the repository, design document, source code, report, "
        "and benchmark files. Thank you, and I am ready for questions.",
    )

    pptx_path = out_dir / "04_Presentation.pptx"
    pdf_path = out_dir / "04_Presentation.pdf"
    prs.save(str(pptx_path))
    convert_pptx_to_pdf(pptx_path, pdf_path)
    return pdf_path


if __name__ == "__main__":
    out = PROJECT_ROOT / "docs"
    out.mkdir(parents=True, exist_ok=True)
    pdf = build_presentation(out)
    print(f"Generated {pdf}")
