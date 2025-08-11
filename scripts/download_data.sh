#!/usr/bin/env bash
# download_data.sh — Mitsui Commodity Prediction Challenge
# Usage: bash scripts/download_data.sh
# Requires: kaggle CLI installed + API credentials configured

set -euo pipefail

COMP="mitsui-commodity-prediction-challenge"
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
RAW_DIR="${ROOT_DIR}/data/raw"
ZIP_PATH="${RAW_DIR}/${COMP}.zip"
MAX_RETRIES=5
SLEEP_BASE=5

log() { printf "[%s] %s\n" "$(date +"%Y-%m-%d %H:%M:%S")" "$*" >&2; }

need_cmd() {
  command -v "$1" >/dev/null 2>&1 || {
    log "ERROR: '$1' not found. Install it and re-run."
    exit 1
  }
}

check_kaggle_creds() {
  if [[ -f "${HOME}/.kaggle/kaggle.json" ]]; then
    chmod 600 "${HOME}/.kaggle/kaggle.json" || true
    return
  fi
  if [[ -n "${KAGGLE_USERNAME:-}" && -n "${KAGGLE_KEY:-}" ]]; then
    return
  fi
  log "ERROR: Kaggle credentials not found."
  log " - Put kaggle.json in ~/.kaggle/ (chmod 600), OR"
  log " - export KAGGLE_USERNAME and KAGGLE_KEY"
  exit 1
}

download_with_retry() {
  local attempt=1
  while (( attempt <= MAX_RETRIES )); do
    log "Downloading (attempt ${attempt}/${MAX_RETRIES})..."
    if kaggle competitions download -c "${COMP}" -p "${RAW_DIR}" -o; then
      return 0
    fi
    # Exponential backoff for transient issues (e.g., rate limits)
    local delay=$(( SLEEP_BASE * attempt ))
    log "Download failed. Retrying in ${delay}s..."
    sleep "${delay}"
    ((attempt++))
  done
  log "ERROR: Failed to download after ${MAX_RETRIES} attempts."
  exit 1
}

safe_unzip() {
  # unzip into RAW_DIR, but avoid overwriting unchanged files loudly
  # -n = never overwrite existing files
  log "Unzipping archive into ${RAW_DIR}..."
  unzip -n "${ZIP_PATH}" -d "${RAW_DIR}" >/dev/null
  log "Unzip complete."
}

main() {
  need_cmd kaggle
  need_cmd unzip
  mkdir -p "${RAW_DIR}"

  check_kaggle_creds

  # Clean old zip if present (optional; comment out if you want to keep it)
  [[ -f "${ZIP_PATH}" ]] && rm -f "${ZIP_PATH}"

  download_with_retry

  # Kaggle CLI may produce multiple zip files or a single one.
  # Normalize: create a combined zip if necessary OR handle all zips.
  # Usually competitions produce a single zip named like the competition.
  # If multiple zips present, prefer unzipping all of them.
  zips_found=($(find "${RAW_DIR}" -maxdepth 1 -type f -name "*.zip"))
  if (( ${#zips_found[@]} == 0 )); then
    log "ERROR: No zip files found after download."
    exit 1
  fi

  for z in "${zips_found[@]}"; do
    ZIP_PATH="$z"
    safe_unzip
  done

  log "All done. Raw files are in: ${RAW_DIR}"
}

main "$@"
