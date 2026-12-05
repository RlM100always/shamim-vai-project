#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DATA="$ROOT/work/dataset/CPS6004_Assessment1_St Marys_Dataset"
IMAGE="$DATA/Task3_Workstation_Image.dd"
RESULTS="$ROOT/results"
SCREENSHOTS="$ROOT/screenshots"
CASES="$ROOT/cases"
CASE_NAME="StMarys_INC_2026_441"
USERDIR="$HOME/.autopsy/cps6004"
mkdir -p "$RESULTS" "$SCREENSHOTS" "$CASES" "$USERDIR"
rm -f "$SCREENSHOTS/Autopsy_deleted_files_view.png" "$SCREENSHOTS/Autopsy_data_source_view.png" "$SCREENSHOTS/Autopsy_file_types_view.png"
AUTOPSY_BIN="$(find /opt/autopsy -type f -path '*/bin/autopsy' -print -quit)"
if [[ -z "$AUTOPSY_BIN" ]]; then
  echo "Autopsy executable was not found under /opt/autopsy" >&2
  exit 5
fi
if [[ ! -s "$IMAGE" ]]; then
  echo "Disk image is missing or empty: $IMAGE" >&2
  exit 6
fi
export JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
export PATH="$JAVA_HOME/bin:$PATH"
export LD_LIBRARY_PATH="/usr/lib:/usr/lib/x86_64-linux-gnu:/usr/local/lib:/usr/local/lib/x86_64-linux-gnu:/usr/lib/jni:/usr/lib/x86_64-linux-gnu/jni:${LD_LIBRARY_PATH:-}"
export AUTOPSY_BIN USERDIR RESULTS SCREENSHOTS CASES CASE_NAME IMAGE

{
  echo "Autopsy executable: $AUTOPSY_BIN"
  echo "Autopsy package version: 4.23.1 (release archive SHA-256 verified during installation)"
  echo "Disk image: $IMAGE"
  echo "Disk image size: $(stat -c '%s bytes' "$IMAGE")"
  java -version 2>&1
  echo "LD_LIBRARY_PATH=$LD_LIBRARY_PATH"
  ldconfig -p | grep -E "libtsk|libafflib|libewf|libvhdi|libvmdk" || true
} | tee "$RESULTS/60_autopsy_execution.txt"

# Verify every shared-library dependency of the native JNI library before
# launching Autopsy. The JNI .so is embedded in the Sleuth Kit Java archive.
JNI_CHECK="$RUNNER_TEMP/cps6004-jni-check"
mkdir -p "$JNI_CHECK"
(
  cd "$JNI_CHECK"
  jar xf /usr/share/java/sleuthkit-4.15.0.jar NATIVELIBS/amd64/linux/libtsk_jni.so
  ldd NATIVELIBS/amd64/linux/libtsk_jni.so
) > "$RESULTS/59_autopsy_jni_dependencies.txt" 2>&1
cat "$RESULTS/59_autopsy_jni_dependencies.txt"
if grep -q "not found" "$RESULTS/59_autopsy_jni_dependencies.txt"; then
  echo "Autopsy JNI dependency is missing; refusing to launch Autopsy." | tee -a "$RESULTS/60_autopsy_execution.txt"
  exit 7
fi

# Run each Autopsy task in a fresh Xvfb + D-Bus session with a lightweight
# window manager. NetBeans/Swing startup can stall in a bare Xvfb session.
run_autopsy() {
  local minutes="$1"
  shift
  timeout --signal=TERM --kill-after=30s "${minutes}m" dbus-run-session -- xvfb-run -a -s "-screen 0 1600x1000x24" bash -euc '
    openbox --sm-disable >/tmp/cps6004-openbox.log 2>&1 &
    wm_pid=$!
    sleep 2
    "$@" &
    pid=$!
    (
      while kill -0 "$pid" 2>/dev/null; do
        dialog=$(xdotool search --onlyvisible --name "^Information$" 2>/dev/null | head -n1 || true)
        if [[ -n "$dialog" ]]; then
          xdotool windowactivate --sync "$dialog" || true
          xdotool key --clearmodifiers Return || true
          echo "Dismissed Autopsy first-run Information dialog."
        fi
        sleep 2
      done
    ) &
    watcher=$!
    set +e
    wait "$pid"
    rc=$?
    set -e
    kill "$watcher" 2>/dev/null || true
    exit "$rc"
  ' _ "$@"
}


