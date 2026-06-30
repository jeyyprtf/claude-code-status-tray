# Claude Code Status Tray

**English** · [Bahasa Indonesia](README.id.md)

A tiny system-tray indicator that shows what Claude Code is doing — so you don't have to keep flipping back to the terminal. **Works on Linux, macOS, and Windows.**

| Status | Color | Meaning |
|--------|-------|---------|
| idle | ⚪ grey | nothing running |
| running | 🟡 yellow | Claude is working |
| waiting confirmation | 🔴 red | Claude needs your approval/input |
| done | 🟢 green | Claude finished |

Sends a desktop notification when it switches to **waiting confirmation** or **done**.

## How it works

Claude Code [hooks](https://docs.claude.com/en/docs/claude-code/hooks) write the current status to `~/.cache/claude-status/state.json`. A small [pystray](https://pypi.org/project/pystray/) app polls that file every 2s and updates the icon. Run Claude in several terminals at once? Latest write wins — no multi-session tracking.

```
UserPromptSubmit → running     Notification → waiting_confirmation     Stop → done
```

## Install

```bash
git clone https://github.com/<you>/claude-code-status-tray.git
cd claude-code-status-tray
python install.py        # use python3 on Linux/macOS
```

`install.py` creates a venv, installs deps, registers the hooks in `~/.claude/settings.json` (merges — won't touch your other settings), adds a login autostart entry for your OS, and starts the tray. **Restart your Claude Code session afterwards** so the hooks load.

### Per-OS notes

- **Linux (GNOME):** first install the system packages, then run the installer:
  ```bash
  sudo apt install libnotify-bin python3-gi gir1.2-ayatanaappindicator3-0.1
  ```
  The tray needs the **AppIndicator** extension — Ubuntu ships it as *"Ubuntu AppIndicators"* (enable in the *Extensions* app). Vanilla GNOME: `sudo apt install gnome-shell-extension-appindicator`, then log out/in. (KDE/XFCE need none of this.)
- **macOS:** no system packages needed — `pyobjc` is installed into the venv automatically. Notifications use `osascript`.
- **Windows:** nothing extra to install — the tray and notifications work out of the box.

## Uninstall

```bash
python uninstall.py
```

Stops the tray, removes the autostart entry, and unregisters the hooks. Delete the folder to finish.

## Customize

- `tray.py` — `COLORS` (status → RGB) and `POLL` (seconds between reads)
- `hook.py` — what each hook writes (pure stdlib, no deps)

## Troubleshooting

- **No icon on GNOME** → the AppIndicator extension is off (see Linux notes).
- **Status never changes** → restart your Claude Code session; verify `python setup_hooks.py --selftest` passes and `~/.claude/settings.json` has the three hooks.
- **Linux tray logs** → `tray.log` in the project folder.

## License

MIT — see [LICENSE](LICENSE). Edit the copyright name before publishing.
