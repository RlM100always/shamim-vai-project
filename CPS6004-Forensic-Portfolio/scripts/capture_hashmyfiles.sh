#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DATA="$ROOT/work/dataset/CPS6004_Assessment1_St Marys_Dataset"
RESULTS="$ROOT/results"
SCREENSHOTS="$ROOT/screenshots"
TASK1="$DATA/Task1_Evidence_Sample.txt"
COPY="$ROOT/work/Task1_Evidence_Sample_working_copy.txt"
ZIP="$RUNNER_TEMP/hashmyfiles-x64.zip"
TOOL_DIR="$RUNNER_TEMP/hashmyfiles"
EXE="$TOOL_DIR/HashMyFiles.exe"
CSV="$RESULTS/34_hashmyfiles_results.csv"
SHOT="$SCREENSHOTS/HashMyFiles_Task1_hash_verification.png"

test -s "$TASK1"
test -s "$COPY"
mkdir -p "$RESULTS" "$SCREENSHOTS" "$TOOL_DIR"

curl --fail --location --retry 3 \
  "https://www.nirsoft.net/utils/hashmyfiles-x64.zip" \
  --output "$ZIP"
unzip -oq "$ZIP" -d "$TOOL_DIR"
test -s "$EXE"

{
  echo "HashMyFiles provenance and execution"
  echo "Official product page: https://www.nirsoft.net/utils/hash_my_files.html"
  echo "Official 64-bit download: https://www.nirsoft.net/utils/hashmyfiles-x64.zip"
  echo "Product version listed by publisher: 2.52"
  echo "Downloaded archive SHA-256:"
  sha256sum "$ZIP"
  echo "Executable SHA-256:"
  sha256sum "$EXE"
  echo
  wine64 --version
} | tee "$RESULTS/32_hashmyfiles_tool_integrity.txt"

export WINEPREFIX="$RUNNER_TEMP/cps6004-hashmyfiles-wine"
export WINEDEBUG=-all
to_windows_path() {
  local path="$1"
  printf 'Z:%s' "${path//\//\\}"
}
TASK1_WIN="$(to_windows_path "$TASK1")"
COPY_WIN="$(to_windows_path "$COPY")"
CSV_WIN="$(to_windows_path "$CSV")"

# Use HashMyFiles itself to export both source and working-copy hashes.
# The GUI capture below independently shows the same two entries in the app.
xvfb-run -a -s "-screen 0 1600x1000x24" timeout 90s wine64 "$EXE" \
  /files "$TASK1_WIN" "$COPY_WIN" \
  /MD5 1 /SHA1 0 /CRC32 0 /SHA256 1 /SHA512 0 /SHA384 0 \
  /scomma "$CSV_WIN" \
  > "$RESULTS/33_hashmyfiles_command_output.txt" 2>&1 || true

if [[ ! -s "$CSV" ]]; then
  echo "HashMyFiles command-line CSV export was not produced." | tee -a "$RESULTS/33_hashmyfiles_command_output.txt"
  exit 12
fi

python3 - "$CSV" <<'PY'
import csv, io, sys
from pathlib import Path
p = Path(sys.argv[1])
raw = p.read_bytes()
decoded = None
for encoding in ("utf-8-sig", "utf-16", "utf-16-le", "cp1252"):
    try:
        candidate = raw.decode(encoding)
        if "\\x00" not in candidate:
            decoded = candidate
            break
    except UnicodeDecodeError:
        pass
if decoded is None:
    raise SystemExit("Could not decode HashMyFiles CSV using UTF-8, UTF-16 or Windows-1252")
rows = list(csv.DictReader(io.StringIO(decoded)))
if len(rows) < 2:
    raise SystemExit(f"Expected source and working-copy rows, found {len(rows)}")
fields = {k.strip().lower(): k for k in rows[0]}
md5_key = fields.get("md5")
sha_key = fields.get("sha-256") or fields.get("sha256")
if not md5_key or not sha_key:
    raise SystemExit(f"HashMyFiles export lacks MD5/SHA-256 columns: {list(rows[0])}")
values = [(r[md5_key].strip().lower(), r[sha_key].strip().lower()) for r in rows[:2]]
if values[0] != values[1]:
    raise SystemExit(f"HashMyFiles source/copy hashes differ: {values}")
print("HashMyFiles engine export: source and working copy MD5/SHA-256 values match.")
for row in rows[:2]:
    print(row)
PY

export HMF_EXE="$EXE"
export HMF_TASK1_WIN="$TASK1_WIN"
export HMF_COPY_WIN="$COPY_WIN"
export HMF_SHOT="$SHOT"

xvfb-run -a -s "-screen 0 1600x1000x24" bash -euc '
  openbox --sm-disable >/tmp/cps6004-hashmyfiles-openbox.log 2>&1 &
  wm_pid=$!
  wine64 "$HMF_EXE" /files "$HMF_TASK1_WIN" "$HMF_COPY_WIN" \
    /MD5 1 /SHA1 0 /CRC32 0 /SHA256 1 /SHA512 0 /SHA384 0 &
  pid=$!
  window=""
  for i in $(seq 1 90); do
    window=$(wmctrl -l 2>/dev/null | grep -i "HashMyFiles" | head -n1 | awk "{print \$1}" || true)
    if [[ -n "$window" ]]; then break; fi
    sleep 2
  done
  if [[ -z "$window" ]]; then
    wmctrl -l -p || true
    ps -ef | grep -i "[H]ashMyFiles" || true
    exit 14
  fi
  wmctrl -ir "$window" -b add,maximized_vert,maximized_horz || true
  xdotool windowactivate --sync "$window" || true
  sleep 8
  import -window "$window" "$HMF_SHOT"
  identify "$HMF_SHOT"
  echo "Captured visible HashMyFiles window: $window"
  kill "$pid" 2>/dev/null || true
  sleep 2
' 

test -s "$SHOT"
echo "HashMyFiles Task 1 screenshot verified: $SHOT" | tee -a "$RESULTS/33_hashmyfiles_command_output.txt"
