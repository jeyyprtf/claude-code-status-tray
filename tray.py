#!/usr/bin/env python3
"""Tray monitor Claude Code. Baca ~/.cache/claude-status/state.json tiap POLL detik,
ganti warna icon, kirim notifikasi pas status berubah ke waiting_confirmation/done.
Cross-platform: Linux / macOS / Windows."""
import json, os, sys, time, shutil, subprocess
import pystray
from PIL import Image, ImageDraw

STATE = os.path.expanduser("~/.cache/claude-status/state.json")
POLL = 2  # detik

COLORS = {
    "idle": (128, 128, 128),
    "running": (240, 200, 0),
    "waiting_confirmation": (220, 40, 40),
    "done": (40, 180, 40),
}

def make_icon(color):
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    ImageDraw.Draw(img).ellipse((8, 8, 56, 56), fill=color)
    return img

ICONS = {k: make_icon(v) for k, v in COLORS.items()}

def read_state():
    try:
        with open(STATE) as f:
            return json.load(f)
    except Exception:
        return {"status": "idle", "project": "-"}

def notify(icon, title, body):
    if sys.platform == "darwin":  # macOS — json.dumps biar quoting aman
        script = f"display notification {json.dumps(body)} with title {json.dumps(title)}"
        subprocess.run(["osascript", "-e", script], check=False)
    elif sys.platform == "win32":  # balloon bawaan pystray
        try:
            icon.notify(body, title)
        except Exception:
            pass
    elif shutil.which("notify-send"):  # Linux
        subprocess.run(["notify-send", "-a", "Claude Code", title, body], check=False)
    else:
        try:
            icon.notify(body, title)
        except Exception:
            pass

def menu_text(_):
    s = read_state()
    return f"{s.get('status', 'idle')} — {s.get('project', '-')}"

def main():
    last_status = [None]

    icon = pystray.Icon(
        "claude-status",
        ICONS["idle"],
        menu=pystray.Menu(
            pystray.MenuItem(menu_text, None, enabled=False),
            pystray.MenuItem("Quit", lambda i: i.stop()),
        ),
    )

    def loop(icon):
        icon.visible = True
        while True:
            s = read_state()
            status = s.get("status", "idle")
            icon.icon = ICONS.get(status, ICONS["idle"])
            icon.title = f"Claude: {status} ({s.get('project', '-')})"
            if status != last_status[0] and status in ("waiting_confirmation", "done"):
                notify(icon, f"Claude Code: {status.replace('_', ' ')}", s.get("project", "-"))
            last_status[0] = status
            time.sleep(POLL)

    icon.run(loop)

if __name__ == "__main__":
    main()
