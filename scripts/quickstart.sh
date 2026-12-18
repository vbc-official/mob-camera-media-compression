#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="086"
SKILL_SLUG="mob-camera-media-compression"
REPO_URL="https://github.com/vbc-official/mob-camera-media-compression.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "Media Types & Limits" "Supported photo/video formats, max duration, max resolution, and target file size."
  printf '  - %s: %s\n' "Camera Features" "Flash, zoom, aspect ratio, QR/barcode scanning, or background upload needs."
  printf '  - %s: %s\n' "Privacy Requirements" "Whether EXIF GPS coordinates and camera serial metadata must be stripped."
  printf '  - %s: %s\n' "Upload Architecture" "Presigned URLs, chunked/resumable uploads (tus/S3 multipart), and retry rules."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] Lifecycle-bound camera capture flow with permission handling."
  printf '%s\n' "2. [ ] EXIF-normalized, metadata-stripped image resizing pipeline."
  printf '%s\n' "3. [ ] Hardware-accelerated video transcoding and thumbnail generator."
  printf '%s\n' "4. [ ] Disk-streamed upload integration with temp-file cleanup."
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac
