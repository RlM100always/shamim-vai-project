#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DATA_DIR="$ROOT/data"
WORK_DIR="$ROOT/work"
ZIP="$DATA_DIR/CPS6004_Assessment1_St Marys_Dataset.zip"
mkdir -p "$WORK_DIR"
if [[ -f "$ZIP" ]]; then
  cp "$ZIP" "$WORK_DIR/CPS6004_Assessment1_St_Marys_Dataset.zip"
else
  shopt -s nullglob
  PARTS=( "$DATA_DIR"/CPS6004_dataset.zip.xz.b64.part* )
  if [[ "${#PARTS[@]}" -eq 0 ]]; then
    echo "Upload CPS6004_Assessment1_St Marys_Dataset.zip into the data folder first." >&2
    exit 2
  fi
  cat "${PARTS[@]}" | base64 --decode | xz --decompress --stdout > "$WORK_DIR/CPS6004_Assessment1_St_Marys_Dataset.zip"
fi
mkdir -p "$WORK_DIR/dataset"
unzip -oq "$WORK_DIR/CPS6004_Assessment1_St_Marys_Dataset.zip" -d "$WORK_DIR/dataset"
find "$WORK_DIR/dataset" -maxdepth 2 -type f -printf '%P\t%s bytes\n' | sort
