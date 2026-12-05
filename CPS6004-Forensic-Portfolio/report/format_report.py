#!/usr/bin/env python3
import re
import sys
import subprocess
import shutil
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.shared import Cm, Inches, Pt, RGBColor, Twips
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph

doc_path, markdown_path = sys.argv[1:3]
md = Path(markdown_path).read_text(encoding="utf-8")
main = md.split("## References", 1)[0]
main = re.sub(r"~~~[\s\S]*?~~~", "", main)
word_count = len(re.findall(r"\b[\w’'-]+\b", main))

doc = Document(doc_path)

NAVY = "102B57"
BLUE = "244D7A"
TEAL = "2AAB9B"
PALE = "EAF0F7"
MID = "C3CEDB"
WHITE = "FFFFFF"
TEXT = "202833"

def set_run(run, size=11, bold=False, color=TEXT, name="Times New Roman", italic=False):
    run.font.name = name
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = RGBColor.from_string(color)

def add_page_field(paragraph, field):
    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = field
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    text = OxmlElement("w:t")
    text.text = "1"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.append(begin)
    run._r.append(instr)
    run._r.append(separate)
    run._r.append(text)
    run._r.append(end)
    set_run(run, 8, color=BLUE)

def add_bottom_rule(paragraph, color=NAVY, size=10):
    p_pr = paragraph._p.get_or_add_pPr()
    borders = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), str(size))
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), color)
    borders.append(bottom)
    p_pr.append(borders)

def shade(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)

def set_cell_margins(cell, top=75, start=90, bottom=75, end=90):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for m, v in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn("w:" + m))
        if node is None:
            node = OxmlElement("w:" + m)
            tc_mar.append(node)
        node.set(qn("w:w"), str(v))
        node.set(qn("w:type"), "dxa")

def set_table_borders(table, color=MID, size=4):
    tbl_pr = table._tbl.tblPr
    borders = tbl_pr.first_child_found_in("w:tblBorders")
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        tbl_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        tag = "w:" + edge
        element = borders.find(qn(tag))
        if element is None:
            element = OxmlElement(tag)
            borders.append(element)
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), str(size))
        element.set(qn("w:space"), "0")
        element.set(qn("w:color"), color)

def set_row_no_split(row):
    tr_pr = row._tr.get_or_add_trPr()
    if tr_pr.find(qn("w:cantSplit")) is None:
        tr_pr.append(OxmlElement("w:cantSplit"))

# Page setup and running header/footer. The first page is kept clean.
for section in doc.sections:
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(2.2)
    section.right_margin = Cm(2.2)
    section.header_distance = Cm(0.8)
    section.footer_distance = Cm(0.8)
    section.different_first_page_header_footer = True

    hp = section.header.paragraphs[0]
    hp.text = "CPS6004  |  DIGITAL FORENSICS AND CYBERCRIME INVESTIGATION PORTFOLIO"
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    hp.paragraph_format.space_after = Pt(2)
    for run in hp.runs:
        set_run(run, 8, color=BLUE)

    section.first_page_header.paragraphs[0].text = ""
    fp = section.footer.paragraphs[0]
    fp.text = "Page "
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in fp.runs:
        set_run(run, 8, color=BLUE)
    add_page_field(fp, "PAGE")
    section.first_page_footer.paragraphs[0].text = ""

# Main document typography.
normal = doc.styles["Normal"]
normal.font.name = "Times New Roman"
normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
normal.font.size = Pt(11)
normal.font.color.rgb = RGBColor.from_string(TEXT)
normal.paragraph_format.line_spacing = 1.10
normal.paragraph_format.space_after = Pt(4.5)

for style_name, size in (("Heading 1", 16), ("Heading 2", 13), ("Heading 3", 11.5)):
    style = doc.styles[style_name]
    style.font.name = "Times New Roman"
    style._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    style.font.size = Pt(size)
    style.font.bold = True
    style.font.color.rgb = RGBColor.from_string(NAVY if style_name != "Heading 3" else BLUE)
    style.paragraph_format.space_before = Pt(12 if size >= 13 else 8)
    style.paragraph_format.space_after = Pt(5)
    style.paragraph_format.keep_with_next = True

