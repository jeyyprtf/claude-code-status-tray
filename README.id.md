# Claude Code Status Tray

[English](README.md) · **Bahasa Indonesia**

Indikator kecil di system tray yang nunjukin Claude Code lagi ngapain — biar kamu gak perlu bolak-balik buka terminal. **Jalan di Linux, macOS, dan Windows.**

| Status | Warna | Artinya |
|--------|-------|---------|
| idle | ⚪ abu-abu | gak ada yang jalan |
| running | 🟡 kuning | Claude lagi kerja |
| waiting confirmation | 🔴 merah | Claude butuh approval/input kamu |
| done | 🟢 hijau | Claude selesai |

Kirim notifikasi desktop pas status berubah ke **waiting confirmation** atau **done**.

## Cara kerja

[Hook](https://docs.claude.com/en/docs/claude-code/hooks) Claude Code nulis status terkini ke `~/.cache/claude-status/state.json`. App kecil pakai [pystray](https://pypi.org/project/pystray/) baca file itu tiap 2 detik dan update icon-nya. Jalanin Claude di beberapa terminal sekaligus? Status terakhir yang nulis menang — gak ada multi-session tracking.

```
UserPromptSubmit → running     Notification → waiting_confirmation     Stop → done
```

## Install

```bash
git clone https://github.com/<kamu>/claude-code-status-tray.git
cd claude-code-status-tray
python install.py        # pakai python3 di Linux/macOS
```

`install.py` bikin venv, install dependency, daftarin hook ke `~/.claude/settings.json` (di-merge — gak ngerusak setting lain), nambah autostart pas login sesuai OS, terus jalanin tray. **Restart sesi Claude Code setelahnya** biar hook kebaca.

### Catatan per-OS

- **Linux (GNOME):** install package sistem dulu, baru jalanin installer:
  ```bash
  sudo apt install libnotify-bin python3-gi gir1.2-ayatanaappindicator3-0.1
  ```
  Tray butuh extension **AppIndicator** — Ubuntu nyediain sebagai *"Ubuntu AppIndicators"* (aktifkan di app *Extensions*). GNOME polos: `sudo apt install gnome-shell-extension-appindicator`, terus logout-login. (KDE/XFCE gak perlu ini.)
- **macOS:** gak perlu package sistem — `pyobjc` keinstall otomatis ke venv. Notifikasi pakai `osascript`.
- **Windows:** gak ada yang perlu diinstall tambahan — tray dan notifikasi jalan langsung.

## Uninstall

```bash
python uninstall.py
```

Matiin tray, hapus autostart, lepas hook. Hapus folder-nya buat bersih total.

## Otak-atik

- `tray.py` — `COLORS` (status → RGB) dan `POLL` (detik antar baca)
- `hook.py` — apa yang ditulis tiap hook (stdlib murni, tanpa dep)

## Troubleshooting

- **Icon gak muncul di GNOME** → extension AppIndicator-nya mati (lihat catatan Linux).
- **Status gak berubah-ubah** → restart sesi Claude Code; pastiin `python setup_hooks.py --selftest` lolos dan `~/.claude/settings.json` punya tiga hook itu.
- **Log tray di Linux** → `tray.log` di folder project.

## Lisensi

MIT — lihat [LICENSE](LICENSE). Edit nama copyright-nya sebelum publish.
