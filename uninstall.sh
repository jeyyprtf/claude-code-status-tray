#!/usr/bin/env bash
# Lepas hook, hapus autostart, matiin tray. venv & repo gak dihapus.
set -euo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

pkill -f "[t]ray.py" 2>/dev/null || true
rm -f ~/.config/autostart/claude-status-tray.desktop
python3 "$DIR/setup_hooks.py" uninstall

echo "Dilepas. Hapus folder repo + venv manual kalau mau bersih total."
