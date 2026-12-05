#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DATA="$ROOT/work/dataset/CPS6004_Assessment1_St Marys_Dataset"
TASK1="$DATA/Task1_Evidence_Sample.txt"
COPY="$ROOT/work/Task1_Evidence_Sample_working_copy.txt"
SCREENSHOTS="$ROOT/screenshots"
RESULTS="$ROOT/results"
OUT="$SCREENSHOTS/HashVerification_terminal.png"
LOG="$RESULTS/35_coreutils_task1_hash_verification.txt"

test -s "$TASK1"
test -s "$COPY"
mkdir -p "$SCREENSHOTS" "$RESULTS"

cat > "$RUNNER_TEMP/cps6004_hash_capture.sh" <<'EOF'
#!/usr/bin/env bash
set -euo pipefail
ROOT="$1"
LOG="$2"
cd "$ROOT/work"
SOURCE="dataset/CPS6004_Assessment1_St Marys_Dataset/Task1_Evidence_Sample.txt"
COPY="Task1_Evidence_Sample_working_copy.txt"
{
  echo "GNU coreutils — Task 1 evidence integrity verification"
  echo "Source: Task1_Evidence_Sample.txt"
  echo "Working copy: Task1_Evidence_Sample_working_copy.txt"
  echo
  echo "$ md5sum [source] [working copy]"
  md5sum "$SOURCE" "$COPY"
  echo
  echo "$ sha256sum [source] [working copy]"
  sha256sum "$SOURCE" "$COPY"
  echo
  source_md5="$(md5sum "$SOURCE" | awk '{print $1}')"
  copy_md5="$(md5sum "$COPY" | awk '{print $1}')"
  source_sha="$(sha256sum "$SOURCE" | awk '{print $1}')"
  copy_sha="$(sha256sum "$COPY" | awk '{print $1}')"
  [[ "$source_md5" == "$copy_md5" ]]
  [[ "$source_sha" == "$copy_sha" ]]
  echo "PASS: source and working-copy MD5 and SHA-256 values match."
} | tee "$LOG"
sleep 60
EOF
chmod +x "$RUNNER_TEMP/cps6004_hash_capture.sh"

xvfb-run -a -s "-screen 0 1600x1000x24" bash -euc '
  openbox --sm-disable >/tmp/cps6004-hash-openbox.log 2>&1 &
  wm_pid=$!
  sleep 2
  xterm -title "GNU coreutils 9.7 - Task 1 hash verification" \
    -geometry 150x30+0+0 -fa "DejaVu Sans Mono" -fs 12 \
    -bg white -fg black \
    -e "$1" "$2" "$3" &
  terminal_pid=$!
  window=""
  for _ in $(seq 1 30); do
    sleep 1
    window="$(wmctrl -l 2>/dev/null | grep -F "GNU coreutils 9.7 - Task 1 hash verification" | head -n1 | awk "{print \$1}" || true)"
    [[ -n "$window" ]] && break
  done
  if [[ -z "$window" ]]; then
    echo "GNU coreutils terminal window did not appear." >&2
    kill "$terminal_pid" "$wm_pid" 2>/dev/null || true
    exit 1
  fi
  wmctrl -ir "$window" -b add,maximized_vert,maximized_horz || true
  sleep 3
  import -window "$window" "$4"
  identify "$4"
  test -s "$4"
  kill "$terminal_pid" "$wm_pid" 2>/dev/null || true
' _ "$RUNNER_TEMP/cps6004_hash_capture.sh" "$ROOT" "$LOG" "$OUT"

grep -q "PASS: source and working-copy MD5 and SHA-256 values match." "$LOG"
echo "Captured GNU coreutils hash verification terminal screenshot: $OUT"
