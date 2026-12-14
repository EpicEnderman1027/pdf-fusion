#!/usr/bin/env bash
set -euo pipefail
APP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$APP_DIR"
if [[ ! -x .venv/bin/python ]]; then echo "Run ./install_mint.sh first."; exit 1; fi
source .venv/bin/activate
python -m pip install --upgrade pyinstaller
rm -rf build dist
pyinstaller --noconfirm --clean --windowed --onedir --name PDF-Fusion \
  --collect-all tkinterdnd2 --collect-all fitz pdf_fusion.py
echo "Build created at dist/PDF-Fusion/PDF-Fusion"
