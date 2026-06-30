#!/usr/bin/env python3
"""Cross-platform uninstaller: matiin tray, hapus autostart, lepas hook. Jalankan: python uninstall.py"""
import os, sys, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import setup_hooks

IS_WIN = os.name == "nt"
IS_MAC = sys.platform == "darwin"

def stop_tray():
    if IS_WIN:
        subprocess.run(["taskkill", "/F", "/IM", "pythonw.exe"], capture_output=True)
    else:
        subprocess.run(["pkill", "-f", "[t]ray.py"], capture_output=True)

def remove_autostart():
    if sys.platform.startswith("linux"):
        f = os.path.expanduser("~/.config/autostart/claude-status-tray.desktop")
    elif IS_MAC:
        f = os.path.expanduser("~/Library/LaunchAgents/com.claude.statustray.plist")
        subprocess.run(["launchctl", "unload", f], capture_output=True)
    else:
        f = os.path.join(os.environ["APPDATA"], "Microsoft", "Windows",
                         "Start Menu", "Programs", "Startup", "claude-status-tray.bat")
    try:
        os.remove(f)
    except FileNotFoundError:
        pass

stop_tray()
remove_autostart()
setup_hooks.save(setup_hooks.apply_uninstall(setup_hooks.load()))
print("Dilepas. Hapus folder repo + venv manual kalau mau bersih total.")
