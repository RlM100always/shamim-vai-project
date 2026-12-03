#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PCAP="$ROOT/work/dataset/CPS6004_Assessment1_St Marys_Dataset/Task3_Network_Capture.pcapng"
OUT="$ROOT/screenshots"
mkdir -p "$OUT"
test -f "$PCAP"

capture_one() {
  local label="$1"
  local filter="$2"
  export PCAP FILTER="$filter" SCREEN="$OUT/$label.png" LABEL="$label"
  xvfb-run -a -s "-screen 0 1600x1000x24" bash -euc '
    wireshark -r "$PCAP" -Y "$FILTER" >/tmp/wireshark-"$LABEL".log 2>&1 &
    app_pid=$!
    window=""
    for i in $(seq 1 60); do
      window=$(xdotool search --onlyvisible --name "Wireshark" 2>/dev/null | head -n1 || true)
      if [[ -n "$window" ]]; then break; fi
      sleep 2
    done
    if [[ -z "$window" ]]; then
      cat /tmp/wireshark-"$LABEL".log || true
      kill "$app_pid" 2>/dev/null || true
      exit 3
    fi
    xdotool windowactivate --sync "$window" || true
    sleep 8
    import -window "$window" "$SCREEN"
    identify "$SCREEN"
    kill "$app_pid" 2>/dev/null || true
  '
}

capture_one "Wireshark_C2_beacon_filter" "ip.addr == 203.0.113.44"
capture_one "Wireshark_upload_endpoint_filter" "ip.addr == 192.0.2.145"