# Launch the desktop application in Xvfb and capture it while the X server is
# still alive. The command-line case-opening mode exits after processing; the
# GUI must be started without a case argument and the case opened from File.
run_autopsy_gui() {
  local minutes="$1"
  shift
  local screenshot="$1"
  shift
  local gui_log="$1"
  shift
  local case_file="$1"
  shift
  local case_name="$1"
  shift
  local case_log_dir="$1"
  shift
  timeout --signal=TERM --kill-after=30s "${minutes}m" dbus-run-session -- xvfb-run -a -s "-screen 0 1600x1000x24" bash -euc '
    screenshot="$1"; shift
    gui_log="$1"; shift
    case_file="$1"; shift
    case_name="$1"; shift
    case_log_dir="$1"; shift
    openbox --sm-disable >/tmp/cps6004-openbox-gui.log 2>&1 &
    wm_pid=$!
    sleep 2
    # Force AWT into GUI mode on the virtual X server. Keep the setting local
    # to this GUI launch; the preceding CLI ingest has already completed.
    export JAVA_TOOL_OPTIONS="${JAVA_TOOL_OPTIONS:-} -Djava.awt.headless=false"
    export DISPLAY="${DISPLAY:?Xvfb did not provide DISPLAY}"
    {
      echo "GUI DISPLAY=$DISPLAY"
      echo "JAVA_TOOL_OPTIONS=$JAVA_TOOL_OPTIONS"
      echo "Case file=$case_file"
      echo "Launching: $*"
      xdpyinfo | head -n 12
    } > "$gui_log" 2>&1
    gui_start_epoch=$(date +%s)
    "$@" >> "$gui_log" 2>&1 &
    launcher_pid=$!
    window=""
    for i in $(seq 1 150); do
      dialog=$(xdotool search --onlyvisible --name "^Information$" 2>/dev/null | head -n1 || true)
      if [[ -n "$dialog" ]]; then
        xdotool windowactivate --sync "$dialog" || true
        xdotool key --clearmodifiers Return || true
      fi
      window=$(wmctrl -l 2>/dev/null | grep -Ei "Autopsy|Welcome|StMarys" | head -n1 | awk "{print \$1}" || true)
      if [[ -n "$window" ]]; then break; fi
      sleep 2
    done
    if [[ -z "$window" ]]; then
      echo "Autopsy desktop window did not appear." >> "$gui_log"
      ps -ef | grep -Ei "[a]utopsy|[j]ava|[s]olr" >> "$gui_log" || true
      wmctrl -l -p >> "$gui_log" 2>&1 || true
      xwininfo -root -tree >> "$gui_log" 2>&1 || true
      if kill -0 "$launcher_pid" 2>/dev/null; then
        jcmd "$launcher_pid" Thread.print >> "$gui_log" 2>&1 || true
      fi
      exit 17
    fi

    wmctrl -ir "$window" -b add,maximized_vert,maximized_horz || true
    xdotool windowactivate --sync "$window" || true
    sleep 5

    # The Autopsy launcher accepts the native .aut file to open the case.
    # This avoids fragile keyboard navigation through the Open Case dialog.
    case_open=0
    for i in $(seq 1 90); do
      if wmctrl -l 2>/dev/null | grep -Fqi "$case_name"; then
        case_open=1
        break
      fi
      for case_log in "$case_log_dir"/autopsy.log.*; do
        [[ -f "$case_log" ]] || continue
        log_mtime=$(stat -c %Y "$case_log" 2>/dev/null || echo 0)
        if [[ "$log_mtime" -ge "$gui_start_epoch" ]] && grep -Fqi "Opened $case_name" "$case_log" 2>/dev/null; then
          case_open=1
          break
        fi
      done
      if [[ "$case_open" -eq 1 ]]; then break; fi
      sleep 2
    done

    wmctrl -l -p > "$gui_log.windows.txt" 2>&1 || true
    xwininfo -root -tree > "$gui_log.tree.txt" 2>&1 || true
    if [[ "$case_open" -ne 1 ]]; then
      echo "Autopsy desktop started, but opening the native case could not be confirmed." >> "$gui_log"
      ps -ef | grep -Ei "[a]utopsy|[j]ava|[s]olr" >> "$gui_log" || true
      exit 18
    fi

    sleep 20
    # Re-resolve the main application window after the case is opened.
    case_window=$(wmctrl -l 2>/dev/null | grep -Ei "Autopsy|StMarys" | head -n1 | awk "{print \$1}" || true)
    [[ -n "$case_window" ]] && window="$case_window"
    wmctrl -ir "$window" -b add,maximized_vert,maximized_horz || true
    import -window "$window" "$screenshot"
    identify "$screenshot"
    echo "Captured visible Autopsy case window: $window" >> "$gui_log"

    # Navigate the Autopsy Swing tree by keyboard so the capture selects result
    # nodes rather than their parent categories or the Data Sources root.
    # First focus the tree; Home then gives a stable starting point.
    xdotool mousemove --window "$window" 80 163 click 1 || true
    xdotool key --clearmodifiers Home
    xdotool key --clearmodifiers --repeat 4 --delay 120 Down
    # Force File Types into a known collapsed state, then reselect it.
    xdotool key --clearmodifiers Left
    xdotool key --clearmodifiers Home
    xdotool key --clearmodifiers --repeat 4 --delay 120 Down
    xdotool key --clearmodifiers Right
    sleep 2
    # File Views > File Types > By Extension > Documents.
    # Expand both levels and select Documents so the right pane lists the
    # actual tender files rather than only the category parent.
    xdotool key --clearmodifiers Down
    xdotool key --clearmodifiers Right
    sleep 2
    xdotool key --clearmodifiers --repeat 6 --delay 120 Down
    xdotool key --clearmodifiers Return
    sleep 15
    wmctrl -ir "$window" -b add,maximized_vert,maximized_horz || true
    import -window "$window" "$SCREENSHOTS/Autopsy_file_types_view.png"
    identify "$SCREENSHOTS/Autopsy_file_types_view.png"
    echo "Captured Autopsy File Views > File Types > By Extension > Documents populated result table: $window" >> "$gui_log"

    # Collapse File Types, return to the tree root, then select Deleted Files.
    xdotool key --clearmodifiers Home
    xdotool key --clearmodifiers --repeat 4 --delay 120 Down
    xdotool key --clearmodifiers Left
    sleep 1
    xdotool key --clearmodifiers Home
    xdotool key --clearmodifiers --repeat 5 --delay 120 Down
    # Force Deleted Files into a known collapsed state, then reselect it.
    xdotool key --clearmodifiers Left
    xdotool key --clearmodifiers Home
    xdotool key --clearmodifiers --repeat 5 --delay 120 Down
    xdotool key --clearmodifiers Right
    sleep 2
    # Deleted Files > All (8), not the Deleted Files parent or File System (2).
    xdotool key --clearmodifiers --repeat 2 --delay 120 Down
    xdotool key --clearmodifiers Return
    sleep 15
    wmctrl -ir "$window" -b add,maximized_vert,maximized_horz || true
    import -window "$window" "$SCREENSHOTS/Autopsy_deleted_files_view.png"
    identify "$SCREENSHOTS/Autopsy_deleted_files_view.png"
    echo "Captured Autopsy Deleted Files > All (8) populated result table: $window" >> "$gui_log"

    xdotool key --clearmodifiers alt+F4 || true
    sleep 3
    kill "$launcher_pid" 2>/dev/null || true
    exit 0
  ' _ "$screenshot" "$gui_log" "$case_file" "$case_name" "$case_log_dir" "$@"
}

