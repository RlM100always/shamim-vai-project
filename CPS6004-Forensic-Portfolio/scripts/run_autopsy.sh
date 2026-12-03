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

{
  echo "Autopsy executable: $AUTOPSY_BIN"
  echo "Autopsy package version: 4.23.1 (release archive SHA-256 verified during installation)"
  java -version 2>&1
} | tee "$RESULTS/60_autopsy_execution.txt"

# First create a native Autopsy case and add the original read-only disk image.
# Keep ingest separate: the previous default-profile ingest exceeded 35 minutes
# on the runner before a case was created. The case and source attachment are
# the first verifiable Autopsy milestone.
set +e
timeout --signal=TERM --kill-after=30s 8m xvfb-run -a -s "-screen 0 1600x1000x24" "$AUTOPSY_BIN" \
  --createCase --caseName="StMarys_INC_2026_441" --caseBaseDir="$CASES" \
  --addDataSource --dataSourcePath="$IMAGE" --runIngest \
  > "$RESULTS/61_autopsy_add_datasource_console.txt" 2>&1
rc=$?
set -e
echo "Autopsy case creation and data-source add exit code: $rc" | tee -a "$RESULTS/60_autopsy_execution.txt"

CASE_FILE="$(find "$CASES" -type f -name '*.aut' -print -quit)"
if [[ "$rc" -ne 0 ]]; then
  echo "Autopsy ingest did not finish (exit $rc); checking whether the native case and source were created before timeout." | tee -a "$RESULTS/60_autopsy_execution.txt"
  find "$HOME/.autopsy" -type f \( -name 'messages.log' -o -name '*.log' \) -print 2>/dev/null | head -n 100 > "$RESULTS/62_autopsy_log_inventory.txt" || true
  while IFS= read -r log; do
    [[ -f "$log" ]] && { echo "===== $log ====="; tail -n 300 "$log"; }
  done < "$RESULTS/62_autopsy_log_inventory.txt" > "$RESULTS/63_autopsy_platform_logs.txt" 2>&1 || true
  if [[ -z "$CASE_FILE" ]]; then
    find "$CASES" -maxdepth 5 -type f -printf '%P\t%s bytes\n' > "$RESULTS/64_autopsy_case_inventory.txt"
    echo "No native .aut case was created; Autopsy GUI evidence cannot be captured." >&2
    exit "$rc"
  fi
fi
if [[ -z "$CASE_FILE" ]]; then
  find "$CASES" -maxdepth 5 -type f -printf '%P\t%s bytes\n' > "$RESULTS/64_autopsy_case_inventory.txt"
  echo "Autopsy did not create a .aut case file." >&2
  exit 6
fi
echo "Autopsy case file: $CASE_FILE" | tee -a "$RESULTS/60_autopsy_execution.txt"

# Open the case in the actual Autopsy GUI and capture the application window.
export CASE_FILE AUTOPSY_BIN
set +e
timeout 4m xvfb-run -a -s "-screen 0 1600x1000x24" bash -euc '
  "$AUTOPSY_BIN" "$CASE_FILE" >/tmp/autopsy-gui.log 2>&1 &
  app_pid=$!
  sleep 70
  wmctrl -l -p > "'"$RESULTS"'/65_autopsy_windows.txt" 2>&1 || true
  xwininfo -root -tree > "'"$RESULTS"'/66_autopsy_window_tree.txt" 2>&1 || true
  import -window root "'"$SCREENSHOTS"'/Autopsy_case_open_in_gui.png"
  identify "'"$SCREENSHOTS"'/Autopsy_case_open_in_gui.png"
  cp /tmp/autopsy-gui.log "'"$RESULTS"'/67_autopsy_gui_startup.log" 2>/dev/null || true
  kill "$app_pid" 2>/dev/null || true
'
gui_rc=$?
set -e
echo "Autopsy GUI screenshot exit code: $gui_rc" | tee -a "$RESULTS/60_autopsy_execution.txt"
if [[ "$gui_rc" -ne 0 || ! -s "$SCREENSHOTS/Autopsy_case_open_in_gui.png" ]]; then
  exit 7
fi

# The raw disk has already been parsed independently with Sleuth Kit.
# Autopsy case creation and GUI source inspection are recorded separately from
# any future full ingest run; do not describe this as completed ingest.
echo "Autopsy case and disk image were added. Ingest result is recorded above; the GUI screenshot documents the native case and source state." | tee -a "$RESULTS/60_autopsy_execution.txt"
