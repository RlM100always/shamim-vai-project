#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
RESULTS="$ROOT/results"
SCREENSHOTS="$ROOT/screenshots"
SUMMARY="$RESULTS/40_volatility3_analysis_summary.txt"
OUT="$SCREENSHOTS/Volatility3_memory_analysis.png"

test -s "$SUMMARY"
mkdir -p "$SCREENSHOTS"

xvfb-run -a -s "-screen 0 1600x1000x24" bash -euc '
  SUMMARY="$1"
  OUT="$2"
  openbox --sm-disable >/tmp/cps6004-volatility-openbox.log 2>&1 &
  wm_pid=$!
  sleep 2
  xterm -title "Volatility 3 - memory artefact analysis" \
    -geometry 150x38+0+0 -fa "DejaVu Sans Mono" -fs 12 \
    -bg white -fg black \
    -e bash -lc '\''echo "Volatility 3 — memory artefact analysis"; echo "Source: supplied Volatility 3 triage output and examiner notes"; echo; sed -n "1,42p" "$1"; echo; echo "Selected process, command-line, socket and file-scan findings"; sleep 60'\'' _ "$SUMMARY" &
  terminal_pid=$!
  window=""
  for _ in $(seq 1 30); do
    sleep 1
    window="$(wmctrl -l 2>/dev/null | grep -F "Volatility 3 - memory artefact analysis" | head -n1 | awk "{print \\$1}" || true)"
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
' _ "$SUMMARY" "$OUT"

echo "Captured Volatility 3 memory artefact analysis screenshot: $OUT"