# Lightweight test of Autopsy's own CLI option processor, without opening
# evidence or creating a case. Capture a screenshot and JVM thread dump if it
# has not returned after three minutes.
set +e
timeout --signal=TERM --kill-after=30s 7m dbus-run-session -- xvfb-run -a -s "-screen 0 1600x1000x24" bash -euc '
  openbox --sm-disable >/tmp/cps6004-openbox-probe.log 2>&1 &
  wm_pid=$!
  sleep 2
  "$AUTOPSY_BIN" --userdir "$USERDIR" --listAllIngestProfiles > "$RESULTS/61_autopsy_cli_probe.txt" 2>&1 &
  pid=$!
  for i in $(seq 1 90); do
    dialog=$(xdotool search --onlyvisible --name "^Information$" 2>/dev/null | head -n1 || true)
    if [[ -n "$dialog" ]]; then
      xdotool windowactivate --sync "$dialog" || true
      xdotool key --clearmodifiers Return || true
      echo "Dismissed Autopsy first-run Information dialog."
    fi
    if ! kill -0 "$pid" 2>/dev/null; then
      wait "$pid"
      exit $?
    fi
    sleep 2
  done
  echo "Autopsy CLI probe still running after 180 seconds; capturing diagnostic state."
  ps -ef > "$RESULTS/62_autopsy_processes.txt"
  jcmd "$pid" Thread.print > "$RESULTS/63_autopsy_cli_thread_dump.txt" 2>&1 || true
  wmctrl -l -p > "$RESULTS/64_autopsy_windows.txt" 2>&1 || true
  xwininfo -root -tree > "$RESULTS/65_autopsy_window_tree.txt" 2>&1 || true
  import -window root "$SCREENSHOTS/Autopsy_cli_startup_diagnostic.png"
  identify "$SCREENSHOTS/Autopsy_cli_startup_diagnostic.png"
  wait "$pid"
