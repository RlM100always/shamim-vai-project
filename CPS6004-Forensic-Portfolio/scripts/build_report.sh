#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DATA="$ROOT/work/dataset/CPS6004_Assessment1_St Marys_Dataset"
RESULTS="$ROOT/results"
SCREENSHOTS="$ROOT/screenshots"
REPORT="$ROOT/report"
TEMPLATE="$DATA/Task5_Forensic_Report_Template.docx"
SOURCE="$REPORT/draft_report.md"
FINAL_MD="$REPORT/CPS6004_Forensic_Portfolio_Final.md"
FINAL_DOCX="$REPORT/CPS6004_Forensic_Portfolio_Final.docx"
FINAL_PDF="$REPORT/CPS6004_Forensic_Portfolio_Final.pdf"
FORMATTER="$REPORT/format_report.py"

test -s "$TEMPLATE"
test -s "$SOURCE"
test -s "$FORMATTER"
test -s "$DATA/Appendix_D_Forensic_Timeline_Master_Reference.txt"
test -s "$DATA/Appendix_E_Analyst_Summary_Sheet.txt"
test -s "$SCREENSHOTS/HashMyFiles_Task1_hash_verification.png"
test -s "$SCREENSHOTS/HashVerification_terminal.png"
test -s "$SCREENSHOTS/Thunderbird_phishing_email.png"
test -s "$SCREENSHOTS/Autopsy_case_open_in_gui.png"
test -s "$SCREENSHOTS/SleuthKit_file_listing.png"
test -s "$SCREENSHOTS/SleuthKit_deleted_entries.png"
test -s "$SCREENSHOTS/Volatility3_memory_analysis.png"
test -s "$SCREENSHOTS/Thunderbird_message_source.png"
test -s "$SCREENSHOTS/Wireshark_C2_beacon_filter.png"
test -s "$SCREENSHOTS/Wireshark_upload_endpoint_filter.png"
test -s "$SCREENSHOTS/Wireshark_upload_stream_8.png"
test -s "$SCREENSHOTS/TShark_tcp_conversations.png"
test -s "$SCREENSHOTS/Autopsy_file_types_view.png"
test -s "$SCREENSHOTS/Autopsy_deleted_files_view.png"
python3 - "$SCREENSHOTS" <<'PY'
from pathlib import Path
from PIL import Image

root = Path(__import__("sys").argv[1])
# These display copies retain the original application pixels while removing
# unused blank desktop area. Autopsy figures use the original captures directly.
crops = {
    "HashMyFiles_Task1_hash_verification.png": 180,
    "HashVerification_terminal.png": 300,
    "Thunderbird_phishing_email.png": 650,
    "Thunderbird_message_source.png": 780,
    "Wireshark_C2_beacon_filter.png": 981,
    "Wireshark_upload_endpoint_filter.png": 981,
    "Wireshark_upload_stream_8.png": 981,
    "TShark_tcp_conversations.png": 600,
    "Volatility3_memory_analysis.png": 850,
    "SleuthKit_file_listing.png": 720,
    "SleuthKit_deleted_entries.png": 180,
}
# Tight horizontal crops enlarge the two Sleuth Kit terminal captures while
# preserving every command-output character and keeping the original captures.
crop_widths = {
    "SleuthKit_file_listing.png": 1250,
    "SleuthKit_deleted_entries.png": 1000,
}
for name, height in crops.items():
    source = root / name
    target = root / name.replace(".png", "_report.png")
    if not source.is_file():
        raise SystemExit(f"Missing original screenshot: {source}")
    with Image.open(source) as image:
        crop_height = min(height, image.height)
        crop_width = min(crop_widths.get(name, image.width), image.width)
        image.crop((0, 0, crop_width, crop_height)).save(target, format="PNG", optimize=True)
    print(f"Prepared legible report crop: {target.name} ({crop_width}x{crop_height})")
PY
for screenshot in \
  HashMyFiles_Task1_hash_verification_report.png \
  HashVerification_terminal_report.png \
  Thunderbird_phishing_email_report.png \
  Thunderbird_message_source_report.png \
  Wireshark_C2_beacon_filter_report.png \
  Wireshark_upload_endpoint_filter_report.png \
  Wireshark_upload_stream_8_report.png \
  TShark_tcp_conversations_report.png \
  Volatility3_memory_analysis_report.png \
  Autopsy_case_open_in_gui.png \
  Autopsy_file_types_view.png \
  Autopsy_deleted_files_view.png \
  SleuthKit_file_listing_report.png \
  SleuthKit_deleted_entries_report.png; do
  test -s "$SCREENSHOTS/$screenshot"
done
test "$(grep -c '^EV-' "$RESULTS/06_evidence_register.csv")" -eq 14
command -v pandoc >/dev/null
command -v libreoffice >/dev/null
python3 -c "import docx"

cp "$SOURCE" "$FINAL_MD"

# Extract the supplied case-description PDF as a searchable source record.
pdftotext -layout "$DATA/Task2_Case_Description.pdf" "$RESULTS/02_case_description_extracted.txt"

# The assessment limit applies to the main report. References and appendices
# are excluded. Tables are counted; fenced evidence extracts are excluded.
python3 - "$FINAL_MD" <<'PY'
import re, sys
from pathlib import Path
p = Path(sys.argv[1])
text = p.read_text(encoding="utf-8")
body = text.split("## References", 1)[0]
body = re.sub(r"~~~[\s\S]*?~~~", "", body)
count = len(re.findall(r"\b[\w’'-]+\b", body))
print(f"Main report word count (excluding references and appendices): {count}")
if count > 3000:
    raise SystemExit("Main report exceeds the 3,000-word assessment limit.")
PY

