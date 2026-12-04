#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
WORK="$ROOT/work/dataset"
SCREENSHOTS="$ROOT/screenshots"
IMAGE="$(find "$WORK" -name 'Task3_Workstation_Image.dd' -type f -print -quit)"
OUT="$SCREENSHOTS/SleuthKit_file_listing.png"

if [[ -z "$IMAGE" || ! -s "$IMAGE" ]]; then
  echo "Reduced workstation image not found; cannot capture Sleuth Kit file listing." >&2
  exit 1
fi
mkdir -p "$SCREENSHOTS"

xvfb-run -a -s "-screen 0 1600x1000x24" bash -euc '
  IMAGE="$1"
  OUT="$2"
  openbox --sm-disable >/tmp/cps6004-sleuthkit-openbox.log 2>&1 &
  wm_pid=$!
  sleep 2
  xterm -title "Sleuth Kit 4.15.0 - recursive file listing" \
    -geometry 150x34+0+0 -fa "DejaVu Sans Mono" -fs 12 \
    -bg white -fg black \
    -e bash -lc '\''echo "Sleuth Kit 4.15.0 — actual command output"; echo; echo "$ fls -r -o 2048 Task3_Workstation_Image.dd"; echo; fls -r -o 2048 "$1" | sed -n "1,28p"; echo; echo "End of selected output"; sleep 60'\'' _ "$IMAGE" &
  terminal_pid=$!
  window=""
  for _ in $(seq 1 30); do
    sleep 1
    window="$(wmctrl -l 2>/dev/null | grep -F "Sleuth Kit 4.15.0" | head -n1 | awk "{print \\$1}" || true)"
    [[ -n "$window" ]] && break
  done
  if [[ -z "$window" ]]; then
    echo "Sleuth Kit terminal window did not appear." >&2
    kill "$terminal_pid" "$wm_pid" 2>/dev/null || true
    exit 1
  fi
  wmctrl -ir "$window" -b add,maximized_vert,maximized_horz || true
  sleep 2
  import -window "$window" "$OUT"
  identify "$OUT"
  test -s "$OUT"
  kill "$terminal_pid" "$wm_pid" 2>/dev/null || true
' _ "$IMAGE" "$OUT"

echo "Captured genuine Sleuth Kit file-listing terminal screenshot: $OUT"