'
probe_rc=$?
set -e
echo "Autopsy command-line profile probe exit code: $probe_rc" | tee -a "$RESULTS/60_autopsy_execution.txt"
if [[ "$probe_rc" -ne 0 ]] || ! grep -q "Ingest profile list complete" "$RESULTS/61_autopsy_cli_probe.txt"; then
  echo "Autopsy command-line startup did not complete the profile-list test; see results/61-67 and diagnostic screenshot." | tee -a "$RESULTS/60_autopsy_execution.txt"
  find "$USERDIR" -type f \( -name 'messages.log' -o -name '*.log' \) -print 2>/dev/null | head -n 100 > "$RESULTS/66_autopsy_log_inventory.txt" || true
  while IFS= read -r log; do
    [[ -f "$log" ]] && { echo "===== $log ====="; tail -n 500 "$log"; }
  done < "$RESULTS/66_autopsy_log_inventory.txt" > "$RESULTS/67_autopsy_platform_logs.txt" 2>&1 || true
  echo "Continuing to native case validation; the actual case and ingest commands determine success." | tee -a "$RESULTS/60_autopsy_execution.txt"
fi

# Reuse the native case if a previous verified run already created one.
# This avoids creating duplicate cases on each GitHub Actions retry.
CASE_FILE="$(find "$CASES" -type f -name '*.aut' -printf '%T@ %p\n' | sort -nr | head -n1 | cut -d' ' -f2-)"
if [[ -z "$CASE_FILE" ]]; then
  set +e
  run_autopsy 10 "$AUTOPSY_BIN" --userdir "$USERDIR" --createCase --caseName="$CASE_NAME" --caseBaseDir="$CASES" \
    > "$RESULTS/68_autopsy_create_case_console.txt" 2>&1
  create_rc=$?
  set -e
  echo "Autopsy create-case exit code: $create_rc" | tee -a "$RESULTS/60_autopsy_execution.txt"
  CASE_FILE="$(find "$CASES" -type f -name '*.aut' -printf '%T@ %p\n' | sort -nr | head -n1 | cut -d' ' -f2-)"
  if [[ "$create_rc" -ne 0 || -z "$CASE_FILE" ]]; then
    echo "Native Autopsy case was not created; stopping before data-source processing." | tee -a "$RESULTS/60_autopsy_execution.txt"
    find "$USERDIR" -type f \( -name 'messages.log' -o -name '*.log' \) -print 2>/dev/null | head -n 100 > "$RESULTS/69_autopsy_log_inventory.txt" || true
    while IFS= read -r log; do
      [[ -f "$log" ]] && { echo "===== $log ====="; tail -n 500 "$log"; }
    done < "$RESULTS/69_autopsy_log_inventory.txt" > "$RESULTS/70_autopsy_platform_logs.txt" 2>&1 || true
    exit 11
  fi
else
  echo "Reusing existing Autopsy case: $CASE_FILE" | tee "$RESULTS/68_autopsy_create_case_console.txt"
