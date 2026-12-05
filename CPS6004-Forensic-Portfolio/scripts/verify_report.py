#!/usr/bin/env python3
"""Submission QA for content, screenshot placement and rendered PDF pagination."""
import re
import subprocess
import sys
from pathlib import Path
from zipfile import ZipFile

from docx import Document
from PIL import Image

report_dir = Path(sys.argv[1]).resolve()
md_path = report_dir / "CPS6004_Forensic_Portfolio_Final.md"
docx_path = report_dir / "CPS6004_Forensic_Portfolio_Final.docx"
pdf_path = report_dir / "CPS6004_Forensic_Portfolio_Final.pdf"
root = report_dir.parent
screens = root / "screenshots"

errors = []
for path in (md_path, docx_path, pdf_path):
    if not path.is_file() or path.stat().st_size == 0:
        errors.append(f"Missing or empty final report file: {path.name}")
if errors:
    raise SystemExit("\n".join(errors))

markdown = md_path.read_text(encoding="utf-8")
main = markdown.split("## References", 1)[0]
main = re.sub(r"~~~[\s\S]*?~~~", "", main)
word_count = len(re.findall(r"\b[\w’'-]+\b", main))
print(f"Main report word count: {word_count}/3000")
if word_count > 3000:
    errors.append(f"Main report exceeds 3,000 words: {word_count}")

required_headings = [
    "Executive Summary",
    "2. Evidence Handling and Integrity (Task 1)",
    "1. Case Review and Investigation Plan (Task 2)",
    "4. Forensic Analysis and Correlation (Task 3)",
    "6. Incident Response Evaluation (Task 4)",
    "7. Conclusion, Recommendations and Reflection (Task 5)",
    "3. Methodology and Tools",
    "5. Consolidated Timeline (BST)",
    "Appendix C. Screenshot register",
    "Appendix D. Forensic Timeline Master Reference",
    "Appendix E. Analyst Summary Sheet",
    "References",
]
for heading in required_headings:
    if heading not in markdown:
        errors.append(f"Missing Markdown section: {heading}")

required_screenshots = {
    "HashMyFiles_Task1_hash_verification_report.png": "Figure 1.",
    "HashVerification_terminal_report.png": "Figure 2.",
    "Thunderbird_phishing_email_report.png": "Figure 3.",
    "Thunderbird_message_source_report.png": "Figure 4.",
    "Wireshark_C2_beacon_filter_report.png": "Figure 5.",
    "Wireshark_upload_endpoint_filter_report.png": "Figure 6.",
    "Wireshark_upload_stream_8_report.png": "Figure 7.",
    "TShark_tcp_conversations_report.png": "Figure 8.",
    "Volatility3_memory_analysis_report.png": "Figure 9.",
    "Autopsy_case_open_in_gui.png": "Figure 10.",
    "Autopsy_file_types_view.png": "Figure 11.",
    "Autopsy_deleted_files_view.png": "Figure 12.",
    "SleuthKit_file_listing_report.png": "Figure 13.",
    "SleuthKit_deleted_entries_report.png": "Figure 14.",
}
for name, caption in required_screenshots.items():
    path = screens / name
    if not path.is_file() or path.stat().st_size < 1000:
        errors.append(f"Missing or empty genuine screenshot: {name}")
    if name not in main:
        errors.append(f"Screenshot is not placed in the main report source: {name}")
    if caption not in main:
        errors.append(f"Missing in-context figure caption: {caption}")

# Verify the two Autopsy screenshots show populated result tables, not parent rows.
autopsy_checks = {
    "Autopsy_file_types_view.png": (r"Tender.Clarification.Viewer", r"Tender.2026.09.17"),
    "Autopsy_deleted_files_view.png": (r"YNC", r"TelemetrySync"),
}
for name, patterns in autopsy_checks.items():
    path = screens / name
    if not path.is_file():
        continue
    try:
        with Image.open(path) as image:
            width, height = image.size
        print(f"Autopsy screenshot dimensions — {name}: {width}x{height}")
        if width < 1200 or height < 800:
            errors.append(f"Autopsy screenshot is cropped or undersized: {name} ({width}x{height})")
        ocr = subprocess.check_output(
            ["tesseract", str(path), "stdout", "--psm", "11"],
            text=True, errors="replace"
        )
        for pattern in patterns:
            if not re.search(pattern, ocr, re.I):
                errors.append(f"Autopsy screenshot {name} is missing the OCR result {pattern!r}.")
    except (OSError, subprocess.CalledProcessError) as exc:
        errors.append(f"Could not inspect Autopsy screenshot {name}: {exc}")

