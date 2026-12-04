#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PCAP="$ROOT/work/dataset/CPS6004_Assessment1_St Marys_Dataset/Task3_Network_Capture.pcapng"
OUT="$ROOT/screenshots"
mkdir -p "$OUT"
test -f "$PCAP"
export PCAP OUT
xvfb-run -a -s "-screen 0 1600x1000x24" bash -euc '
  openbox --sm-disable >/tmp/cps6004-wireshark-openbox.log 2>&1 &
  wm_pid=$!
  sleep 2
  wireshark -r "$PCAP" -Y "ip.addr == 203.0.113.44" >/tmp/wireshark-session.log 2>&1 &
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
  sleep 4
  import -window "$window" "$OUT/Wireshark_C2_beacon_filter.png"
  identify "$OUT/Wireshark_C2_beacon_filter.png"

  # Reuse the same real Wireshark window; change its display filter via the GUI.
  xdotool mousemove --window "$window" 330 72 click 1
  xdotool key ctrl+a
  xdotool type --clearmodifiers "ip.addr == 192.0.2.145"
  xdotool key Return
  sleep 8
  import -window "$window" "$OUT/Wireshark_upload_endpoint_filter.png"
  identify "$OUT/Wireshark_upload_endpoint_filter.png"
  kill "$app_pid" 2>/dev/null || true
  pkill -f "wireshark -r $PCAP" 2>/dev/null || true
';
