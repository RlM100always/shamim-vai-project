#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DATA="$ROOT/work/dataset/CPS6004_Assessment1_St Marys_Dataset"
IMAGE="$DATA/Task3_Workstation_Image.dd"
RESULTS="$ROOT/results"
SCREENSHOTS="$ROOT/screenshots"
CASES="$ROOT/cases"
mkdir -p "$RESULTS" "$SCREENSHOTS" "$CASES"
AUTOPSY_BIN="$(find /opt/autopsy -type f -path '*/bin/autopsy' -print -quit)"
if [[ -z "$AUTOPSY_BIN" ]]; then
  echo "Autopsy executable was not found under /opt/autopsy" >&2
  exit 5
fi
export JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
export PATH="$JAVA_HOME/bin:$PATH"
chmod +x "$AUTOPSY_BIN"

echo "Autopsy executable: $AUTOPSY_BIN" | tee "$RESULTS/60_autopsy_execution.txt"
"$AUTOPSY_BIN" --listAllIngestProfiles >> "$RESULTS/60_autopsy_execution.txt" 2>&1 || true

set +e
timeout 35m xvfb-run -a -s "-screen 0 1600x1000x24" "$AUTOPSY_BIN" \
  --createCase --caseName="StMarys_INC_2026_441" --caseBaseDir="$CASES" \
  --addDataSource --dataSourcePath="$IMAGE" --runIngest --generateReports \
  > "$RESULTS/61_autopsy_ingest_console.txt" 2>&1
rc=$?
set -e
echo "Autopsy command-line ingest exit code: $rc" | tee -a "$RESULTS/60_autopsy_execution.txt"
if [[ "$rc" -ne 0 ]]; then
  echo "Autopsy ingest did not complete successfully. Review 61_autopsy_ingest_console.txt." >&2
  exit "$rc"
fi

CASE_FILE="$(find "$CASES" -type f -name '*.aut' -print -quit)"
if [[ -z "$CASE_FILE" ]]; then
  echo "Autopsy reported success but no .aut case file was found." >&2
  find "$CASES" -maxdepth 4 -type f -print > "$RESULTS/62_autopsy_case_file_inventory.txt"
  exit 6
fi
echo "Autopsy case file: $CASE_FILE" | tee -a "$RESULTS/60_autopsy_execution.txt"
find "$CASES" -type f -path '*/Reports/*' -print -exec cp --parents '{}' "$RESULTS/autopsy_reports/" \; 2>/dev/null || true

export CASE_FILE AUTOPSY_BIN
xvfb-run -a -s "-screen 0 1600x1000x24" bash -euc '
  "$AUTOPSY_BIN" "$CASE_FILE" --nosplash >/tmp/autopsy-gui.log 2>&1 &
  app_pid=$!
  window=""
  for i in $(seq 1 90); do
    window=$(xdotool search --onlyvisible --name "Autopsy" 2>/dev/null | head -n1 || true)
    if [[ -n "$window" ]]; then break; fi
    sleep 2
  done
  if [[ -z "$window" ]]; then
    xwininfo -root -tree > "'"$RESULTS"'/63_autopsy_window_tree.txt" 2>&1 || true
    cat /tmp/autopsy-gui.log > "'"$RESULTS"'/64_autopsy_gui_startup.log" 2>&1 || true
    kill "$app_pid" 2>/dev/null || true
    exit 7
  fi
  xdotool windowactivate --sync "$window" || true
  sleep 12
  import -window "$window" "'"$SCREENSHOTS"'/Autopsy_case_open_in_gui.png"
  identify "'"$SCREENSHOTS"'/Autopsy_case_open_in_gui.png"
  kill "$app_pid" 2>/dev/null || true
'
