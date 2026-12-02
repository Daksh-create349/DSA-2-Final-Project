import time
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

BLACK = RGBColor(0, 0, 0)
FONT_BODY = "Times New Roman"
FONT_MONO = "Consolas"

STUDENT_DETAILS = [
    ("Name", "Daksh Ranjan Srivastava"),
    ("Roll No", "150096725087"),
    ("University", "ITM Skills University, School of Future Tech"),
    ("Programme", "B.Tech CSE 2025-29"),
    ("Course", "Data Structures and Algorithm II"),
    ("Semester", "Semester III : Sprint II"),
    ("Case Study", "Case Study No. 87: Resource Allocation with Interval Partitioning"),
    ("Topic", "Greedy Algorithms & Min-Heaps"),
]


def setup_a4_bw_document(
    header_text: str,
    footer_left: str = "Daksh Ranjan Srivastava | Roll No: 150096725087",
) -> Document:
    """Create an A4 black-and-white document with 2.5 cm margins and headers/footers."""
    doc = Document()
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.5)
    section.different_first_page_header_footer = True

    normal = doc.styles["Normal"]
    normal.font.name = FONT_BODY
    normal.font.size = Pt(11)
    normal.font.color.rgb = BLACK
    normal.paragraph_format.line_spacing = 1.15
    normal.paragraph_format.space_after = Pt(4)
    normal.paragraph_format.space_before = Pt(0)

    # Header (subsequent pages)
    hdr_para = section.header.paragraphs[0]
    hdr_para.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    hdr_run = hdr_para.add_run(header_text)
    hdr_run.font.name = FONT_BODY
    hdr_run.font.size = Pt(9)
    hdr_run.font.color.rgb = BLACK

    # Footer with left text + right page number
    ftr_para = section.footer.paragraphs[0]
    ftr_run = ftr_para.add_run(f"{footer_left}   |   Page ")
    ftr_run.font.name = FONT_BODY
    ftr_run.font.size = Pt(9)
    ftr_run.font.color.rgb = BLACK
    _append_page_number_field(ftr_para)

    return doc


def _append_page_number_field(paragraph) -> None:
    run = paragraph.add_run()
    run.font.name = FONT_BODY
    run.font.size = Pt(9)
    run.font.color.rgb = BLACK
    fld_begin = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w"))
    instr = parse_xml(
        r'<w:instrText %s xml:space="preserve"> PAGE </w:instrText>' % nsdecls("w")
    )
    fld_sep = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"))
    fld_end = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"))
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_sep)
    run._r.append(fld_end)


def add_heading_bw(doc: Document, text: str, level: int = 1) -> None:
    """Add a black-and-white heading without default blue theme styling."""
    p = doc.add_paragraph()
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.space_before = Pt(10 if level == 1 else 7)
    p.paragraph_format.space_after = Pt(3)
    run = p.add_run(text)
    run.font.name = FONT_BODY
    run.font.bold = True
    run.font.color.rgb = BLACK
    run.font.size = Pt(13 if level == 1 else 11.5)


def add_body_para(doc: Document, text: str, bold_prefix: str = "") -> None:
    """Add a standard body paragraph in 11pt Times New Roman, black."""
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.space_after = Pt(4)
    if bold_prefix:
        r_pre = p.add_run(bold_prefix)
        r_pre.font.name = FONT_BODY
        r_pre.font.size = Pt(11)
        r_pre.font.bold = True
        r_pre.font.color.rgb = BLACK
    r = p.add_run(text)
    r.font.name = FONT_BODY
    r.font.size = Pt(11)
    r.font.color.rgb = BLACK


def add_bullet_para(doc: Document, text: str, bold_prefix: str = "") -> None:
    """Add a plain bullet item in black and white."""
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.space_after = Pt(2)
    if bold_prefix:
        r_pre = p.add_run(bold_prefix)
        r_pre.font.name = FONT_BODY
        r_pre.font.size = Pt(11)
        r_pre.font.bold = True
        r_pre.font.color.rgb = BLACK
    r = p.add_run(text)
    r.font.name = FONT_BODY
    r.font.size = Pt(11)
    r.font.color.rgb = BLACK


