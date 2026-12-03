#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DATA="$ROOT/work/dataset/CPS6004_Assessment1_St Marys_Dataset"
RESULTS="$ROOT/results"
mkdir -p "$RESULTS" "$ROOT/screenshots"
PCAP="$DATA/Task3_Network_Capture.pcapng"
IMAGE="$DATA/Task3_Workstation_Image.dd"
TASK1="$DATA/Task1_Evidence_Sample.txt"
test -f "$PCAP"
test -f "$IMAGE"
test -f "$TASK1"

{
  echo "CPS6004 Linux forensic execution"
  date -u --iso-8601=seconds
  echo
  wireshark --version | head -n 2
  tshark --version | head -n 2
  mmls -V
  fls -V
  fsstat -V
  echo
  echo "Dataset source hashes:"
  (cd "$DATA" && sha256sum -c Supplementary_Evidence_SHA256.txt)
  echo
  echo "Task 1 evidence hashes:"
  md5sum "$TASK1"
  sha256sum "$TASK1"
  cp "$TASK1" "$ROOT/work/Task1_Evidence_Sample_working_copy.txt"
  echo "Working-copy verification:"
  md5sum "$ROOT/work/Task1_Evidence_Sample_working_copy.txt"
  sha256sum "$ROOT/work/Task1_Evidence_Sample_working_copy.txt"
} | tee "$RESULTS/00_tool_versions_and_hashes.txt"

capinfos "$PCAP" > "$RESULTS/10_pcap_capinfos.txt"
tshark -r "$PCAP" -q -z io,phs > "$RESULTS/11_pcap_protocol_hierarchy.txt"
tshark -r "$PCAP" -q -z conv,tcp > "$RESULTS/12_pcap_tcp_conversations.txt"
tshark -r "$PCAP" -Y 'ip.addr == 203.0.113.44' -T fields \
  -e frame.number -e frame.time_epoch -e ip.src -e ip.dst -e tcp.srcport -e tcp.dstport -e tcp.stream -e tcp.len \
  > "$RESULTS/13_c2_endpoint_packets.tsv"
tshark -r "$PCAP" -Y 'ip.addr == 192.0.2.145' -T fields \
  -e frame.number -e frame.time_epoch -e ip.src -e ip.dst -e tcp.srcport -e tcp.dstport -e tcp.stream -e tcp.len \
  > "$RESULTS/14_upload_endpoint_packets.tsv"
tshark -r "$PCAP" -Y 'dns' -T fields -e frame.time_epoch -e ip.src -e dns.qry.name -e dns.a \
  > "$RESULTS/15_dns_queries.tsv"
tshark -r "$PCAP" -Y 'tls.handshake.type == 1' -T fields \
  -e frame.time_epoch -e ip.src -e ip.dst -e tls.handshake.extensions_server_name \
  > "$RESULTS/16_tls_client_hellos.tsv"

mmls "$IMAGE" | tee "$RESULTS/20_disk_partition_layout.txt"
OFFSET="$(awk '/FAT16/ {print $3; exit}' "$RESULTS/20_disk_partition_layout.txt")"
if [[ -z "$OFFSET" ]]; then
  echo "Could not identify the FAT16 partition start sector from mmls output" >&2
  exit 4
fi
echo "$OFFSET" > "$RESULTS/21_disk_partition_offset_sectors.txt"
fsstat -o "$OFFSET" "$IMAGE" | tee "$RESULTS/22_disk_filesystem_metadata.txt"
fls -r -p -o "$OFFSET" "$IMAGE" | tee "$RESULTS/23_disk_all_file_entries.txt"
fls -r -p -d -o "$OFFSET" "$IMAGE" | tee "$RESULTS/24_disk_deleted_file_entries.txt"
mkdir -p "$RESULTS/recovered_files"
tsk_recover -e -o "$OFFSET" "$IMAGE" "$RESULTS/recovered_files" > "$RESULTS/25_tsk_recover.log" 2>&1 || {
  echo "tsk_recover returned a non-zero status; see 25_tsk_recover.log" | tee -a "$RESULTS/25_tsk_recover.log"
}
find "$RESULTS/recovered_files" -type f -printf '%P\t%s bytes\n' | sort > "$RESULTS/26_recovered_file_inventory.tsv"

python3 - "$DATA/Task3_Phish_Alert.eml" "$RESULTS/30_email_header_and_attachment_analysis.txt" <<'PY'
import sys, hashlib
from email import policy
from email.parser import BytesParser
from pathlib import Path
msg_path, out_path = map(Path, sys.argv[1:])
msg = BytesParser(policy=policy.default).parsebytes(msg_path.read_bytes())
lines = []
for name in ("From", "Sender", "Return-Path", "Reply-To", "To", "Subject", "Date", "Message-ID", "Authentication-Results"):
    for value in msg.get_all(name, []):
        lines.append(f"{name}: {value}")
lines.append("")
for part in msg.walk():
    if part.is_attachment() or part.get_filename():
        payload = part.get_payload(decode=True) or b""
        lines.extend([
            f"Attachment: {part.get_filename()}",
            f"Content-Type: {part.get_content_type()}",
            f"Decoded bytes: {len(payload)}",
            f"SHA256: {hashlib.sha256(payload).hexdigest()}",
            ""
        ])
out_path.write_text("\n".join(lines), encoding="utf-8")
PY

cp "$DATA/Task3_Volatility3_Triage_Output.txt" "$RESULTS/40_supplied_volatility3_triage_export.txt"
cp "$DATA/Task3_MemoryDump_Notes.txt" "$RESULTS/41_memory_dump_notes.txt"
cp "$DATA/Appendix_D_Forensic_Timeline_Master_Reference.txt" "$RESULTS/50_appendix_d_timeline_source.txt"
cp "$DATA/Appendix_E_Analyst_Summary_Sheet.txt" "$RESULTS/51_appendix_e_analyst_summary_source.txt"
echo "Core Linux tool analysis completed."
