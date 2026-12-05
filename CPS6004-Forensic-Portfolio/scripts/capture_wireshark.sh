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

beacon_count="$(tshark -r "$PCAP" -Y "$BEACON_FILTER" -T fields -e frame.number | wc -l)"
upload_count="$(tshark -r "$PCAP" -Y "$UPLOAD_FILTER" -T fields -e frame.number | wc -l)"
if [[ "$beacon_count" -ne 12 ]]; then
  echo "Expected 12 initial SYN packets for the C2 endpoint; found $beacon_count." >&2
  exit 4
fi
if [[ "$upload_count" -lt 4 ]]; then
  echo "Expected at least four upload TCP control packets; found $upload_count." >&2
  exit 5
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
  tshark -r "$PCAP" -Y "$UPLOAD_FILTER" -T fields \
    -e frame.number -e frame.time_epoch -e ip.src -e ip.dst -e tcp.stream -e tcp.flags
} > "$RESULTS/19_wireshark_display_filter_verification.txt"

export PCAP OUT BEACON_FILTER UPLOAD_FILTER
xvfb-run -a -s "-screen 0 1600x1000x24" bash -euc '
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
    cat /tmp/wireshark-session.log || true
    kill "$app_pid" 2>/dev/null || true
    exit 3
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

  kill "$app_pid" 2>/dev/null || true
  pkill -f "wireshark -r $PCAP" 2>/dev/null || true
'
echo "Captured focused Wireshark screenshots: $OUT/Wireshark_C2_beacon_filter.png and $OUT/Wireshark_upload_endpoint_filter.png"