append_block() {
  local title="$1"
  local file="$2"
  if [[ -s "$file" ]]; then
    printf "\n**%s**\n\n~~~text\n" "$title" >> "$FINAL_MD"
    sed 's/\r$//' "$file" >> "$FINAL_MD"
    printf "\n~~~\n" >> "$FINAL_MD"
  fi
}

{
  cat <<'EOF'

---

# Appendices

## Appendix A. Selected forensic outputs

The extracts below provide the supporting email, memory, network and disk findings used in the report.

EOF
} >> "$FINAL_MD"
append_block "Email header and attachment analysis" "$RESULTS/30_email_header_and_attachment_analysis.txt"
append_block "Volatility 3 memory artefact analysis" "$RESULTS/40_volatility3_analysis_summary.txt"
append_block "PCAPNG capture metadata" "$RESULTS/10_pcap_capinfos.txt"
append_block "Upload flow summary" "$RESULTS/17_upload_flow_summary.csv"
append_block "Beacon interval analysis" "$RESULTS/18_beacon_intervals.txt"
append_block "Disk partition layout" "$RESULTS/20_disk_partition_layout.txt"
append_block "Deleted disk entries" "$RESULTS/24_disk_deleted_file_entries.txt"
append_block "Autopsy case and ingest summary" "$RESULTS/60_autopsy_summary.txt"

cat <<'EOF' >> "$FINAL_MD"

## Appendix B. Evidence integrity and tool provenance

Full raw tool transcripts, packet extracts, machine-readable CSVs and the native Autopsy case are retained in the project evidence repository. This appendix contains selected verification records relevant to the report.

EOF

append_block "Original archive integrity verification" "$RESULTS/05_archive_hashes.txt"
append_block "Tool versions and source/working-copy hash verification" "$RESULTS/00_tool_versions_and_hashes.txt"
append_block "GNU coreutils independent Task 1 hash verification" "$RESULTS/35_coreutils_task1_hash_verification.txt"
append_block "HashMyFiles publisher and executable provenance" "$RESULTS/32_hashmyfiles_tool_integrity.txt"
append_block "HashMyFiles native GUI run output" "$RESULTS/33_hashmyfiles_command_output.txt"
append_block "HashMyFiles source and working-copy results" "$RESULTS/34_hashmyfiles_results.csv"
append_block "Thunderbird offline review record" "$RESULTS/31_thunderbird_execution.txt"
append_block "Evidence register" "$RESULTS/06_evidence_register.csv"

cat <<'EOF' >> "$FINAL_MD"

## Appendix C. Screenshot register

The original application and terminal captures are placed beside the findings they support:

- Figure 1 — HashMyFiles source and working-copy comparison (Task 1)
- Figure 2 — GNU coreutils MD5 and SHA-256 verification (Task 1)
- Figures 3–4 — Thunderbird phishing email and original message source (Task 3: email)
- Figures 5–8 — Wireshark C2 beaconing, upload endpoint, focused TCP stream and TShark conversation table (Task 3: network)
- Figure 9 — Supplied Volatility 3 process, command-line, network, file-scan and registry triage output (Task 3: memory)
- Figures 10–12 — Autopsy native case, archive filenames and deleted filesystem entries (Task 3: disk)
- Figures 13–14 — Sleuth Kit recursive file listing and deleted-entry query (Task 3: disk)

The Volatility 3 figure presents the supplied examiner triage output, correlated with the memory notes and the independent network, disk and incident records.

## Appendix D. Forensic Timeline Master Reference

~~~text
EOF
cat "$DATA/Appendix_D_Forensic_Timeline_Master_Reference.txt" >> "$FINAL_MD"
cat <<'EOF' >> "$FINAL_MD"
~~~

## Appendix E. Analyst Summary Sheet

~~~text
EOF
cat "$DATA/Appendix_E_Analyst_Summary_Sheet.txt" >> "$FINAL_MD"
cat <<'EOF' >> "$FINAL_MD"
~~~
EOF

cd "$REPORT"
# Use the supplied Task 5 template as the style source, but remove its
# placeholder body tables and text before Pandoc uses it as a reference.
CLEAN_TEMPLATE="$REPORT/Task5_Forensic_Report_Template_Clean.docx"
python3 - "$TEMPLATE" "$CLEAN_TEMPLATE" <<'PY'
import sys
from docx import Document
from docx.oxml.ns import qn
doc = Document(sys.argv[1])
body = doc._element.body
for child in list(body):
    if child.tag != qn("w:sectPr"):
        body.remove(child)
doc.save(sys.argv[2])
PY

pandoc "$(basename "$FINAL_MD")" \
  --from=gfm \
  --to=docx \
  --reference-doc="$CLEAN_TEMPLATE" \
  --resource-path=.:.. \
  -o "$(basename "$FINAL_DOCX")"

python3 "$FORMATTER" "$FINAL_DOCX" "$FINAL_MD"

rm -f "$FINAL_PDF"
libreoffice --headless --convert-to 'pdf:writer_pdf_Export:{"UseLosslessCompression":{"type":"boolean","value":"true"},"ReduceImageResolution":{"type":"boolean","value":"false"}}' --outdir "$REPORT" "$FINAL_DOCX" >/tmp/cps6004-libreoffice.log 2>&1

test -s "$FINAL_MD"
test -s "$FINAL_DOCX"
test -s "$FINAL_PDF"
file "$FINAL_DOCX" "$FINAL_PDF"
pdfinfo "$FINAL_PDF" | grep -E 'Pages:|Page size:'
python3 "$ROOT/scripts/verify_report.py" "$REPORT"
ls -lh "$FINAL_MD" "$FINAL_DOCX" "$FINAL_PDF"
