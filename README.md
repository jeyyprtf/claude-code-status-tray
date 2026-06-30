# Claude Code Status Tray

A tiny system-tray indicator for Ubuntu that shows what Claude Code is doing — so you don't have to keep flipping back to the terminal.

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

## Requirements

- Ubuntu / GNOME (or any desktop with a system tray)
- Python 3, plus these system packages:

```bash
sudo apt install libnotify-bin python3-gi gir1.2-ayatanaappindicator3-0.1
```

> **GNOME only:** the tray needs the **AppIndicator** extension. Ubuntu ships it as *"Ubuntu AppIndicators"* — enable it in the *Extensions* app. On vanilla GNOME install `gnome-shell-extension-appindicator` and log out/in. (KDE/XFCE need none of this.)

## Install

```bash
git clone https://github.com/<you>/claude-code-status-tray.git
cd claude-code-status-tray
./install.sh
```

`install.sh` creates a venv, installs `pystray`/`Pillow`, registers the hooks in `~/.claude/settings.json` (merges — won't touch your other settings), adds a login autostart entry, and starts the tray. Restart your Claude Code session afterwards so the hooks load.

## Uninstall

```bash
./uninstall.sh
```

Removes the hooks and autostart entry and stops the tray. Delete the folder to finish.

## Customize

Everything lives in two small files:

- `tray.py` — `COLORS` (status → RGB) and `POLL` (seconds between reads)
- `hook.py` — what each hook writes (pure stdlib, no deps)

## Troubleshooting

- **No icon on GNOME** → the AppIndicator extension is off (see Requirements).
- **Status never changes** → restart your Claude Code session; check `python3 setup_hooks.py --selftest` and that `~/.claude/settings.json` has the three hooks.
- **Tray logs** → `/tmp/claude-tray.log`.

## License

MIT — see [LICENSE](LICENSE). Edit the copyright name before publishing.
