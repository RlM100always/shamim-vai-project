#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
WORK="$ROOT/work/dataset"
RESULTS="$ROOT/results"
SCREENSHOTS="$ROOT/screenshots"
IMAGE="$(find "$WORK" -name 'Task3_Workstation_Image.dd' -type f -print -quit)"
OFFSET_FILE="$RESULTS/21_disk_partition_offset_sectors.txt"
test -s "$IMAGE"
test -s "$OFFSET_FILE"
OFFSET="$(tr -d '[:space:]' < "$OFFSET_FILE")"
[[ "$OFFSET" =~ ^[0-9]+$ ]]
mkdir -p "$SCREENSHOTS" "$RESULTS"

capture_view() {
  local title="$1"
  local output="$2"
  local mode="$3"
  local log="$4"
  xvfb-run -a -s "-screen 0 1600x1000x24" bash -euc '
    openbox --sm-disable >/tmp/cps6004-sleuthkit-openbox.log 2>&1 &
    wm_pid=$!
    sleep 2
    xterm -title "$1" \
      -geometry 150x34+0+0 -fa "DejaVu Sans Mono" -fs 12 \
      -bg white -fg black \
      -e bash -lc '\''set -euo pipefail
        IMAGE="$1"; OFFSET="$2"; MODE="$3"; LOG="$4"
        {
          echo "Sleuth Kit 4.15.0 — actual command output"
          echo
          if [[ "$MODE" == "deleted" ]]; then
            echo "$ fls -r -p -d -o $OFFSET Task3_Workstation_Image.dd"
            fls -r -p -d -o "$OFFSET" "$IMAGE" | sed -n "1,40p"
          else
            echo "$ fls -r -p -o $OFFSET Task3_Workstation_Image.dd"
            fls -r -p -o "$OFFSET" "$IMAGE" | sed -n "1,34p"
          fi
        } | tee "$LOG"
        echo
        echo "End of selected output"
        sleep 60
      '\'' _ "$2" "$3" "$4" "$5" &
    terminal_pid=$!
    window=""
    for _ in $(seq 1 30); do
      sleep 1
      window="$(wmctrl -l 2>/dev/null | grep -F "$1" | head -n1 | awk "{print \$1}" || true)"
      [[ -n "$window" ]] && break
    done
    if [[ -z "$window" ]]; then
      echo "Sleuth Kit terminal window did not appear: $1" >&2
      kill "$terminal_pid" "$wm_pid" 2>/dev/null || true
      exit 1
    fi
    wmctrl -ir "$window" -b add,maximized_vert,maximized_horz || true
    sleep 2
    import -window "$window" "$2"
    identify "$2"
    test -s "$2"
    kill "$terminal_pid" "$wm_pid" 2>/dev/null || true
  ' _ "$title" "$output" "$IMAGE" "$OFFSET" "$mode" "$log"
}

capture_view \
  "Sleuth Kit 4.15.0 - recursive file listing" \
  "$SCREENSHOTS/SleuthKit_file_listing.png" \
  "all" \
  "$RESULTS/28_sleuthkit_file_listing_capture.txt"

capture_view \
  "Sleuth Kit 4.15.0 - deleted filesystem entries" \
  "$SCREENSHOTS/SleuthKit_deleted_entries.png" \
  "deleted" \
  "$RESULTS/27_sleuthkit_deleted_entries.txt"

grep -Eiq 'YNC[.]PS1|TelemetrySync' "$RESULTS/27_sleuthkit_deleted_entries.txt"
echo "Captured genuine Sleuth Kit file-listing and deleted-entry terminal screenshots."