for paragraph in doc.paragraphs:
    if paragraph.style.name.startswith("Heading"):
        paragraph.paragraph_format.keep_with_next = True
        continue
    if paragraph.text.strip().startswith("Figure "):
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        paragraph.paragraph_format.keep_with_next = True
        paragraph.paragraph_format.space_before = Pt(5)
        paragraph.paragraph_format.space_after = Pt(3)
        for run in paragraph.runs:
            set_run(run, 9, bold=True, color=BLUE, italic=True)
        continue
    if paragraph.style.name.lower().find("source") >= 0 or paragraph.style.name.lower().find("verbatim") >= 0:
        for run in paragraph.runs:
            set_run(run, 8.5, color=TEXT, name="Courier New")
        paragraph.paragraph_format.line_spacing = 1.0
        paragraph.paragraph_format.space_after = Pt(2)
        continue
    paragraph.paragraph_format.line_spacing = 1.10
    paragraph.paragraph_format.space_after = Pt(4.5)
    if paragraph._p.xpath(".//w:drawing"):
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        paragraph.paragraph_format.keep_together = True
        paragraph.paragraph_format.space_before = Pt(0)
        paragraph.paragraph_format.space_after = Pt(7)
    elif paragraph.text.strip():
        paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    for run in paragraph.runs:
        set_run(run, 11, color=TEXT)

# Rebuild Pandoc's table XML as native Word tables. This avoids LibreOffice
# placing the source table cell text outside the visible table grid.
TABLE_WIDTH = 9360  # 6.5 inches in twips
TABLE_COLUMN_WIDTHS = {
    "Item": [1450, 2450, 5460],  # filename, MD5, SHA-256
    "Evidence source": [2200, 4300, 2860],  # evidence source, method, limitation
    "Stage": [2400, 6960],        # forensic process model
    "Session": [1550, 1950, 2100, 3760],  # upload sessions
    "Finding": [2000, 3900, 3460],  # finding, support, confidence
    "Time (BST)": [1200, 1800, 3200, 3160],  # response evaluation
    "Time": [1200, 5000, 3160],  # consolidated timeline
}

