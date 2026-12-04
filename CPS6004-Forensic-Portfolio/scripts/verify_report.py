#!/usr/bin/env python3
"""Submission QA checks for the CPS6004 portfolio build."""
import re
import subprocess
import sys
from pathlib import Path

from docx import Document

report_dir = Path(sys.argv[1]).resolve()
md_path = report_dir / "CPS6004_Forensic_Portfolio_Final.md"
docx_path = report_dir / "CPS6004_Forensic_Portfolio_Final.docx"
pdf_path = report_dir / "CPS6004_Forensic_Portfolio_Final.pdf"
root = report_dir.parent
screens = root / "screenshots"

errors = []
if not md_path.is_file() or not docx_path.is_file() or not pdf_path.is_file():
    raise SystemExit("Missing one or more final report files.")

markdown = md_path.read_text(encoding="utf-8")
main = markdown.split("## References", 1)[0]
main = re.sub(r"~~~[\s\S]*?~~~", "", main)
word_count = len(re.findall(r"\b[\w’'-]+\b", main))
print(f"Main report word count: {word_count}/3000")
if word_count > 3000:
    errors.append(f"Main report exceeds 3,000 words: {word_count}")

required_headings = [
    "Executive Summary",
    "Task 1 – Evidence Handling and Integrity",
    "Task 2 – Case Review and Investigation Plan",
    "Task 3 – Forensic Analysis and Correlation",
    "Task 4 – Incident Response Evaluation",
    "Task 5 – Reporting and Reflection",
    "Appendix D. Forensic Timeline Master Reference",
    "Appendix E. Analyst Summary Sheet",
    "References",
]
for heading in required_headings:
    if heading not in markdown:
        errors.append(f"Missing Markdown section: {heading}")

required_screenshots = [
    "Wireshark_C2_beacon_filter.png",
    "Wireshark_upload_endpoint_filter.png",
    "Autopsy_case_open_in_gui.png",
    "Autopsy_case_open_in_gui.png",
    "Autopsy_file_types_view.png",
    "Autopsy_deleted_files_view.png",
    "HashMyFiles_Task1_hash_verification.png",
    "Thunderbird_phishing_email.png",
    "Thunderbird_message_source.png",
]
for name in required_screenshots:
    path = screens / name
    if not path.is_file() or path.stat().st_size < 1000:
        errors.append(f"Missing or empty genuine screenshot: {name}")

pdf_text = subprocess.check_output(
    ["pdftotext", "-layout", str(pdf_path), "-"], text=True, errors="replace"
)
required_pdf_text = [
    "Executive Summary",
    "Evidence Handling and Integrity",
    "Case Review and Investigation Plan",
    "Forensic Analysis and Correlation",
    "Incident Response Evaluation",
    "Reporting and Reflection",
    "Appendix D",
    "Appendix E",
    "Task1_Evidence_Sample.txt",
    "VS-7781",
    "VS-7782",
    "TelemetrySync",
    "48,649,688",
    "HashMyFiles",
    "Thunderbird",
]
for phrase in required_pdf_text:
    if phrase not in pdf_text:
        errors.append(f"PDF text missing expected content: {phrase}")

for bad in ("[Insert", "TODO", "TBD", "PLACEHOLDER"):
    if bad.lower() in main.lower():
        errors.append(f"Unresolved placeholder in main report: {bad}")
if "sender.X" in pdf_text:
    errors.append("Known stray-character typo remains in PDF text: sender.X")

doc = Document(docx_path)
nonempty_tables = [
    table for table in doc.tables
    if any(cell.text.strip() for row in table.rows for cell in row.cells)
]
print(f"Word document tables with content: {len(nonempty_tables)}")
if len(nonempty_tables) < 5:
    errors.append(f"Expected at least five populated tables; found {len(nonempty_tables)}")

info = subprocess.check_output(["pdfinfo", str(pdf_path)], text=True, errors="replace")
pages_match = re.search(r"^Pages:\s+(\d+)", info, re.M)
if not pages_match:
    errors.append("Could not read PDF page count.")
else:
    pages = int(pages_match.group(1))
    print(f"PDF pages: {pages}")
    if pages < 10:
        errors.append(f"PDF unexpectedly short: {pages} pages")

images = subprocess.check_output(
    ["pdfimages", "-list", str(pdf_path)], text=True, errors="replace"
)
image_rows = [
    line for line in images.splitlines()
    if re.match(r"^\s*\d+\s+\d+\s+\w+", line)
]
print(f"Embedded PDF images: {len(image_rows)}")
if len(image_rows) < 7:
    errors.append(f"Expected at least seven embedded images/screenshots; found {len(image_rows)}")

if errors:
    print("REPORT QA FAILED:")
    for error in errors:
        print(f"- {error}")
    raise SystemExit(1)

print("REPORT QA PASSED: sections, word count, tables, screenshots and PDF text verified.")
