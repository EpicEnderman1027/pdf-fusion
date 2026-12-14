#!/usr/bin/env bash
set -euo pipefail
APP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
sudo apt update
sudo apt install -y python3 python3-venv python3-pip python3-tk
python3 -m venv "$APP_DIR/.venv"
"$APP_DIR/.venv/bin/python" -m pip install --upgrade pip
"$APP_DIR/.venv/bin/pip" install -r "$APP_DIR/requirements.txt"
DATA="${XDG_DATA_HOME:-$HOME/.local/share}"
mkdir -p "$DATA/applications" "$DATA/icons/hicolor/scalable/apps"
install -m 644 "$APP_DIR/assets/pdf-fusion.svg" "$DATA/icons/hicolor/scalable/apps/pdf-fusion.svg"
python3 - "$APP_DIR" "$DATA/applications/pdf-fusion.desktop" <<'PY'
import pathlib, sys
app = pathlib.Path(sys.argv[1]).resolve()
launcher = str(app / "run.sh").replace("\\\\", "\\\\\\\\").replace(" ", "\\\\ ")
pathlib.Path(sys.argv[2]).write_text(f"""[Desktop Entry]
Version=1.0
Type=Application
Name=PDF Fusion
Comment=Merge, split, rotate and manage PDF pages
Exec={launcher}
Icon=pdf-fusion
Terminal=false
Categories=Office;Utility;
StartupNotify=true
""")
PY
chmod 644 "$DATA/applications/pdf-fusion.desktop"
echo "Installed. Search for PDF Fusion in the Cinnamon menu, or run ./run.sh."
