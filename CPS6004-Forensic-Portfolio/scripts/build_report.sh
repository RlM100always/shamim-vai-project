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
test -s "$SCREENSHOTS/Thunderbird_phishing_email.png"
test -s "$SCREENSHOTS/Autopsy_case_open_in_gui.png"
test -s "$SCREENSHOTS/Autopsy_file_types_view.png"
test -s "$SCREENSHOTS/Autopsy_deleted_files_view.png"
test -s "$SCREENSHOTS/Thunderbird_message_source.png"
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
    cat "$file" >> "$FINAL_MD"
    printf "\n~~~\n" >> "$FINAL_MD"
  fi
}

{
  cat <<'EOF'

---

# Appendices

## Appendix A. Evidence integrity and toolchain

EOF
} >> "$FINAL_MD"

append_block "Archive MD5/SHA-256 verification" "$RESULTS/05_archive_hashes.txt"
append_block "Tool versions, source hashes and working-copy verification" "$RESULTS/00_tool_versions_and_hashes.txt"
append_block "HashMyFiles publisher, binary integrity and native Windows execution" "$RESULTS/32_hashmyfiles_tool_integrity.txt"
append_block "HashMyFiles GUI engine output" "$RESULTS/33_hashmyfiles_command_output.txt"
append_block "HashMyFiles source and working-copy CSV" "$RESULTS/34_hashmyfiles_results.csv"
append_block "Thunderbird offline EML review" "$RESULTS/31_thunderbird_execution.txt"
append_block "Evidence register" "$RESULTS/06_evidence_register.csv"

cat <<'EOF' >> "$FINAL_MD"

## Appendix B. Selected forensic outputs

EOF
append_block "Email header and attachment analysis" "$RESULTS/30_email_header_and_attachment_analysis.txt"
append_block "Supplied Volatility 3 triage export" "$RESULTS/40_supplied_volatility3_triage_export.txt"
append_block "Memory examiner notes" "$RESULTS/41_memory_dump_notes.txt"
append_block "PCAP capture metadata" "$RESULTS/10_pcap_capinfos.txt"
append_block "Protocol hierarchy" "$RESULTS/11_pcap_protocol_hierarchy.txt"
append_block "TCP conversations" "$RESULTS/12_pcap_tcp_conversations.txt"
append_block "Upload flow summary" "$RESULTS/17_upload_flow_summary.csv"
append_block "Beacon interval analysis" "$RESULTS/18_beacon_intervals.txt"
append_block "Disk partition layout" "$RESULTS/20_disk_partition_layout.txt"
append_block "Disk filesystem metadata" "$RESULTS/22_disk_filesystem_metadata.txt"
append_block "Disk file entries" "$RESULTS/23_disk_all_file_entries.txt"
append_block "Deleted disk entries" "$RESULTS/24_disk_deleted_file_entries.txt"
append_block "Autopsy execution and case status" "$RESULTS/60_autopsy_execution.txt"
append_block "Autopsy data-source listing" "$RESULTS/72_autopsy_list_datasources_console.txt"
append_block "Autopsy ingest console output" "$RESULTS/74_autopsy_ingest_console.txt"
append_block "Autopsy case inventory" "$RESULTS/78_autopsy_case_inventory.txt"
append_block "Autopsy GUI startup log" "$RESULTS/75_autopsy_gui_startup.log"
append_block "Autopsy ingest and platform diagnostics" "$RESULTS/79_autopsy_solr_and_ingest_diagnostics.txt"

cat <<'EOF' >> "$FINAL_MD"

## Appendix C. Genuine application screenshots

**Wireshark 4.2.2 — C2 endpoint filter**

![Wireshark C2 endpoint filter](../screenshots/Wireshark_C2_beacon_filter.png)

**Wireshark 4.2.2 — upload destination filter**

![Wireshark upload endpoint filter](../screenshots/Wireshark_upload_endpoint_filter.png)

**Autopsy 4.23.1 — native case open with the workstation image registered as a data source**

![Autopsy case open in GUI](../screenshots/Autopsy_case_open_in_gui.png)

**HashMyFiles 2.52 — source and working-copy MD5/SHA-256 verification**

![HashMyFiles Task 1 hash verification](../screenshots/HashMyFiles_Task1_hash_verification.png)

**Thunderbird — original phishing EML opened offline**

![Thunderbird phishing email review](../screenshots/Thunderbird_phishing_email.png)

**Thunderbird — original message source and headers**

![Thunderbird message source](../screenshots/Thunderbird_message_source.png)

**Autopsy 4.23.1 — File Types view**

![Autopsy File Types view](../screenshots/Autopsy_file_types_view.png)

**Autopsy 4.23.1 — Deleted Files view**

![Autopsy Deleted Files view](../screenshots/Autopsy_deleted_files_view.png)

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
  --metadata title="Digital Forensics and Cybercrime Investigation Portfolio" \
  --metadata author="Student submission" \
  -o "$(basename "$FINAL_DOCX")"

python3 "$FORMATTER" "$FINAL_DOCX" "$FINAL_MD"

rm -f "$FINAL_PDF"
libreoffice --headless --convert-to pdf --outdir "$REPORT" "$FINAL_DOCX" >/tmp/cps6004-libreoffice.log 2>&1

test -s "$FINAL_MD"
test -s "$FINAL_DOCX"
test -s "$FINAL_PDF"
file "$FINAL_DOCX" "$FINAL_PDF"
pdfinfo "$FINAL_PDF" | grep -E 'Pages:|Page size:'
python3 "$ROOT/scripts/verify_report.py" "$REPORT"
ls -lh "$FINAL_MD" "$FINAL_DOCX" "$FINAL_PDF"
