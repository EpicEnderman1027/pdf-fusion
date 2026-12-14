#!/usr/bin/env bash
set -euo pipefail
APP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BUNDLE="$APP_DIR/dist/PDF-Fusion"
DATA="${XDG_DATA_HOME:-$HOME/.local/share}"
TARGET="$DATA/applications/pdf-fusion"
if [[ ! -x "$BUNDLE/PDF-Fusion" ]]; then echo "Run ./build_linux.sh first."; exit 1; fi
mkdir -p "$DATA/applications" "$DATA/icons/hicolor/scalable/apps"
rm -rf "$TARGET"
cp -a "$BUNDLE" "$TARGET"
install -m 644 "$APP_DIR/assets/pdf-fusion.svg" "$DATA/icons/hicolor/scalable/apps/pdf-fusion.svg"
cat > "$DATA/applications/pdf-fusion.desktop" <<EOF
[Desktop Entry]
Version=1.0
Type=Application
Name=PDF Fusion
Comment=Merge, split, rotate and manage PDF pages
Exec=$TARGET/PDF-Fusion
Icon=pdf-fusion
Terminal=false
Categories=Office;Utility;
StartupNotify=true
EOF
chmod 644 "$DATA/applications/pdf-fusion.desktop"
echo "Packaged app installed. Search PDF Fusion in the Cinnamon menu."
