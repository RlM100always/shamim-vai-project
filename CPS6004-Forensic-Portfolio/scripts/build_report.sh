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

test -s "$TEMPLATE"
test -s "$SOURCE"
test -s "$DATA/Appendix_D_Forensic_Timeline_Master_Reference.txt"
test -s "$DATA/Appendix_E_Analyst_Summary_Sheet.txt"
command -v pandoc >/dev/null
command -v libreoffice >/dev/null

# Keep the main report, remove the draft appendix checklist, and replace the
# Mermaid source block with a readable process line for the Word/PDF version.
awk '
BEGIN { skip=0; appendices=0 }
/^## Appendices to complete$/ { appendices=1 }
/^## Evidence Appendices$/ { appendices=1 }
appendices == 1 { next }
/^~~~mermaid$/ {
  print "Identify evidence → preserve originals → verify hashes → examine working copies → correlate sources → assess confidence → report findings."
  skip=1
  next
}
skip == 1 && /^~~~$/ { skip=0; next }
skip == 1 { next }
{ print }
' "$SOURCE" > "$FINAL_MD"

# Set the Autopsy statement from the actual execution record.
if grep -q "Ingest job 0 completed" "$RESULTS/79_autopsy_solr_and_ingest_diagnostics.txt" 2>/dev/null && test -s "$SCREENSHOTS/Autopsy_case_open_in_gui.png"; then
  sed -i 's|^\*\*Status:\*\*.*|**Status:** Final report — Autopsy native case, image import, ingest and GUI capture verified.|' "$FINAL_MD"
elif grep -q "Ingest job 0 completed" "$RESULTS/79_autopsy_solr_and_ingest_diagnostics.txt" 2>/dev/null; then
  sed -i 's|^\*\*Status:\*\*.*|**Status:** Final report — Autopsy native case, image import and ingest completed; GUI screenshot unavailable and not claimed.|' "$FINAL_MD"
elif grep -q "Autopsy native case:" "$RESULTS/60_autopsy_execution.txt" 2>/dev/null; then
  sed -i 's|^\*\*Status:\*\*.*|**Status:** Final report — Autopsy case and data source were created; ingest or GUI limitations are recorded in the execution log.|' "$FINAL_MD"
else
  sed -i 's|^\*\*Status:\*\*.*|**Status:** Final report — Wireshark/TShark and Sleuth Kit analysis verified; the Autopsy startup limitation is documented in the execution record.|' "$FINAL_MD"
fi

append_file() {
  local file="$1"
  if [[ -s "$file" ]]; then
    cat "$file"
    printf "\n"
  else
    echo "[Not generated in this run: $(basename "$file")]"
  fi
}

{
  cat <<'EOF'

---

# Appendices

## Appendix A. Evidence integrity and toolchain

~~~text
EOF
  append_file "$RESULTS/00_tool_versions_and_hashes.txt"
  append_file "$RESULTS/06_evidence_register.csv"
  cat <<'EOF'
~~~

## Appendix B. Selected network, disk and Autopsy outputs

**PCAP capture metadata**

~~~text
EOF
  append_file "$RESULTS/10_pcap_capinfos.txt"
  cat <<'EOF'
~~~

**TCP conversations**

~~~text
EOF
  append_file "$RESULTS/12_pcap_tcp_conversations.txt"
  cat <<'EOF'
~~~

**Upload flow summary**

~~~text
EOF
  append_file "$RESULTS/17_upload_flow_summary.csv"
  append_file "$RESULTS/18_beacon_intervals.txt"
  cat <<'EOF'
~~~

**Disk partition and filesystem**

~~~text
EOF
  append_file "$RESULTS/20_disk_partition_layout.txt"
  append_file "$RESULTS/22_disk_filesystem_metadata.txt"
  cat <<'EOF'
~~~

**File entries**

~~~text
EOF
  append_file "$RESULTS/23_disk_all_file_entries.txt"
  append_file "$RESULTS/24_disk_deleted_file_entries.txt"
  cat <<'EOF'
~~~

**Autopsy JNI and execution record**

~~~text
EOF
  append_file "$RESULTS/59_autopsy_jni_dependencies.txt"
  append_file "$RESULTS/60_autopsy_execution.txt"
  append_file "$RESULTS/72_autopsy_list_datasources_console.txt"
  append_file "$RESULTS/73_autopsy_ingest_profile_config.txt"
  append_file "$RESULTS/74_autopsy_ingest_console.txt"
  append_file "$RESULTS/78_autopsy_case_inventory.txt"
  append_file "$RESULTS/79_autopsy_solr_and_ingest_diagnostics.txt"
  cat <<'EOF'
~~~

## Appendix C. Genuine application screenshots

EOF
  if [[ -s "$SCREENSHOTS/Wireshark_C2_beacon_filter.png" ]]; then
    echo "**Wireshark — C2 endpoint filter**"
    echo
    echo "![Wireshark C2 endpoint filter](../screenshots/Wireshark_C2_beacon_filter.png)"
    echo
  fi
  if [[ -s "$SCREENSHOTS/Wireshark_upload_endpoint_filter.png" ]]; then
    echo "**Wireshark — upload endpoint filter**"
    echo
    echo "![Wireshark upload endpoint filter](../screenshots/Wireshark_upload_endpoint_filter.png)"
    echo
  fi
  if [[ -s "$SCREENSHOTS/Autopsy_case_open_in_gui.png" ]]; then
    echo "**Autopsy — native case open in application**"
    echo
    echo "![Autopsy case open in GUI](../screenshots/Autopsy_case_open_in_gui.png)"
  else
    echo "No verified Autopsy application screenshot was produced in this run. See Appendix B for the execution record."
  fi
  cat <<'EOF'

## Appendix D. Forensic Timeline Master Reference

~~~text
EOF
  cat "$DATA/Appendix_D_Forensic_Timeline_Master_Reference.txt"
  cat <<'EOF'
~~~

## Appendix E. Analyst Summary Sheet

~~~text
EOF
  cat "$DATA/Appendix_E_Analyst_Summary_Sheet.txt"
  cat <<'EOF'
~~~
EOF
} >> "$FINAL_MD"

# Enforce the assessment limit for the main report; references and appendices
# are excluded from this count.
python3 - "$FINAL_MD" <<'PY'
import re, sys
from pathlib import Path
p = Path(sys.argv[1])
text = p.read_text(encoding="utf-8")
body = text.split("## References", 1)[0]
body = re.sub(r"~~~[\s\S]*?~~~", "", body)
count = len(re.findall(r"\b[\w'-]+\b", body))
print(f"Main report word count (excluding references and appendices): {count}")
if count > 3000:
    raise SystemExit("Main report exceeds the 3,000-word assessment limit.")
PY

cd "$REPORT"
pandoc "$(basename "$FINAL_MD")" --from=gfm --to=docx --reference-doc="$TEMPLATE" --resource-path=.:.. --toc --toc-depth=3 --metadata title="CPS6004 Forensic Investigation Portfolio" --metadata author="St Mary's Renewables Ltd. case study" -o "$(basename "$FINAL_DOCX")"
rm -f "$FINAL_PDF"
libreoffice --headless --convert-to pdf --outdir "$REPORT" "$FINAL_DOCX" >/tmp/cps6004-libreoffice.log 2>&1
test -s "$FINAL_DOCX"
test -s "$FINAL_PDF"
file "$FINAL_DOCX" "$FINAL_PDF"
ls -lh "$FINAL_MD" "$FINAL_DOCX" "$FINAL_PDF"
