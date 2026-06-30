#!/usr/bin/env python3
"""Dipanggil oleh hook Claude Code. Nulis status terkini ke state.json.
Usage: python3 hook.py <status>   (status: running|waiting_confirmation|done|idle)
Baca cwd dari JSON stdin yang dikirim Claude Code."""
import sys, json, os, time

status = sys.argv[1] if len(sys.argv) > 1 else "idle"

try:
    data = json.load(sys.stdin)
except Exception:
    data = {}

cwd = data.get("cwd") or os.getcwd()
project = os.path.basename(cwd.rstrip("/")) or cwd

d = os.path.expanduser("~/.cache/claude-status")
os.makedirs(d, exist_ok=True)
with open(os.path.join(d, "state.json"), "w") as f:
    json.dump({"status": status, "project": project, "cwd": cwd, "ts": time.time()}, f)
