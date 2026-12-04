#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DATA="$ROOT/work/dataset/CPS6004_Assessment1_St Marys_Dataset"
RESULTS="$ROOT/results"
ARCHIVE="$ROOT/data/CPS6004_Assessment1_St Marys_Dataset.zip"
SUPPORT="$ROOT/data/CPS6004_Evidence_Support_Pack.zip"
mkdir -p "$RESULTS" "$ROOT/screenshots"
cp "$DATA/Task4_Incident_Log_St Marys.txt" "$RESULTS/43_incident_log_source.txt"
cp "$DATA/Task3_Network_Log.txt" "$RESULTS/42_network_log_source.txt"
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
  echo "Original archive hashes:"
  if [[ -f "$ARCHIVE" ]]; then
    stat -c '%n %s bytes' "$ARCHIVE"
    md5sum "$ARCHIVE"
    sha256sum "$ARCHIVE"
  fi
  if [[ -f "$SUPPORT" ]]; then
    stat -c '%n %s bytes' "$SUPPORT"
    md5sum "$SUPPORT"
    sha256sum "$SUPPORT"
  fi
  echo
  echo "Dataset source hashes:"
  (cd "$DATA" && sha256sum -c Supplementary_Evidence_SHA256.txt)
  echo
  echo "Full extracted dataset SHA256 manifest:"
  find "$DATA" -type f -print0 | sort -z | xargs -0 sha256sum
  echo
  echo "Network capture and disk image hashes:"
  md5sum "$PCAP" "$IMAGE"
  sha256sum "$PCAP" "$IMAGE"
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
tshark -r "$PCAP" -Y 'ip.dst == 192.0.2.145 && tcp.len > 0' -T fields \
  -e tcp.stream -e frame.time_epoch -e ip.src -e ip.dst -e tcp.len \
  > "$RESULTS/17_upload_tcp_payloads.tsv"
tshark -r "$PCAP" -Y 'ip.dst == 203.0.113.44 && tcp.flags.syn == 1 && tcp.flags.ack == 0' -T fields \
  -e tcp.stream -e frame.time_epoch -e ip.src -e ip.dst \
  > "$RESULTS/18_c2_syn_starts.tsv"
python3 - "$RESULTS/17_upload_tcp_payloads.tsv" "$RESULTS/17_upload_flow_summary.csv" "$RESULTS/18_c2_syn_starts.tsv" "$RESULTS/18_beacon_intervals.txt" <<'PY'
import csv, sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
payload_path, flow_path, syn_path, beacon_path = map(Path, sys.argv[1:])
flows = defaultdict(lambda: {"first": None, "last": None, "bytes": 0, "packets": 0, "src": "", "dst": ""})
for line in payload_path.read_text().splitlines():
    fields = line.split("\t")
    if len(fields) < 5 or not fields[0]:
        continue
    stream, epoch, src, dst, length = fields[:5]
    f = flows[stream]
    t = float(epoch)
    f["first"] = t if f["first"] is None else min(f["first"], t)
    f["last"] = t if f["last"] is None else max(f["last"], t)
    f["bytes"] += int(length or 0)
    f["packets"] += 1
    f["src"], f["dst"] = src, dst
