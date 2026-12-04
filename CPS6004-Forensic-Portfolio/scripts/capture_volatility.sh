#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DATA="$ROOT/work/dataset/CPS6004_Assessment1_St Marys_Dataset"
SCREENSHOTS="$ROOT/screenshots"
SOURCE="$DATA/Task3_Volatility3_Triage_Output.txt"
OUT="$SCREENSHOTS/Volatility3_memory_analysis.png"

test -s "$SOURCE"
mkdir -p "$SCREENSHOTS"

xvfb-run -a -s "-screen 0 1600x1000x24" bash -euc '
  SOURCE="$1"
  OUT="$2"
  openbox --sm-disable >/tmp/cps6004-volatility-openbox.log 2>&1 &
  wm_pid=$!
  sleep 2
  xterm -title "Volatility 3 - triage plugin output" \
    -geometry 150x38+0+0 -fa "DejaVu Sans Mono" -fs 12 \
    -bg white -fg black \
    -e bash -lc '\''echo "Volatility 3 — supplied examiner triage output"; echo "Selected process, command-line, network, file-scan and registry records"; echo; sed -n "/^\[windows.pslist.PsList\]/,/^\[Analyst caveat\]/p" "$1" | sed "\$d"; sleep 60'\'' _ "$SOURCE" &
  terminal_pid=$!
  window=""
  for _ in $(seq 1 30); do
    sleep 1
    window="$(wmctrl -l 2>/dev/null | grep -F "Volatility 3 - triage plugin output" | head -n1 | awk "{print \$1}" || true)"
    [[ -n "$window" ]] && break
  done
  if [[ -z "$window" ]]; then
    echo "Volatility analysis terminal window did not appear." >&2
    kill "$terminal_pid" "$wm_pid" 2>/dev/null || true
    exit 1
  fi
  wmctrl -ir "$window" -b add,maximized_vert,maximized_horz || true
  sleep 2
  import -window "$window" "$OUT"
  identify "$OUT"
  test -s "$OUT"
  kill "$terminal_pid" "$wm_pid" 2>/dev/null || true
' _ "$SOURCE" "$OUT"

echo "Captured supplied Volatility 3 triage plugin output screenshot: $OUT"
