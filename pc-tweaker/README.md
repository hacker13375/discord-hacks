# PC Tweaker

A lightweight Windows optimization utility with **120 toggleable tweaks** across
9 categories, a dark tabbed UI, automatic registry backups, and one-click revert.

Built with nothing but Python's standard library (`tkinter`), so the compiled
`.exe` is small and dependency-free.

## Categories (120 tweaks)

| Category | Count | Examples |
|----------|-------|----------|
| Privacy | 30 | Disable telemetry, advertising ID, Cortana, suggested content, consumer features |
| Performance | 16 | Best-performance visuals, zero menu delay, foreground priority, disable background apps |
| Services | 12 | Disable SysMain, DiagTrack, Xbox services, Remote Registry, Error Reporting |
| Gaming | 11 | Game Mode, disable Game DVR, HAGS, network throttling off, games task priority |
| Interface | 21 | Show file extensions, dark mode, classic right-click menu, left-align taskbar |
| Security | 8 | Disable AutoRun, raise UAC, disable SMBv1, Controlled Folder Access, disable LLMNR |
| Network | 8 | Disable update P2P, raise user ports, Cloudflare DNS, flush DNS, reset Winsock |
| Power | 6 | High/Ultimate performance plan, disable hibernation & Fast Startup |
| Cleanup | 8 | Clear temp, empty Recycle Bin, clear Update cache, SFC, DISM |

Run `python pc_tweaker.py --list` to print every tweak.

## How to build the .exe (on Windows)

1. Install [Python 3.8+](https://www.python.org/downloads/) and tick **"Add Python to PATH"**.
2. Double-click **`build.bat`** (or run it in a terminal).
3. Your app appears at `dist\PC-Tweaker.exe` — a single portable file.

Or run it without building:

```bat
python pc_tweaker.py
```

## How it works / safety

- **Admin elevation:** the app requests administrator rights on launch (UAC prompt).
  Many tweaks write to `HKLM`, which needs admin.
- **Automatic backup:** before applying anything, every registry key it will touch is
  exported to `%USERPROFILE%\PCTweaker\backups\<timestamp>\`. To undo a registry change,
  double-click the matching `.reg` file.
- **Revert:** every reversible tweak restores the Windows default. Items marked
  **[one-shot]** (e.g. "Flush DNS", "SFC scan") just run once and have no revert.
- **Restore point:** the "Restore point" button creates a Windows System Restore point
  (needs System Protection enabled on C:).
- **Risk labels:** tweaks are tagged `medium` / `high` risk where relevant and shown with a
  coloured strip. High-risk items (e.g. disabling SmartScreen) are called out again before applying.
- **Log:** actions are written to `%USERPROFILE%\PCTweaker\pctweaker.log`.

## Notes

- Some tweaks need a **reboot or sign-out** to take full effect (explorer/UI, services, HAGS).
- A few tweaks are Windows-version specific (Win10 vs Win11) and simply do nothing on the other.
- The "Cloudflare DNS" tweak assumes your adapter is named `Ethernet`; edit `tweaks.py` if yours differs.
- This tool changes **your own PC's settings**. Review what each toggle does — the description is on every row.

## Files

| File | Purpose |
|------|---------|
| `pc_tweaker.py` | Main app: GUI, apply/revert engine, backups, elevation |
| `tweaks.py` | All 120 tweak definitions (easy to edit/extend) |
| `build.bat` | One-click PyInstaller build script |