def add_code_block(doc: Document, lines: list[str], font_size: float = 9.0) -> None:
    """Add a monospace pseudocode or code block with light grey border/fill."""
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = table.cell(0, 0)
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="F5F5F5"/>')
    cell._tc.get_or_add_tcPr().append(shading)
    _set_cell_borders(cell)
    p = cell.paragraphs[0]
    p.paragraph_format.line_spacing = 1.08
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run("\n".join(lines))
    run.font.name = FONT_MONO
    run.font.size = Pt(font_size)
    run.font.color.rgb = BLACK
    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(3)


def _set_cell_borders(cell) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    borders = OxmlElement("w:tcBorders")
    for side in ("top", "left", "bottom", "right"):
        edge = OxmlElement(f"w:{side}")
        edge.set(qn("w:val"), "single")
        edge.set(qn("w:sz"), "4")
        edge.set(qn("w:space"), "0")
        edge.set(qn("w:color"), "000000")
        borders.append(edge)
    tc_pr.append(borders)


def add_bw_table(
    doc: Document,
    headers: list[str],
    rows: list[list[str]],
    font_size: float = 9.5,
    right_align_cols: set[int] | None = None,
) -> None:
    """Add a black-bordered table with light-grey header shading."""
    right_cols = right_align_cols or set()
    table = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    for col_idx, header in enumerate(headers):
        cell = table.cell(0, col_idx)
        shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="E6E6E6"/>')
        cell._tc.get_or_add_tcPr().append(shading)
        _set_cell_borders(cell)
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        if col_idx in right_cols:
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        run = p.add_run(header)
        run.font.name = FONT_BODY
        run.font.size = Pt(font_size)
        run.font.bold = True
        run.font.color.rgb = BLACK

    for row_idx, row in enumerate(rows, start=1):
        for col_idx, val in enumerate(row):
            cell = table.cell(row_idx, col_idx)
            _set_cell_borders(cell)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(1.5)
            p.paragraph_format.space_after = Pt(1.5)
            if col_idx in right_cols:
                p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            run = p.add_run(str(val))
            run.font.name = FONT_BODY
            run.font.size = Pt(font_size)
            run.font.color.rgb = BLACK

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(3)


def add_cover_block(
    doc: Document, title: str, subtitle: str, full_page: bool = True
) -> None:
    """Add a formal black-and-white cover page or compact title block."""
    p_uni = doc.add_paragraph()
    p_uni.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_uni.paragraph_format.space_before = Pt(18 if full_page else 0)
    r_uni = p_uni.add_run("ITM SKILLS UNIVERSITY, SCHOOL OF FUTURE TECH")
    r_uni.font.name = FONT_BODY
    r_uni.font.size = Pt(13)
    r_uni.font.bold = True
    r_uni.font.color.rgb = BLACK

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_after = Pt(12 if full_page else 4)
    r_sub = p_sub.add_run(
        "B.Tech CSE 2025-29 | Data Structures and Algorithm II | Semester III : "
        "Sprint II"
    )
    r_sub.font.name = FONT_BODY
    r_sub.font.size = Pt(10.5)
    r_sub.font.color.rgb = BLACK

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(20 if full_page else 4)
    p_title.paragraph_format.space_after = Pt(4)
    r_title = p_title.add_run(title)
    r_title.font.name = FONT_BODY
    r_title.font.size = Pt(17 if full_page else 14)
    r_title.font.bold = True
    r_title.font.color.rgb = BLACK

    p_case = doc.add_paragraph()
    p_case.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_case.paragraph_format.space_after = Pt(16 if full_page else 6)
    r_case = p_case.add_run(subtitle)
    r_case.font.name = FONT_BODY
    r_case.font.size = Pt(12 if full_page else 11)
    r_case.font.color.rgb = BLACK

    rows = [[k, v] for k, v in STUDENT_DETAILS]
    add_bw_table(doc, ["Field", "Details"], rows, font_size=10.0 if full_page else 9.0)
    if full_page:
        doc.add_page_break()


def convert_docx_to_pdf(docx_path: Path, pdf_path: Path) -> None:
    """Convert a DOCX file to PDF using Microsoft Word COM automation."""
    import win32com.client  # type: ignore[import-untyped]

    word = win32com.client.DispatchEx("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    try:
        doc = word.Documents.Open(str(docx_path.resolve()))
        doc.SaveAs(str(pdf_path.resolve()), FileFormat=17)
        doc.Close(False)
    finally:
        word.Quit()
        time.sleep(0.3)