with flow_path.open("w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["tcp_stream","source_ip","destination_ip","first_packet_utc","last_packet_utc","tcp_payload_bytes","payload_packets"])
    for stream, v in sorted(flows.items(), key=lambda x: int(x[0])):
        def fmt(x): return datetime.fromtimestamp(x, timezone.utc).isoformat()
        w.writerow([stream,v["src"],v["dst"],fmt(v["first"]),fmt(v["last"]),v["bytes"],v["packets"]])
syns = {}
for line in syn_path.read_text().splitlines():
    fields = line.split("\t")
    if len(fields) >= 4 and fields[0]:
        stream, epoch, src, dst = fields[:4]
        syns[stream] = (float(epoch), src, dst)
ordered = sorted(syns.values())
times = [x[0] for x in ordered]
intervals = [times[i]-times[i-1] for i in range(1,len(times))]
with beacon_path.open("w") as f:
    f.write(f"Unique initial TCP SYN streams to 203.0.113.44: {len(ordered)}\n")
    for i,(epoch,src,dst) in enumerate(ordered,1):
        f.write(f"{i:02d} {datetime.fromtimestamp(epoch,timezone.utc).isoformat()} {src} -> {dst}\n")
    if intervals:
        f.write(f"Intervals seconds: {', '.join(f'{x:.1f}' for x in intervals)}\n")
        f.write(f"Mean interval seconds: {sum(intervals)/len(intervals):.2f}\n")
        f.write(f"Range seconds: {min(intervals):.1f}-{max(intervals):.1f}\n")
print(f"Summarised {len(flows)} upload TCP streams and {len(ordered)} C2 SYN streams")
PY
python3 "$ROOT/scripts/build_timeline.py" "$DATA" "$RESULTS/52_consolidated_timeline.csv"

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

# Record the archive hashes from the actual repository files, not copied values.
{
  echo "CPS6004 evidence archive integrity check"
  echo "Verification time: $(date -u --iso-8601=seconds)"
  echo "Method: GNU md5sum and sha256sum before/after extraction."
  echo
  for archive in "$ARCHIVE" "$SUPPORT"; do
    if [[ -f "$archive" ]]; then
      echo "File: $(basename "$archive")"
      echo "Size: $(stat -c '%s bytes' "$archive")"
      printf "MD5: "
      md5sum "$archive" | awk '{print $1}'
      printf "SHA-256: "
      sha256sum "$archive" | awk '{print $1}'
      echo
    fi
  done
} | tee "$RESULTS/05_archive_hashes.txt"

# Build a transparent evidence register. Unavailable original acquisitions are
# listed as referenced-only and are not presented as files independently hashed.
python3 - "$ROOT" "$DATA" "$RESULTS/06_evidence_register.csv" <<'PY'
import csv, hashlib, sys
from pathlib import Path

root, data, output = map(Path, sys.argv[1:])
output.parent.mkdir(parents=True, exist_ok=True)

def digest(path, algo):
    h = hashlib.new(algo)
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

items = [
    ("EV-01", "Original assessment dataset archive", root / "data/CPS6004_Assessment1_St Marys_Dataset.zip",
     "Student-supplied archive; receipt time not stated", "Not stated in archive", "Archive retained unchanged; extracted to isolated working copy",
     "Original assessment ZIP; hash independently recomputed by this workflow"),
    ("EV-02", "Task1_Evidence_Sample.txt", data / "Task1_Evidence_Sample.txt",
     "Contained in supplied assessment archive", "Not stated in archive", "md5sum, sha256sum; HashMyFiles v2.52 GUI/CSV export on Windows runner",
     "Working-copy hashes compared with source"),
    ("EV-03", "Task2_Case_Description.pdf", data / "Task2_Case_Description.pdf",
     "Contained in supplied assessment archive", "Not stated in archive", "Read-only PDF text extraction for scope review",
     "Source case description"),
    ("EV-04", "Task3_Network_Capture.pcapng", data / "Task3_Network_Capture.pcapng",
     "Contained in supplied assessment archive", "Not stated in archive", "Wireshark/TShark read-only examination",
     "128-byte snap length; TLS payload remains encrypted"),
    ("EV-05", "Task3_Workstation_Image.dd", data / "Task3_Workstation_Image.dd",
     "Contained in supplied assessment archive", "Not stated in archive", "Sleuth Kit and Autopsy 4.23.1",
     "Reduced 32 MiB teaching image; not the full NVMe"),
    ("EV-06", "Task3_Phish_Alert.eml", data / "Task3_Phish_Alert.eml",
     "Contained in supplied assessment archive", "Not stated in archive", "Thunderbird offline review and MIME/header parsing",
     "Decoded HTML attachment separately SHA-256 hashed"),
    ("EV-07", "Task3_MemoryDump_Notes.txt", data / "Task3_MemoryDump_Notes.txt",
     "Contained in supplied assessment archive", "Not stated in archive", "Read-only review and cross-correlation",
     "Examiner notes; not a raw memory image"),
    ("EV-08", "Task3_Volatility3_Triage_Output.txt", data / "Task3_Volatility3_Triage_Output.txt",
     "Contained in supplied assessment archive", "Not stated in archive", "Review of supplied Volatility 3 examiner export",
     "Raw 8 GiB memory image is not supplied; no fresh raw-image Volatility run claimed"),
    ("EV-09", "Task4_Incident_Log_St Marys.txt", data / "Task4_Incident_Log_St Marys.txt",
     "Contained in supplied assessment archive", "Not stated in archive", "Read-only review and timeline correlation",
     "Source timestamps retained and normalised to BST in report"),
    ("EV-10", "Appendix_D_Forensic_Timeline_Master_Reference.txt", data / "Appendix_D_Forensic_Timeline_Master_Reference.txt",
     "Contained in supplied assessment archive", "Not stated in archive", "Chronology cross-check",
     "Contextual anchor source, not a complete timeline"),
    ("EV-11", "Appendix_E_Analyst_Summary_Sheet.txt", data / "Appendix_E_Analyst_Summary_Sheet.txt",
     "Contained in supplied assessment archive", "Not stated in archive", "IOC and known-good/uncertain candidate cross-check",
     "Triage support; indicators independently validated"),
    ("EV-12", "Task5_Forensic_Report_Template.docx", data / "Task5_Forensic_Report_Template.docx",
     "Contained in supplied assessment archive", "Not stated in archive", "Used as report style/template source",
     "Template body cleaned before report generation; styles retained"),
    ("EV-13", "Supplementary evidence support pack archive", root / "data/CPS6004_Evidence_Support_Pack.zip",
     "Student-supplied reference archive", "Not stated in archive", "Archive hash only; reference material cross-checked",
     "Parser illustrations are not labelled as application screenshots"),
]
fields = ["Evidence ID","Item","Availability","Size bytes","MD5","SHA-256","Source/Origin",
          "Collection/receipt record","Collector/handler","Examination method","Working/storage path","Notes"]
rows = []
for eid, name, path, collection, collector, method, notes in items:
    if path.is_file():
        rows.append({
            "Evidence ID": eid, "Item": name, "Availability": "Available in supplied archive/repository",
            "Size bytes": path.stat().st_size, "MD5": digest(path,"md5"), "SHA-256": digest(path,"sha256"),
            "Source/Origin": str(path.relative_to(root)), "Collection/receipt record": collection,
            "Collector/handler": collector, "Examination method": method,
            "Working/storage path": str(path.relative_to(root)), "Notes": notes
        })
    else:
        rows.append({
            "Evidence ID": eid, "Item": name, "Availability": "Not supplied in repository",
            "Size bytes": "Not available", "MD5": "Not available", "SHA-256": "Not available",
            "Source/Origin": "Referenced by assessment records only", "Collection/receipt record": "Not independently verified",
            "Collector/handler": "Not available", "Examination method": "Not examined as a file",
            "Working/storage path": "Not supplied", "Notes": "Missing item; no hash or acquisition claim is invented"
        })

rows.extend([
    {
      "Evidence ID":"EV-14","Item":"WS-LPATEL_20260917.mem (original memory image)",
      "Availability":"Referenced only — raw image not supplied","Size bytes":8589934592,"MD5":"Not available",
      "SHA-256":"4ebc7bf2cdf2cb5ba194a9f79bbd7f5486d5018c701497189c28eef69408baf3",
      "Source/Origin":"SHA-256 and size reported in supplied Volatility 3 triage export",
      "Collection/receipt record":"Reported acquisition completion: 17 Sep 2026 10:05:51 BST",
      "Collector/handler":"IR-COLLECT; post-copy verification recorded by IR-ANALYST",
      "Examination method":"Supplied examiner triage export and memory notes only",
      "Working/storage path":"Not supplied",
      "Notes":"Incident log records a post-copy SHA-256 match; raw memory bytes are not supplied here for independent re-hashing, and no fresh Volatility 3 run is claimed"
    },
    {
      "Evidence ID":"EV-15","Item":"WS-LPATEL_NVMe.E01 (full workstation image)",
      "Availability":"Referenced only — E01 image not supplied","Size bytes":"Not available","MD5":"Not available",
      "SHA-256":"3fd1dd018c62c57a13861bf9463f401e6e6ae9b58fdb682c78ff498d23d66a31",
      "Source/Origin":"SHA-256 reported in supplied incident log",
      "Collection/receipt record":"17 Sep 2026 10:28:11–11:41:22 BST; hardware write blocker Tableau-T356789",
      "Collector/handler":"IR-COLLECT; verification recorded by IR-ANALYST",
      "Examination method":"Not examined as a file; only the separate reduced teaching image was examined",
      "Working/storage path":"Not supplied",
      "Notes":"SHA-256 is transcribed from the incident log; E01 bytes are not supplied here for independent re-hashing"
    }
])
with output.open("w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader()
    w.writerows(rows)
print(f"Wrote {len(rows)} evidence register records to {output}")
PY

echo "Core Linux tool analysis completed."
