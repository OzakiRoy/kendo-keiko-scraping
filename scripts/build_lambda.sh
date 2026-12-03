#!/usr/bin/env bash

set -euo pipefail

ROOT_DIR="$(
  cd "$(dirname "${BASH_SOURCE[0]}")/.."
  pwd
)"

BUILD_DIR="${ROOT_DIR}/build/lambda"
ZIP_PATH="${ROOT_DIR}/lambda_function.zip"

echo "[INFO] clean build directory"
rm -rf "${BUILD_DIR}" "${ZIP_PATH}"

mkdir -p "${BUILD_DIR}/data" "${BUILD_DIR}/public"
mkdir -p "${BUILD_DIR}/public/tools" "${BUILD_DIR}/public/assets/fonts"

echo "[INFO] install dependencies"
python -m pip install \
  --requirement "${ROOT_DIR}/requirements.txt" \
  --target "${BUILD_DIR}" \
  --quiet

# charset-normalizer の mypyc 拡張はビルド時のPythonマイナーバージョンに
# 依存する。純Python実装も同梱されているため、Lambda Python 3.12との
# 互換性を保つ目的で任意の高速化バイナリだけを除去する。
find "${BUILD_DIR}" -type f \
  \( -path '*/charset_normalizer/*.so' -o -name '*__mypyc*.so' \) \
  -delete

echo "[INFO] copy application files"
cp \
  "${ROOT_DIR}/export_events.py" \
  "${ROOT_DIR}/scrape_kendo_schedule.py" \
  "${ROOT_DIR}/lambda_function.py" \
  "${ROOT_DIR}/list_sources_handler.py" \
  "${ROOT_DIR}/scraper_worker_handler.py" \
  "${ROOT_DIR}/publisher_handler.py" \
  "${BUILD_DIR}/"

cp -R \
  "${ROOT_DIR}/kendo_keiko" \
  "${BUILD_DIR}/kendo_keiko"

cp \
  "${ROOT_DIR}/data/organizations.json" \
  "${ROOT_DIR}/data/manual_events.json" \
  "${BUILD_DIR}/data/"

cp \
  "${ROOT_DIR}/public/index.html" \
  "${ROOT_DIR}/public/favicon.svg" \
  "${ROOT_DIR}/public/favicon.ico" \
  "${ROOT_DIR}/public/favicon-32x32.png" \
  "${ROOT_DIR}/public/apple-touch-icon.png" \
  "${ROOT_DIR}/public/icon-192.png" \
  "${ROOT_DIR}/public/icon-512.png" \
  "${ROOT_DIR}/public/ogp.png" \
  "${ROOT_DIR}/public/site.webmanifest" \
  "${BUILD_DIR}/public/"

cp \
  "${ROOT_DIR}/public/tools/team-builder.html" \
  "${BUILD_DIR}/public/tools/"

cp \
  "${ROOT_DIR}/public/assets/site.css" \
  "${ROOT_DIR}/public/assets/hero-keiko.jpg" \
  "${ROOT_DIR}/public/assets/team-builder.css" \
  "${ROOT_DIR}/public/assets/team-builder.js" \
  "${ROOT_DIR}/public/assets/calendar.css" \
  "${ROOT_DIR}/public/assets/calendar-core.js" \
  "${ROOT_DIR}/public/assets/regional-calendar.js" \
  "${BUILD_DIR}/public/assets/"