original_tables = list(doc.tables)
for old_table in original_tables:
    rows = [[cell.text for cell in row.cells] for row in old_table.rows]
    if not rows:
        continue
    column_count = len(rows[0])
    widths = TABLE_COLUMN_WIDTHS.get(rows[0][0], [TABLE_WIDTH // column_count] * column_count).copy()
    widths[-1] += TABLE_WIDTH - sum(widths)

    new_table = doc.add_table(rows=len(rows), cols=column_count)
    new_table.style = "Table Grid"
    new_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    new_table.autofit = False

    tbl_pr = new_table._tbl.tblPr
    tbl_w = tbl_pr.find(qn("w:tblW"))
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        tbl_pr.append(tbl_w)
    tbl_w.set(qn("w:w"), str(TABLE_WIDTH))
    tbl_w.set(qn("w:type"), "dxa")
    layout = tbl_pr.find(qn("w:tblLayout"))
    if layout is None:
        layout = OxmlElement("w:tblLayout")
        tbl_pr.append(layout)
    layout.set(qn("w:type"), "fixed")

    for grid_col, width in zip(new_table._tbl.tblGrid, widths):
        grid_col.set(qn("w:w"), str(width))

    set_table_borders(new_table, color=MID, size=4)
    for row_index, row_values in enumerate(rows):
        row = new_table.rows[row_index]
        set_row_no_split(row)
        if row_index == 0:
            tr_pr = row._tr.get_or_add_trPr()
            if tr_pr.find(qn("w:tblHeader")) is None:
                tr_pr.append(OxmlElement("w:tblHeader"))

        for col_index, value in enumerate(row_values):
            cell = row.cells[col_index]
            cell.text = value
            width = widths[col_index]
            cell.width = Twips(width)
            tc_pr = cell._tc.get_or_add_tcPr()
            tc_w = tc_pr.find(qn("w:tcW"))
            if tc_w is None:
                tc_w = OxmlElement("w:tcW")
                tc_pr.append(tc_w)
            tc_w.set(qn("w:w"), str(width))
            tc_w.set(qn("w:type"), "dxa")
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            set_cell_margins(cell, top=70, start=90, bottom=70, end=90)

            if row_index == 0:
                shade(cell, NAVY)
            elif row_index % 2 == 0:
                shade(cell, "F4F7FA")

            for paragraph in cell.paragraphs:
                paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
                paragraph.paragraph_format.line_spacing = 1.0
                paragraph.paragraph_format.space_before = Pt(0)
                paragraph.paragraph_format.space_after = Pt(2)
                paragraph.paragraph_format.keep_together = True
                for run in paragraph.runs:
                    set_run(
                        run,
                        8.5,
                        bold=(row_index == 0),
                        color=(WHITE if row_index == 0 else TEXT),
                    )

    # Put the rebuilt table exactly where the Pandoc table appeared.
    old_table._tbl.addprevious(new_table._tbl)
    old_table._tbl.getparent().remove(old_table._tbl)

# Start the cover before the first content paragraph, retaining the supplied
# report template's styles and section properties.
body = doc._element.body
anchor = next(child for child in body if child.tag != qn("w:sectPr"))

def insert_paragraph(text="", align=WD_ALIGN_PARAGRAPH.LEFT, size=11,
                     bold=False, color=TEXT, before=0, after=6, italic=False):
    element = OxmlElement("w:p")
    anchor.addprevious(element)
    paragraph = Paragraph(element, doc._body)
    paragraph.alignment = align
    paragraph.paragraph_format.space_before = Pt(before)
    paragraph.paragraph_format.space_after = Pt(after)
    paragraph.paragraph_format.line_spacing = 1.0
    if text:
        run = paragraph.add_run(text)
        set_run(run, size, bold=bold, color=color, italic=italic)
    return paragraph

# Use the University of Hull logo and the same clean hierarchy as the supplied cover reference.
repo_root = Path(__file__).resolve().parents[2]
logo_svg = repo_root / "assets" / "university_hull_logo.svg"
logo_png = Path(doc_path).resolve().parent / "university_hull_logo.png"
if not logo_svg.is_file():
    raise FileNotFoundError(f"University of Hull logo asset not found: {logo_svg}")

svg_text = logo_svg.read_text(encoding="utf-8")
svg_text = re.sub(r"<svg\b", '<svg fill="#102B57"', svg_text, count=1)
temporary_svg = logo_png.with_suffix(".navy.svg")
temporary_svg.write_text(svg_text, encoding="utf-8")
if shutil.which("rsvg-convert"):
    render_logo = ["rsvg-convert", "--format", "png", "--width", "1200", "--output", str(logo_png), str(temporary_svg)]
else:
    render_logo = ["inkscape", str(temporary_svg), "--export-width=1200", f"--export-filename={logo_png}"]
try:
    subprocess.run(render_logo, check=True)
finally:
    temporary_svg.unlink(missing_ok=True)

logo_paragraph = insert_paragraph(
    align=WD_ALIGN_PARAGRAPH.CENTER, before=12, after=24
)
logo_paragraph.add_run().add_picture(str(logo_png), width=Inches(2.75))

rule = insert_paragraph(after=25)
add_bottom_rule(rule, NAVY, 8)

insert_paragraph(
    "CYBERCRIME AND DIGITAL FORENSICS",
    align=WD_ALIGN_PARAGRAPH.CENTER, size=10, color=BLUE, after=35
)
insert_paragraph(
    "Digital Forensics and Cybercrime\nInvestigation Portfolio",
    align=WD_ALIGN_PARAGRAPH.CENTER, size=22, bold=True, color=NAVY, after=12
)
insert_paragraph(
    "St Mary’s Renewables Ltd. case study",
    align=WD_ALIGN_PARAGRAPH.CENTER, size=11, color=BLUE, after=16
)
insert_paragraph(
    "________________________",
    align=WD_ALIGN_PARAGRAPH.CENTER, size=10, color=TEAL, after=0
)
insert_paragraph("", after=112)

details_heading = insert_paragraph(
    "SUBMISSION DETAILS", size=10, bold=True, color=NAVY, after=9
)
add_bottom_rule(details_heading, MID, 4)

details = [
    ("Assessment", "Digital Forensics Portfolio"),
    ("Module", "CPS6004 · Cybercrime and Digital Forensics"),
    ("Case ID", "SMR-FOR26-0917"),
    ("Lecturer", "Harshil Joshi"),
    ("Student name", "Wahid Tausif Islam"),
]
# Use tab-aligned paragraphs instead of a bordered table, matching the reference layout.
for label, value in details:
    detail = insert_paragraph(align=WD_ALIGN_PARAGRAPH.LEFT, after=0)
    detail.paragraph_format.space_before = Pt(8)
    detail.paragraph_format.space_after = Pt(8)
    detail.paragraph_format.tab_stops.add_tab_stop(Inches(1.75))
    label_run = detail.add_run(label)
    set_run(label_run, 10, color=BLUE)
    value_run = detail.add_run("\t" + value)
    set_run(value_run, 10, color=TEXT)

page_break = insert_paragraph(after=0)
page_break.add_run().add_break(WD_BREAK.PAGE)

# Pandoc's native tables are retained without rewriting cell runs. This keeps
# table text visible in both Word and LibreOffice PDF output.
# Keep appendix and reference sections on clean new pages.
for paragraph in doc.paragraphs:
    label = paragraph.text.strip().lower()
    if label == "appendices":
        paragraph.paragraph_format.page_break_before = True

# Keep the cover logo at its original size. Enlarge every evidence image to
# the report text width while preserving its original aspect ratio.
for index, shape in enumerate(doc.inline_shapes):
    if index == 0:
        continue
    original_width = int(shape.width)
    original_height = int(shape.height)
    target_width = Inches(6.1)
    target_height = int(original_height * target_width / original_width)
    shape.width = target_width
    shape.height = target_height

doc.core_properties.title = "Digital Forensics and Cybercrime Investigation Portfolio"
doc.core_properties.subject = "CPS6004 — St Mary's Renewables Ltd. case study"
doc.save(doc_path)
print(f"Formatted {doc_path}; main report word count: {word_count}")