fi
CASE_DIR="$(dirname "$CASE_FILE")"
echo "Autopsy native case: $CASE_FILE" | tee -a "$RESULTS/60_autopsy_execution.txt"

# Ask Autopsy for its data-source list and parse the JSON with Python. The
# earlier grep used basic-regex +, which did not match the numeric object ID.
get_datasource_id() {
  python3 - "$CASE_DIR/Command Output" "$(basename "$IMAGE")" <<'PY'
import glob, json, os, sys
folder, expected_name = sys.argv[1], sys.argv[2]
files = sorted(glob.glob(os.path.join(folder, "listAllDataSources*.json")), reverse=True)
for path in files:
    try:
        with open(path, encoding="utf-8") as handle:
            record = json.load(handle)
        if isinstance(record, dict) and record.get("@dataSourceName") == expected_name:
            value = record.get("@dataSourceObjectId")
            if value is not None:
                print(value)
                raise SystemExit(0)
    except (OSError, ValueError, TypeError):
        continue
raise SystemExit(1)
PY
}

set +e
run_autopsy 5 "$AUTOPSY_BIN" --userdir "$USERDIR" --caseName="$CASE_NAME" --caseBaseDir="$CASES" \
  --listAllDataSources > "$RESULTS/72_autopsy_list_datasources_console.txt" 2>&1
list_rc=$?
set -e
echo "Autopsy initial list-data-sources exit code: $list_rc" | tee -a "$RESULTS/60_autopsy_execution.txt"
if [[ "$list_rc" -ne 0 ]]; then exit 13; fi
DS_ID="$(get_datasource_id || true)"

# Add the image only when it is not already registered in this case.
if [[ -z "$DS_ID" ]]; then
  echo "Disk image is not yet registered; adding it to the native case." | tee -a "$RESULTS/60_autopsy_execution.txt"
  set +e
  run_autopsy 20 "$AUTOPSY_BIN" --userdir "$USERDIR" --caseName="$CASE_NAME" --caseBaseDir="$CASES" \
    --addDataSource --dataSourcePath="$IMAGE" \
    > "$RESULTS/71_autopsy_add_datasource_console.txt" 2>&1
  add_rc=$?
  set -e
  echo "Autopsy add-data-source exit code: $add_rc" | tee -a "$RESULTS/60_autopsy_execution.txt"
  if [[ "$add_rc" -ne 0 ]]; then
    echo "Autopsy failed while adding the disk image; see results/71 and platform logs." | tee -a "$RESULTS/60_autopsy_execution.txt"
    exit 12
  fi
  set +e
  run_autopsy 5 "$AUTOPSY_BIN" --userdir "$USERDIR" --caseName="$CASE_NAME" --caseBaseDir="$CASES" \
    --listAllDataSources > "$RESULTS/72_autopsy_list_datasources_console.txt" 2>&1
  list_rc=$?
  set -e
  echo "Autopsy refreshed list-data-sources exit code: $list_rc" | tee -a "$RESULTS/60_autopsy_execution.txt"
  if [[ "$list_rc" -ne 0 ]]; then exit 13; fi
  DS_ID="$(get_datasource_id || true)"
fi

if [[ -z "$DS_ID" ]]; then
  echo "Autopsy did not return a data-source object ID; cannot run ingest." | tee -a "$RESULTS/60_autopsy_execution.txt"
  exit 14
fi
echo "Autopsy data-source object ID: $DS_ID" | tee -a "$RESULTS/60_autopsy_execution.txt"

# The Linux build includes Android/iOS/YARA ingest modules that are Windows-only.
# Disable those modules in the command-line ingest context; keep the other
# supported Autopsy modules enabled. Preserve any existing module settings.
PROFILE_DIR="$USERDIR/config/ModuleConfig/IngestSettings"
PROFILE_FILE="$PROFILE_DIR/CommandLineModeContext.properties"
mkdir -p "$PROFILE_DIR"
python3 - "$PROFILE_FILE" "$CASE_DIR/Log" "$RESULTS/73_autopsy_ingest_profile_config.txt" <<'PY'
from pathlib import Path
import re, shutil, sys

