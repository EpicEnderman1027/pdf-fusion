#!/usr/bin/env bash
set -euo pipefail
DATA="${XDG_DATA_HOME:-$HOME/.local/share}"
rm -f "$DATA/applications/pdf-fusion.desktop"
rm -rf "$DATA/applications/pdf-fusion"
rm -f "$DATA/icons/hicolor/scalable/apps/pdf-fusion.svg"
echo "Removed desktop launcher and packaged copy; source files and PDFs remain."
