#!/usr/bin/env python3
"""Cross-platform installer (Linux / macOS / Windows): venv + deps, daftarin hook
Claude Code, autostart, jalanin tray. Jalankan: python install.py"""
import os, sys, shutil, subprocess, platform

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import setup_hooks

IS_WIN = os.name == "nt"
IS_MAC = sys.platform == "darwin"
IS_LINUX = sys.platform.startswith("linux")
VENV = os.path.join(HERE, "venv")
TRAY = os.path.join(HERE, "tray.py")

def venv_python(name="python"):
    return os.path.join(VENV, "Scripts", name + ".exe") if IS_WIN \
        else os.path.join(VENV, "bin", "python")

def run(cmd):
    print("  $", " ".join(cmd))
    subprocess.run(cmd, check=True)

def check_linux_deps():
    miss = []
    if not shutil.which("notify-send"):
        miss.append("libnotify-bin")
    try:
        subprocess.run([sys.executable, "-c",
                        "import gi; gi.require_version('AyatanaAppIndicator3','0.1')"],
                       check=True, capture_output=True)
    except Exception:
        miss += ["python3-gi", "gir1.2-ayatanaappindicator3-0.1"]
    if miss:
        sys.exit("!! Package sistem kurang. Jalankan dulu:\n   sudo apt install " + " ".join(miss))

def make_venv():
    args = [sys.executable, "-m", "venv"]
    if IS_LINUX:
        args.append("--system-site-packages")  # biar pystray nemu gi/appindicator
    args.append(VENV)
    run(args)
    py = venv_python()
    run([py, "-m", "pip", "install", "-q", "--upgrade", "pip"])
    run([py, "-m", "pip", "install", "-q", "-r", os.path.join(HERE, "requirements.txt")])

def autostart():
    py = venv_python()
    if IS_LINUX:
        d = os.path.expanduser("~/.config/autostart")
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "claude-status-tray.desktop"), "w") as f:
            f.write("[Desktop Entry]\nType=Application\nName=Claude Code Status Tray\n"
                    f"Exec={py} {TRAY}\nX-GNOME-Autostart-enabled=true\nNoDisplay=true\n")
    elif IS_MAC:
        d = os.path.expanduser("~/Library/LaunchAgents")
        os.makedirs(d, exist_ok=True)
        plist = os.path.join(d, "com.claude.statustray.plist")
        with open(plist, "w") as f:
            f.write('<?xml version="1.0" encoding="UTF-8"?>\n'
                    '<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" '
                    '"http://www.apple.com/DTDs/PropertyList-1.0.dtd">\n'
                    '<plist version="1.0"><dict>\n'
                    '  <key>Label</key><string>com.claude.statustray</string>\n'
                    '  <key>ProgramArguments</key><array>'
                    f'<string>{py}</string><string>{TRAY}</string></array>\n'
                    '  <key>RunAtLoad</key><true/>\n'
                    '</dict></plist>\n')
        subprocess.run(["launchctl", "unload", plist], capture_output=True)
        subprocess.run(["launchctl", "load", plist], capture_output=True)
    else:  # Windows: .bat di folder Startup, pakai pythonw biar gak ada console
        startup = os.path.join(os.environ["APPDATA"],
                               "Microsoft", "Windows", "Start Menu", "Programs", "Startup")
        with open(os.path.join(startup, "claude-status-tray.bat"), "w") as f:
            f.write(f'@start "" "{venv_python("pythonw")}" "{TRAY}"\n')

def start_tray():
    if IS_WIN:
        subprocess.Popen([venv_python("pythonw"), TRAY],
                         creationflags=0x00000008, close_fds=True)  # DETACHED_PROCESS
    else:
        subprocess.run(["pkill", "-f", "[t]ray.py"], capture_output=True)  # best-effort dedup
        log = open(os.path.join(HERE, "tray.log"), "ab")
        subprocess.Popen([venv_python(), TRAY], stdout=log,
                         stderr=subprocess.STDOUT, start_new_session=True)

def main():
    print(f"Claude Code Status Tray — installer ({platform.system()})")
    if IS_LINUX:
        check_linux_deps()
    print("==> venv + deps");                 make_venv()
    print("==> daftarin hook (settings.json)"); setup_hooks.save(
        setup_hooks.apply_install(setup_hooks.load(), HERE, venv_python()))
    print("==> autostart");                    autostart()
    print("==> start tray");                   start_tray()
    print("Selesai. Restart sesi Claude Code biar hook kebaca.")

if __name__ == "__main__":
    main()