path = Path(sys.argv[1])
log_dir = Path(sys.argv[2])
previous_profile = Path(sys.argv[3])
props = {}
if path.exists():
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith(("#", "!")):
            continue
        if "=" in line:
            key, value = line.split("=", 1)
        elif ":" in line:
            key, value = line.split(":", 1)
        else:
            continue
        props[key.strip()] = value.strip()

disabled = {
    "Plaso",
    "Keyword Search",
    "Cyber Triage Malware Scanner",
    "Android Analyzer (aLEAPP)",
    "iOS Analyzer (iLEAPP)",
    "YARA Analyzer",
}
disabled.update(x.strip() for x in props.get("Disabled_Ingest_Modules", "").split(",") if x.strip())

# Read Autopsy's own module-factory inventory from the case log, then enable
# every discovered module except modules known to be unsupported/unavailable
# on this Linux runner.
available = set()
for log_file in sorted(log_dir.glob("autopsy.log.*")):
    try:
        for line in log_file.read_text(encoding="utf-8", errors="replace").splitlines():
            match = re.search(r"Found ingest module factory: name = (.*), version =", line)
            if match:
                available.add(match.group(1).strip())
    except OSError:
        pass

if not available:
    if previous_profile.is_file():
        shutil.copy2(previous_profile, path)
        print("Reused the previously verified Autopsy 4.23.1 ingest module profile.")
        raise SystemExit(0)
    raise SystemExit(f"No Autopsy module inventory or prior verified profile found in {log_dir}")
enabled = sorted(available - disabled)
props["Enabled_Ingest_Modules"] = ", ".join(enabled)
props["Disabled_Ingest_Modules"] = ", ".join(sorted(disabled))
path.write_text(
    "\n".join(f"{key}={value}" for key, value in sorted(props.items())) + "\n",
    encoding="utf-8",
)
print(f"Linux-compatible Autopsy ingest settings: {path}")
print(f"Enabled modules ({len(enabled)}): {props['Enabled_Ingest_Modules']}")
print(f"Disabled modules: {props['Disabled_Ingest_Modules']}")
PY
cp "$PROFILE_FILE" "$RESULTS/73_autopsy_ingest_profile_config.txt"

# Reuse a verified completed ingest from the native case rather than
# running the same 32 MiB image through Autopsy repeatedly on every CI retry.
if grep -hF "Finished all ingest tasks for ingest job (data source = $(basename "$IMAGE"), data source object ID = $DS_ID" "$CASE_DIR"/Log/autopsy.log.* >/dev/null 2>&1; then
  echo "Existing completed Autopsy ingest found for data source object $DS_ID; reusing verified case." | tee -a "$RESULTS/74_autopsy_ingest_console.txt" "$RESULTS/60_autopsy_execution.txt"
  ingest_rc=0
else
  set +e
  run_autopsy 45 "$AUTOPSY_BIN" --userdir "$USERDIR" --caseName="$CASE_NAME" --caseBaseDir="$CASES" \
    --runIngest --dataSourceObjectId="$DS_ID" \
    > "$RESULTS/74_autopsy_ingest_console.txt" 2>&1
  ingest_rc=$?
  set -e
  echo "Autopsy ingest exit code: $ingest_rc" | tee -a "$RESULTS/60_autopsy_execution.txt"
  if [[ "$ingest_rc" -eq 0 ]]; then
    echo "Autopsy command-line ingest completed." | tee -a "$RESULTS/60_autopsy_execution.txt"
  else
    echo "Autopsy ingest did not complete; native case and data-source evidence are retained." | tee -a "$RESULTS/60_autopsy_execution.txt"
  fi
fi

