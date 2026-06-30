#!/usr/bin/env bash
# Plug-and-play installer: venv + deps, daftarin hook, autostart, jalanin tray.
set -euo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PY="$DIR/venv/bin/python"

echo "==> cek dependency sistem"
MISSING=""
command -v notify-send >/dev/null || MISSING="$MISSING libnotify-bin"
python3 -c "import gi; gi.require_version('AyatanaAppIndicator3','0.1')" 2>/dev/null \
  || MISSING="$MISSING python3-gi gir1.2-ayatanaappindicator3-0.1"
if [ -n "$MISSING" ]; then
  echo "!! Package sistem kurang. Install dulu, lalu jalanin ulang:"
  echo "   sudo apt install$MISSING"
  exit 1
fi

echo "==> venv + python deps"
python3 -m venv --system-site-packages "$DIR/venv"
"$DIR/venv/bin/pip" install -q --upgrade pip
"$DIR/venv/bin/pip" install -q -r "$DIR/requirements.txt"

echo "==> daftarin hook ke ~/.claude/settings.json"
python3 "$DIR/setup_hooks.py" install "$DIR"

echo "==> bikin autostart entry"
mkdir -p ~/.config/autostart
cat > ~/.config/autostart/claude-status-tray.desktop <<EOF
[Desktop Entry]
Type=Application
Name=Claude Code Status Tray
Exec=$PY $DIR/tray.py
X-GNOME-Autostart-enabled=true
NoDisplay=true
EOF

echo "==> (re)start tray"
pkill -f "[t]ray.py" 2>/dev/null || true
nohup "$PY" "$DIR/tray.py" >/tmp/claude-tray.log 2>&1 &

echo "Selesai. Icon harusnya muncul di tray. Restart sesi Claude Code biar hook kebaca."