pdf_text = subprocess.check_output(
    ["pdftotext", "-layout", str(pdf_path), "-"], text=True, errors="replace"
)
pages_text = pdf_text.split("\f")
appendix_page_index = next(
    (
        i for i, page in enumerate(pages_text)
        if "Appendix A. Selected forensic outputs" in page
    ),
    None,
)
if appendix_page_index is None:
    errors.append("Could not locate the start of appendices in the rendered PDF.")
    appendix_page_index = len(pages_text)

main_pdf_text = "\f".join(pages_text[:appendix_page_index])
for caption in required_screenshots.values():
    if caption not in main_pdf_text:
        errors.append(f"Rendered PDF is missing main-body figure caption: {caption}")

if "sender.X" in pdf_text:
    errors.append("Known stray-character typo remains in PDF text: sender.X")
for bad in ("[Insert", "TODO", "TBD"):
    if bad.lower() in main.lower():
        errors.append(f"Unresolved placeholder in main report: {bad}")

# Verify the screenshots are embedded before the appendices, not merely
# collected together at the end of the PDF.
image_listing = subprocess.check_output(
    ["pdfimages", "-list", str(pdf_path)], text=True, errors="replace"
)
image_pages = []
for line in image_listing.splitlines():
    match = re.match(r"^\s*(\d+)\s+\d+\s+(image|smask)\s+", line)
    if match and match.group(2) == "image":
        image_pages.append(int(match.group(1)))
main_screenshot_pages = [p for p in image_pages if 2 <= p < appendix_page_index + 1]
print(f"Embedded image pages before appendices: {main_screenshot_pages}")
if len(main_screenshot_pages) < 14:
    errors.append(
        f"Expected at least fourteen genuine screenshots in the main report; found {len(main_screenshot_pages)}."
    )

# Catch blank/orphan pages in the main report. A page with a genuine screenshot
# is allowed to contain less extracted text because the image carries evidence.
image_page_set = set(main_screenshot_pages)
for page_number, page in enumerate(pages_text[1:appendix_page_index], start=2):
    cleaned = re.sub(r"CPS6004.*?PORTFOLIO|Page \d+", "", page, flags=re.I | re.S)
    if len(cleaned.strip()) < 100 and page_number not in image_page_set:
        errors.append(f"Main-report page {page_number} is blank or contains only an orphan fragment.")

with ZipFile(docx_path) as package:
    media = [package.read(name) for name in package.namelist() if name.startswith("word/media/")]
    for name in required_screenshots:
        if name.startswith("Autopsy_") and (screens / name).read_bytes() not in media:
            errors.append(f"Word report does not embed the original Autopsy capture: {name}")

doc = Document(docx_path)
nonempty_tables = [
    table for table in doc.tables
    if any(cell.text.strip() for row in table.rows for cell in row.cells)
]
print(f"Word document tables with content: {len(nonempty_tables)}")
if len(doc.inline_shapes) < 14:
    errors.append(f"Expected fourteen embedded forensic screenshots in Word; found {len(doc.inline_shapes)} inline images.")
if len(nonempty_tables) < 5:
    errors.append(f"Expected at least five populated Word tables; found {len(nonempty_tables)}")

info = subprocess.check_output(["pdfinfo", str(pdf_path)], text=True, errors="replace")
pages_match = re.search(r"^Pages:\s+(\d+)", info, re.M)
if not pages_match:
    errors.append("Could not read PDF page count.")
else:
    page_count = int(pages_match.group(1))
    print(f"PDF pages: {page_count}")
    if page_count < 10:
        errors.append(f"PDF unexpectedly short: {page_count} pages")
    if page_count > 25:
        errors.append(f"PDF is excessively long ({page_count} pages); review raw appendix material.")

if errors:
    print("REPORT QA FAILED:")
    for error in errors:
        print(f"- {error}")
    raise SystemExit(1)

print("REPORT QA PASSED: content, in-context screenshots, page flow, tables and PDF text verified.")
