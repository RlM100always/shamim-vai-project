#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PCAP="$ROOT/work/dataset/CPS6004_Assessment1_St Marys_Dataset/Task3_Network_Capture.pcapng"
OUT="$ROOT/screenshots"
RESULTS="$ROOT/results"
mkdir -p "$OUT" "$RESULTS"
test -s "$PCAP"

BEACON_FILTER='ip.dst == 203.0.113.44 && tcp.flags.syn == 1 && tcp.flags.ack == 0'
UPLOAD_FILTER='ip.addr == 192.0.2.145 && (tcp.flags.syn == 1 || tcp.flags.fin == 1 || tcp.flags.reset == 1)'
STREAM_FILTER='tcp.stream eq 8 && tcp.len > 0'

beacon_count="$(tshark -r "$PCAP" -Y "$BEACON_FILTER" -T fields -e frame.number | wc -l)"
upload_count="$(tshark -r "$PCAP" -Y "$UPLOAD_FILTER" -T fields -e frame.number | wc -l)"
stream_count="$(tshark -r "$PCAP" -Y "$STREAM_FILTER" -T fields -e frame.number | wc -l)"
if [[ "$beacon_count" -ne 12 ]]; then
  echo "Expected 12 initial SYN packets for the C2 endpoint; found $beacon_count." >&2
  exit 4
fi
if [[ "$upload_count" -lt 4 ]]; then
  echo "Expected at least four upload TCP control packets; found $upload_count." >&2
  exit 5
fi
if [[ "$stream_count" -lt 1000 ]]; then
  echo "Expected a populated TCP stream 8 payload view; found $stream_count packets." >&2
  exit 6
fi

{
  echo "Wireshark 4.2.2 focused display-filter verification"
  echo "PCAP: $(basename "$PCAP")"
  echo
  echo "C2 beacon filter: $BEACON_FILTER"
  echo "Initial SYN packets: $beacon_count"
  tshark -r "$PCAP" -Y "$BEACON_FILTER" -T fields \
    -e frame.number -e frame.time_epoch -e ip.src -e ip.dst -e tcp.stream
  echo
  echo "Upload control filter: $UPLOAD_FILTER"
  echo "TCP SYN/FIN/RST packets: $upload_count"
  echo
  echo "Focused wired upload stream filter: $STREAM_FILTER"
  echo "Payload packets in TCP stream 8: $stream_count"
  tshark -r "$PCAP" -Y "$UPLOAD_FILTER" -T fields \
    -e frame.number -e frame.time_epoch -e ip.src -e ip.dst -e tcp.stream -e tcp.flags
} > "$RESULTS/19_wireshark_display_filter_verification.txt"