# Preserve the actual Autopsy/Solr diagnostics; do not turn a blank Xvfb root
# window into a purported Autopsy screenshot.
SOLR_DIR="$(find /opt/autopsy -type d -path '*/autopsy/solr' -print -quit 2>/dev/null || true)"
{
  echo "===== Autopsy/Solr process state ====="
  ps -ef | grep -Ei '[s]olr|[a]utopsy' || true
  echo
  echo "===== Solr HTTP status ====="
  curl -sS --max-time 5 "http://127.0.0.1:23232/solr/admin/info/system?wt=json" || true
  echo
  if [[ -n "$SOLR_DIR" && -d "$SOLR_DIR" ]]; then
    echo "===== Solr log inventory ====="
    find "$SOLR_DIR" -type f \( -iname '*.log' -o -iname '*.out' \) -print 2>/dev/null || true
    while IFS= read -r solr_log; do
      [[ -f "$solr_log" ]] || continue
      echo "===== $solr_log ====="
      tail -n 250 "$solr_log" || true
    done < <(find "$SOLR_DIR" -type f \( -iname '*.log' -o -iname '*.out' \) -print 2>/dev/null)
  fi
  echo
  echo "===== Autopsy case logs ====="
  find "$CASE_DIR/Log" -maxdepth 1 -type f -name 'autopsy.log.*' -print 2>/dev/null | sort
  for autopsy_log in "$CASE_DIR"/Log/autopsy.log.*; do
    [[ -f "$autopsy_log" ]] || continue
    echo "===== $autopsy_log ====="
    grep -E 'SEVERE|WARNING|Error starting|startup error|Finished all ingest tasks|Ingest job' "$autopsy_log" || true
  done
} > "$RESULTS/79_autopsy_solr_and_ingest_diagnostics.txt" 2>&1

# Open the existing case in the real Autopsy desktop GUI and capture the
# visible application window from inside the same Xvfb session.
set +e
# Pass the native .aut case file to the GUI launcher so the visible desktop opens the existing case.
run_autopsy_gui 6 \
  "$SCREENSHOTS/Autopsy_case_open_in_gui.png" \
  "$RESULTS/75_autopsy_gui_startup.log" \
  "$CASE_FILE" "$CASE_NAME" "$CASE_DIR/Log" \
  "$AUTOPSY_BIN" --userdir "$USERDIR" "$CASE_FILE"
gui_rc=$?
set -e
echo "Autopsy GUI capture exit code: $gui_rc" | tee -a "$RESULTS/60_autopsy_execution.txt"
if [[ "$gui_rc" -ne 0 || ! -s "$SCREENSHOTS/Autopsy_case_open_in_gui.png" ]]; then
  echo "Autopsy GUI case screenshot was not verified; native case and ingest records are retained." | tee -a "$RESULTS/60_autopsy_execution.txt"
else
  echo "Autopsy GUI case screenshot verified: $SCREENSHOTS/Autopsy_case_open_in_gui.png" | tee -a "$RESULTS/60_autopsy_execution.txt"
fi

# OCR is a QA aid only. The captured PNG files remain the original application pixels.
if command -v tesseract >/dev/null 2>&1; then
  tesseract "$SCREENSHOTS/Autopsy_file_types_view.png" "$RUNNER_TEMP/autopsy_file_types_ocr" --psm 6 2>/dev/null
  tesseract "$SCREENSHOTS/Autopsy_deleted_files_view.png" "$RUNNER_TEMP/autopsy_deleted_files_ocr" --psm 6 2>/dev/null
  {
    echo "Autopsy GUI screenshot QA"
    echo "Case: $CASE_NAME"
    echo "File Types OCR:"
    cat "$RUNNER_TEMP/autopsy_file_types_ocr.txt"
    echo
    echo "Deleted Files OCR:"
    cat "$RUNNER_TEMP/autopsy_deleted_files_ocr.txt"
    if grep -Eiq 'NSAE|WTG|Risk|Bid|Supplier|Public' "$RUNNER_TEMP/autopsy_file_types_ocr.txt"; then
      echo
      echo "VISUAL CHECK PASS: populated By Extension > Documents file rows detected."
    else
      echo
      echo "VISUAL CHECK FAIL: no recognisable extension results in Autopsy File Types."
      exit 19
    fi
    if grep -Eiq 'YNC|TelemetrySync' "$RUNNER_TEMP/autopsy_deleted_files_ocr.txt"; then
      echo
      echo "VISUAL CHECK PASS: deleted-file result names detected."
    else
      echo
      echo "VISUAL CHECK FAIL: deleted-file result listing was not detected."
      exit 20
    fi
  } > "$RESULTS/82_autopsy_gui_capture_verification.txt"
fi

find "$CASE_DIR" -maxdepth 7 -type f -printf '%P\t%s bytes\n' | sort > "$RESULTS/78_autopsy_case_inventory.txt"
if [[ "$ingest_rc" -ne 0 ]]; then exit 16; fi
