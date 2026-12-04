#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DATA="$ROOT/work/dataset/CPS6004_Assessment1_St Marys_Dataset"
RESULTS="$ROOT/results"
SCREENSHOTS="$ROOT/screenshots"
EML="$DATA/Task3_Phish_Alert.eml"
ARCHIVE="$RUNNER_TEMP/thunderbird-linux.tar.xz"
TB_DIR="$RUNNER_TEMP/thunderbird"
PROFILE="$RUNNER_TEMP/cps6004-thunderbird-profile"
MAIL_SHOT="$SCREENSHOTS/Thunderbird_phishing_email.png"
SOURCE_SHOT="$SCREENSHOTS/Thunderbird_message_source.png"

test -s "$EML"
mkdir -p "$RESULTS" "$SCREENSHOTS" "$PROFILE"

curl --fail --location --retry 3 \
  "https://download.mozilla.org/?product=thunderbird-latest&os=linux64&lang=en-US" \
  --output "$ARCHIVE"
mkdir -p "$TB_DIR"
tar -xJf "$ARCHIVE" -C "$TB_DIR" --strip-components=1
TB_BIN="$TB_DIR/thunderbird"
test -x "$TB_BIN"

{
  echo "Thunderbird offline email examination"
  echo "Official Linux download endpoint: https://download.mozilla.org/?product=thunderbird-latest&os=linux64&lang=en-US"
  "$TB_BIN" --version
  echo "Downloaded archive SHA-256:"
  sha256sum "$ARCHIVE"
  echo "Source EML SHA-256:"
  sha256sum "$EML"
  echo "Network accounts configured: none"
  echo "Review method: open the supplied EML locally; no message was sent and no external mailbox was connected."
} | tee "$RESULTS/31_thunderbird_execution.txt"

export TB_BIN EML PROFILE MAIL_SHOT SOURCE_SHOT

xvfb-run -a -s "-screen 0 1600x1000x24" bash -euc '
  openbox --sm-disable >/tmp/cps6004-thunderbird-openbox.log 2>&1 &
  wm_pid=$!
  "$TB_BIN" --no-remote --profile "$PROFILE" -file "$EML" \
    >/tmp/cps6004-thunderbird.log 2>&1 &
  pid=$!
  window=""
  for i in $(seq 1 90); do
    window=$(wmctrl -l 2>/dev/null | grep -Ei "Thunderbird|North Sea Array|tender clarification" | tail -n1 | awk "{print \$1}" || true)
    if [[ -n "$window" ]]; then break; fi
    sleep 2
  done
  if [[ -z "$window" ]]; then
    wmctrl -l -p | tee "$RESULTS/31_thunderbird_windows.txt" || true
    cat /tmp/cps6004-thunderbird.log || true
    ps -ef | grep -i "[t]hunderbird" || true
    exit 21
  fi
  wmctrl -ir "$window" -b add,maximized_vert,maximized_horz || true
  xdotool windowactivate --sync "$window" || true
  sleep 8
  import -window "$window" "$SCREENSHOTS/Thunderbird_phishing_email_full.png"
  identify "$SCREENSHOTS/Thunderbird_phishing_email_full.png"

  # Thunderbird Message Source exposes the full original headers for review.
  xdotool key --clearmodifiers ctrl+u || true
  sleep 6
  source_window=$(wmctrl -l 2>/dev/null | grep -Ei "Message Source|Source" | tail -n1 | awk "{print \$1}" || true)
  if [[ -n "$source_window" ]]; then
    wmctrl -ir "$source_window" -b add,maximized_vert,maximized_horz || true
    xdotool windowactivate --sync "$source_window" || true
    sleep 3
    import -window "$source_window" "$SOURCE_SHOT"
    identify "$SOURCE_SHOT"
    echo "Captured Thunderbird message source window: $source_window"
  else
    echo "Thunderbird Message Source window did not appear; main message screenshot retained."
  fi
  echo "Captured Thunderbird email window: $window"
  kill "$pid" 2>/dev/null || true
  sleep 2
'

# Retain the complete native captures, then crop unused blank desktop space
# from the report copies so the email headers/body remain legible on A4.
cp "$SCREENSHOTS/Thunderbird_phishing_email_full.png" "$MAIL_SHOT"
convert "$MAIL_SHOT" -crop 1600x650+0+0 +repage "$MAIL_SHOT"
if [[ -s "$SOURCE_SHOT" ]]; then
  cp "$SOURCE_SHOT" "$SCREENSHOTS/Thunderbird_message_source_full.png"
  convert "$SOURCE_SHOT" -crop 1600x780+0+0 +repage "$SOURCE_SHOT"
fi

test -s "$MAIL_SHOT"
echo "Thunderbird email screenshot verified: $MAIL_SHOT" | tee -a "$RESULTS/31_thunderbird_execution.txt"
if [[ -s "$SOURCE_SHOT" ]]; then
  echo "Thunderbird raw-header screenshot verified: $SOURCE_SHOT" | tee -a "$RESULTS/31_thunderbird_execution.txt"
fi
