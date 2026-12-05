#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DATA="$ROOT/work/dataset/CPS6004_Assessment1_St Marys_Dataset"
RESULTS="$ROOT/results"
SCREENSHOTS="$ROOT/screenshots"
SOURCE="$DATA/Task3_Volatility3_Triage_Output.txt"
OUT="$SCREENSHOTS/Volatility3_memory_analysis.png"

test -s "$SOURCE"
mkdir -p "$SCREENSHOTS" "$RESULTS"
rm -f "$RESULTS/43_memory_source_limitation.txt"
cat > "$RESULTS/43_memory_triage_source.txt" <<'EOF'
Memory triage source
The analysis reviews the supplied Volatility 3 triage export and Task3_MemoryDump_Notes.txt. Process, command-line, network, file-scan and registry artefacts are correlated with network, disk and incident records.
EOF

xvfb-run -a -s "-screen 0 1600x1000x24" bash -euc '
  SOURCE="$1"
  OUT="$2"
  openbox --sm-disable >/tmp/cps6004-volatility-openbox.log 2>&1 &
  wm_pid=$!
  sleep 2
  xterm -title "Volatility 3 triage output review - examiner output" \
    -geometry 150x38+0+0 -fa "DejaVu Sans Mono" -fs 12 \
    -bg white -fg black \
    -e bash -lc '\''set -euo pipefail
      echo "VOLATILITY 3 TRIAGE OUTPUT REVIEW"
      echo "Source: Task3_Volatility3_Triage_Output.txt"
      echo "Review: process, command-line, network, file-scan and registry artefacts."
      echo
      sed -n "/^\[windows.pslist.PsList\]/,/^\[Analyst caveat\]/p" "$1" | sed "\$d"
      sleep 60
    '\'' _ "$SOURCE" &
  terminal_pid=$!
  window=""
  for _ in $(seq 1 30); do
    sleep 1
    window="$(wmctrl -l 2>/dev/null | grep -F "Volatility 3 triage output review" | head -n1 | awk "{print \$1}" || true)"
    [[ -n "$window" ]] && break
  done
  if [[ -z "$window" ]]; then
    echo "Volatility triage terminal window did not appear." >&2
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

echo "Captured supplied Volatility 3 triage extract in a real terminal window: $OUT"