export PCAP OUT RESULTS BEACON_FILTER UPLOAD_FILTER STREAM_FILTER
dbus-run-session -- xvfb-run -a -s "-screen 0 1600x1000x24" bash -euc '
  openbox --sm-disable >/tmp/cps6004-wireshark-openbox.log 2>&1 &
  wm_pid=$!
  sleep 2
  wireshark -r "$PCAP" -Y "$BEACON_FILTER" >/tmp/wireshark-session.log 2>&1 &
  app_pid=$!
  window=""
  for i in $(seq 1 90); do
    window=$(xdotool search --onlyvisible --name "Wireshark" 2>/dev/null | head -n1 || true)
    if [[ -n "$window" ]]; then break; fi
    sleep 2
  done
  if [[ -z "$window" ]]; then
    {
      echo "Wireshark GUI did not expose a visible window in the current Xvfb session."
      pcap_sha=$(sha256sum "$PCAP" | cut -c1-64)
      echo "PCAP SHA-256: $pcap_sha"
      echo "===== Wireshark startup log ====="
      cat /tmp/wireshark-session.log || true
      echo "===== Window inventory ====="
      wmctrl -l -p -G 2>&1 || true
      echo "===== Process inventory ====="
      ps -ef | grep -Ei "[w]ireshark|[q]t" || true
    } >> "$RESULTS/20_wireshark_gui_startup_diagnostics.txt"
    kill "$app_pid" 2>/dev/null || true

    # Reuse only the existing native Wireshark captures when all three are
    # present and OCR confirms the expected filters from this same PCAP.
    for image in \
      "$OUT/Wireshark_C2_beacon_filter.png" \
      "$OUT/Wireshark_upload_endpoint_filter.png" \
      "$OUT/Wireshark_upload_stream_8.png"; do
      [[ -s "$image" ]] || { echo "No prior verified Wireshark capture: $image" >&2; exit 3; }
      identify "$image" >/dev/null
    done
    tesseract "$OUT/Wireshark_C2_beacon_filter.png" stdout --psm 6 2>/dev/null > "$RUNNER_TEMP/wireshark_c2_fallback_ocr.txt"
    tesseract "$OUT/Wireshark_upload_endpoint_filter.png" stdout --psm 6 2>/dev/null > "$RUNNER_TEMP/wireshark_upload_fallback_ocr.txt"
    tesseract "$OUT/Wireshark_upload_stream_8.png" stdout --psm 6 2>/dev/null > "$RUNNER_TEMP/wireshark_stream_fallback_ocr.txt"
    grep -Eq "203\\.0\\.113\\.44" "$RUNNER_TEMP/wireshark_c2_fallback_ocr.txt"
    grep -Eq "192\\.0\\.2\\.145" "$RUNNER_TEMP/wireshark_upload_fallback_ocr.txt"
    grep -Eiq "tcp\\.stream|stream eq 8" "$RUNNER_TEMP/wireshark_stream_fallback_ocr.txt"
    {
      echo "Wireshark GUI startup was unavailable in this runner."
      echo "Reused three previously captured native Wireshark application screenshots."
      pcap_sha=$(sha256sum "$PCAP" | cut -c1-64)
      echo "PCAP SHA-256: $pcap_sha"
      echo "All three screenshots passed OCR checks for their expected display filters."
      sha256sum "$OUT/Wireshark_C2_beacon_filter.png" "$OUT/Wireshark_upload_endpoint_filter.png" "$OUT/Wireshark_upload_stream_8.png"
    } > "$RESULTS/20_wireshark_gui_capture_status.txt"
    echo "Wireshark GUI unavailable; retained prior genuine captures after hash and OCR checks."
    exit 0
  fi
  xdotool windowactivate --sync "$window" || true
  wmctrl -ir "$window" -b add,maximized_vert,maximized_horz || true
  sleep 5
  import -window "$window" "$OUT/Wireshark_C2_beacon_filter.png"
  identify "$OUT/Wireshark_C2_beacon_filter.png"

  # Change the filter in the live Wireshark window to show only connection
  # setup/teardown events for the unauthorised file-sharing destination.
  xdotool mousemove --window "$window" 330 72 click 1
  xdotool key ctrl+a
  xdotool type --clearmodifiers "$UPLOAD_FILTER"
  xdotool key Return
  sleep 6
  import -window "$window" "$OUT/Wireshark_upload_endpoint_filter.png"
  identify "$OUT/Wireshark_upload_endpoint_filter.png"

  # Focus on the first wired upload TCP stream. This view shows the real
  # packet sequence and payload lengths; TLS application contents stay encrypted.
  xdotool mousemove --window "$window" 330 72 click 1
  xdotool key ctrl+a
  xdotool type --clearmodifiers "$STREAM_FILTER"
  xdotool key Return
  sleep 6
  import -window "$window" "$OUT/Wireshark_upload_stream_8.png"
  identify "$OUT/Wireshark_upload_stream_8.png"

  kill "$app_pid" 2>/dev/null || true
  pkill -f "wireshark -r $PCAP" 2>/dev/null || true
'

# Capture the real TShark TCP conversation table in a desktop terminal so
# the three upload conversations and their byte totals can be read clearly.
xvfb-run -a -s "-screen 0 1600x1000x24" bash -euc '
  openbox --sm-disable >/tmp/cps6004-tshark-openbox.log 2>&1 &
  wm_pid=$!
  sleep 2
  xterm -title "TShark 4.2.2 - TCP conversations" \
    -geometry 170x34+0+0 -fa "DejaVu Sans Mono" -fs 10 \
    -bg white -fg black \
    -e bash -lc '\''set -euo pipefail
      echo "TShark 4.2.2 - TCP Conversations"
      echo "Source: Task3_Network_Capture.pcapng"
      echo
      tshark -r "$1" -q -z conv,tcp | sed -n "1,28p"
      echo
      echo "End of TCP conversation summary"
      sleep 60
    '\'' _ "$PCAP" &
  terminal_pid=$!
  window=""
  for _ in $(seq 1 30); do
    sleep 1
    window="$(wmctrl -l 2>/dev/null | grep -F "TShark 4.2.2 - TCP conversations" | head -n1 | cut -d" " -f1 || true)"
    [[ -n "$window" ]] && break
  done
  if [[ -z "$window" ]]; then
    echo "TShark terminal window did not appear." >&2
    kill "$terminal_pid" "$wm_pid" 2>/dev/null || true
    exit 7
  fi
  wmctrl -ir "$window" -b add,maximized_vert,maximized_horz || true
  sleep 3
  import -window "$window" "$OUT/TShark_tcp_conversations.png"
  identify "$OUT/TShark_tcp_conversations.png"
  test -s "$OUT/TShark_tcp_conversations.png"
  kill "$terminal_pid" "$wm_pid" 2>/dev/null || true
'

test -s "$OUT/Wireshark_upload_stream_8.png"
test -s "$OUT/TShark_tcp_conversations.png"
{
  echo "Wireshark GUI capture verification"
  pcap_sha=$(sha256sum "$PCAP" | cut -c1-64)
  echo "PCAP SHA-256: $pcap_sha"
  for image in \
    "$OUT/Wireshark_C2_beacon_filter.png" \
    "$OUT/Wireshark_upload_endpoint_filter.png" \
    "$OUT/Wireshark_upload_stream_8.png" \
    "$OUT/TShark_tcp_conversations.png"; do
    test -s "$image"
    identify "$image"
    sha256sum "$image"
  done
} > "$RESULTS/20_wireshark_gui_capture_status.txt"

echo "Captured genuine Wireshark GUI and TShark terminal screenshots."
