#!/usr/bin/env python3
"""Daftarin/lepas hook tray ke ~/.claude/settings.json tanpa ganggu setting lain.
Usage: setup_hooks.py install <project_dir> | uninstall | --selftest
"""
import sys, json, os

SETTINGS = os.path.expanduser("~/.claude/settings.json")
EVENTS = {
    "UserPromptSubmit": "running",
    "Notification": "waiting_confirmation",
    "Stop": "done",
}
MARKER = "hook.py"  # penanda entry milik kita, biar idempotent

def _strip_ours(arr):
    out = []
    for grp in arr:
        hooks = [h for h in grp.get("hooks", []) if MARKER not in h.get("command", "")]
        if hooks:
            out.append({**grp, "hooks": hooks})
    return out

def apply_install(settings, project_dir, py="python3"):
    hooks = settings.setdefault("hooks", {})
    hook_path = os.path.join(project_dir, "hook.py")
    for event, status in EVENTS.items():
        cmd = f'"{py}" "{hook_path}" {status}'
        arr = _strip_ours(hooks.get(event, []))
        arr.append({"hooks": [{"type": "command", "command": cmd}]})
        hooks[event] = arr
    return settings

def apply_uninstall(settings):
    hooks = settings.get("hooks", {})
    for event in list(EVENTS):
        if event in hooks:
            cleaned = _strip_ours(hooks[event])
            if cleaned:
                hooks[event] = cleaned
            else:
                del hooks[event]
    if "hooks" in settings and not settings["hooks"]:
        del settings["hooks"]
    return settings

def load():
    try:
        with open(SETTINGS) as f:
            return json.load(f)
    except FileNotFoundError:
        return {}

def save(settings):
    os.makedirs(os.path.dirname(SETTINGS), exist_ok=True)
    with open(SETTINGS, "w") as f:
        json.dump(settings, f, indent=2)

def _selftest():
    s = {"hooks": {"Stop": [{"hooks": [{"type": "command", "command": "echo other"}]}]},
         "env": {"X": "1"}}
    apply_install(s, "/p")
    assert {"UserPromptSubmit", "Notification", "Stop"} <= set(s["hooks"])
    cmds = [h["command"] for g in s["hooks"]["Stop"] for h in g["hooks"]]
    assert "echo other" in cmds and any("hook.py" in c for c in cmds)
    apply_install(s, "/p")  # idempotent
    cmds = [h["command"] for g in s["hooks"]["Stop"] for h in g["hooks"]]
    assert sum("hook.py" in c for c in cmds) == 1, cmds
    apply_uninstall(s)
    assert "UserPromptSubmit" not in s.get("hooks", {})
    assert s["hooks"]["Stop"][0]["hooks"][0]["command"] == "echo other"
    assert s["env"] == {"X": "1"}
    print("selftest OK")

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "install":
        py = sys.argv[3] if len(sys.argv) > 3 else "python3"
        save(apply_install(load(), sys.argv[2], py))
    elif cmd == "uninstall":
        save(apply_uninstall(load()))
    elif cmd == "--selftest":
        _selftest()
    else:
        sys.exit("usage: setup_hooks.py install <dir> | uninstall | --selftest")