cp "${ROOT_DIR}"/assets/fonts/web/*.woff2 "${BUILD_DIR}/public/assets/fonts/"

echo "[INFO] remove Python cache files"
find "${BUILD_DIR}" \
  -type d \
  -name '__pycache__' \
  -prune \
  -exec rm -rf {} +

find "${BUILD_DIR}" \
  -type f \
  \( -name '*.pyc' -o -name '*.pyo' \) \
  -delete

echo "[INFO] test imports from build directory"
(
  cd /tmp

  PYTHONPATH="${BUILD_DIR}" python - <<'PY'
import lambda_function
import list_sources_handler
import publisher_handler
import scraper_worker_handler
from kendo_keiko.manual_events import load_manual_events
from kendo_keiko.models import RawScrapedEvent, ScrapeResult
from kendo_keiko.scrapers.ajkf import scrape
from kendo_keiko.scrapers.saitama import scrape as scrape_saitama

from pathlib import Path
from kendo_keiko.static_site import render_listing_pages
from kendo_keiko.listing import listing_page_keys
import kendo_keiko
root = Path(kendo_keiko.__file__).resolve().parent.parent
pages = render_listing_pages((root / "public/index.html").read_text(), {"events": []})
assert set(pages) == set(listing_page_keys())
for key in ("area/kanto/index.html", "area/tokyo/index.html"):
    assert 'id="regional-data"' in pages[key]
print("[INFO] Lambda package imports and all listing templates: OK")
PY
)

echo "[INFO] remove cache files created by import test"
find "${BUILD_DIR}" \
  -type d \
  -name '__pycache__' \
  -prune \
  -exec rm -rf {} +

find "${BUILD_DIR}" \
  -type f \
  \( -name '*.pyc' -o -name '*.pyo' \) \
  -delete

echo "[INFO] create ZIP package"
(
  cd "${BUILD_DIR}"
  zip -qr "${ZIP_PATH}" .
)

echo "[INFO] verify ZIP contents"
required_files=(
  "lambda_function.py"
  "list_sources_handler.py"
  "scraper_worker_handler.py"
  "publisher_handler.py"
  "export_events.py"
  "scrape_kendo_schedule.py"
  "kendo_keiko/__init__.py"
  "kendo_keiko/models.py"
  "kendo_keiko/manual_events.py"
  "kendo_keiko/pipeline.py"
  "kendo_keiko/publication.py"
  "kendo_keiko/repository.py"
  "kendo_keiko/static_site.py"
  "kendo_keiko/listing.py"
  "kendo_keiko/regional.py"
  "kendo_keiko/templates/area.html"
  "kendo_keiko/worker.py"
  "kendo_keiko/scrapers/__init__.py"
  "kendo_keiko/scrapers/ajkf.py"
  "kendo_keiko/scrapers/common.py"
  "kendo_keiko/scrapers/kent.py"
  "kendo_keiko/scrapers/kanagawa.py"
  "kendo_keiko/scrapers/chibakenoukai.py"
  "kendo_keiko/scrapers/saitama.py"
  "kendo_keiko/scrapers/kenkyukai.py"
  "kendo_keiko/scrapers/kenbokukai.py"
  "kendo_keiko/scrapers/tokyo.py"
  "data/organizations.json"
  "data/manual_events.json"
  "public/index.html"
  "public/favicon.svg"
  "public/favicon.ico"
  "public/favicon-32x32.png"
  "public/apple-touch-icon.png"
  "public/icon-192.png"
  "public/icon-512.png"
  "public/ogp.png"
  "public/site.webmanifest"
  "public/tools/team-builder.html"
  "public/assets/site.css"
  "public/assets/hero-keiko.jpg"
  "public/assets/team-builder.css"
  "public/assets/team-builder.js"
  "public/assets/calendar.css"
  "public/assets/calendar-core.js"
  "public/assets/regional-calendar.js"
)

for font in "${ROOT_DIR}"/assets/fonts/web/*.woff2; do
  required_files+=("public/assets/fonts/$(basename "${font}")")
done

ZIP_CONTENTS_FILE="$(mktemp)"
trap 'rm -f "${ZIP_CONTENTS_FILE}"' EXIT

unzip -Z1 "${ZIP_PATH}" > "${ZIP_CONTENTS_FILE}"

for required_file in "${required_files[@]}"; do
  if ! grep -Fxq "${required_file}" "${ZIP_CONTENTS_FILE}"; then
    echo "[ERROR] missing from ZIP: ${required_file}" >&2
    exit 1
  fi
done

if grep -Eq '\.(pyc|pyo)$' "${ZIP_CONTENTS_FILE}"; then
  echo "[ERROR] Python cache file found in ZIP" >&2
  grep -E '\.(pyc|pyo)$' "${ZIP_CONTENTS_FILE}" >&2
  exit 1
fi

if grep -Eq '(^|/)(\.venv|browsers|browser-libs|browser-debs|playwright|pyee|greenlet|PIL)(/|[-.])|(^|/)requirements-(dev|story)\.txt$' "${ZIP_CONTENTS_FILE}"; then
  echo "[ERROR] development-only dependency found in ZIP" >&2
  exit 1
fi

echo "[INFO] created: ${ZIP_PATH}"
ls -lh "${ZIP_PATH}"
