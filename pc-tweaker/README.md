# PC Tweaker

A Windows optimization app with **155 toggleable tweaks** across 11 categories,
a fully animated UI, live-switchable background effects, and color theming.

There are **two ways to run it** — pick whichever you like:

## ⭐ Option A — `PC-Tweaker.hta`  (no install, recommended)

**Just double-click `PC-Tweaker.hta`.** It runs through `mshta.exe`, which is
built into every copy of Windows — so **no Python, no setup, nothing to install**.
It asks for administrator rights automatically.

This is the version with the amazing animated UI:

- **Live animated background** with **10 effects** you can switch on the fly:
  **Stars** (floating/twinkling), **Particles** (connected network), **Matrix** rain,
  **Snow**, **Bubbles**, **Aurora**, **Rain**, **Fireflies**, **Confetti**, or **None**.
- **8 accent colors** + a **custom hex color** box — the whole UI recolors instantly.
- **Speed / density sliders** and a **glow toggle**.
- An **animated intro splash** on launch.
- Your look is **saved automatically** to `%USERPROFILE%\PCTweaker\config.json`,
  so it's remembered next time.
- **One-click profiles** (chips under the search bar): 🎮 Gaming, 🔒 Privacy,
  🧹 Debloat, ⚡ Performance, ⭐ Safe essentials. A profile *selects* the relevant
  tweaks so you can review them, then hit Apply.
- Sidebar categories, instant search filter, custom toggle switches, risk badges,
  and a results screen with **✓ Applied / ✗ Failed** groups, a **Retry failed** button,
  and Copy-list.

Click **⚙ Customize look** (bottom-left) to change any of it.

## Option B — `.exe` with no install  (recommended if you want a real .exe)

Want a literal `PC-Tweaker.exe`? Double-click **`make-exe.bat`** on Windows. It uses
**IExpress**, which ships inside Windows (`C:\Windows\System32\iexpress.exe`) — so
again **no Python and nothing to download**. It wraps `PC-Tweaker.hta` into a
single `PC-Tweaker.exe` with the full animated UI.

> SmartScreen may warn the first time because the `.exe` is unsigned —
> choose **More info → Run anyway**.

## Option C — native tkinter `.exe`  (needs Python once, to build)

If you'd rather have a PyInstaller-compiled binary, run **`build.bat`** on a PC with
[Python](https://www.python.org/downloads/) installed. It produces
`dist\PC-Tweaker.exe` — the simpler tkinter UI (no animations).

## The 155 tweaks

| Category | Count |
|----------|-------|
| Privacy | 33 |
| Performance | 23 |
| Interface | 28 |
| Security | 15 |
| Services | 12 |
| Gaming | 11 |
| Network | 10 |
| Cleanup | 8 |
| Power | 6 |
| Updates | 5 |
| Debloat | 4 |

Run `python pc_tweaker.py --list` to print every tweak with its risk level.
Filter to the spicy ones in-app with the **⚠ High risk** category.

## FPS Benchmark (before vs after)

The app can measure **real in-game FPS** before and after your tweaks and show the
difference. It does this by driving **PresentMon** (Intel/Microsoft's free,
open-source frame-capture tool) — the app itself can't read a game's frames, no
script can, so it uses the same ETW-based method that real overlays use.

**One-time setup:** put `PresentMon.exe` next to `PC-Tweaker.hta`. Either:
- double-click **`get-presentmon.bat`** (downloads the latest PresentMon 1.x x64 and renames it), or
- grab it manually from <https://github.com/GameTechDev/PresentMon/releases> (the **1.x x64** build), rename to `PresentMon.exe`.

**How to use:**
1. Run the app **as admin** and start your game.
2. Click **📊 Benchmark FPS**. Type your game's process (e.g. `cs2.exe`) or click
   **Detect (4s)** and Alt-Tab to the game.
3. Click **Capture BEFORE** and play for the capture window (default 20s).
4. Apply your tweaks, reboot if needed, relaunch the game.
5. Click **Capture AFTER**.

You get a side-by-side table: **Average / 1% low / 0.1% low / Min / Max FPS**, with the
change and percentage for each, plus **before/after bar graphs** and a **history log**
(every capture is appended to `%USERPROFILE%\PCTweaker\bench\history.log`, and the panel
shows the last 10). "Open bench folder" opens that folder. (1% and 0.1% lows are the
stutter metrics that matter most for "smoothness".)

> Requires admin (PresentMon uses ETW), and the game must actually be rendering
> frames during the capture window.

### Risk levels

Tweaks are tagged and color-striped:

- **(no tag)** — safe, reversible, everyday tweaks.
- **medium** (amber) — changes real behavior; fine if you know what it does.
- **high** (red) — powerful stuff that lowers security or needs a reboot, e.g.
  *Disable Defender real-time protection*, *Disable Firewall*, *Disable UAC*,
  *Disable Core Isolation*, *Disable CPU mitigations*, *Disable automatic updates*.
  High-risk items are listed again in a confirmation box before anything runs.

## Safety

- **Admin elevation** on launch (UAC prompt). Many tweaks write to `HKLM`.
- **Automatic backup:** before applying, every registry key that will change is
  exported to `%USERPROFILE%\PCTweaker\backups\<timestamp>\`. Double-click a
  `.reg` file to roll that key back. (Even tweaks done via commands are scanned
  for registry paths and backed up.)
- **Revert** restores Windows defaults for every reversible tweak. Items marked
  **one-shot** (e.g. Flush DNS, SFC, Empty Recycle Bin) just run once.
- **Restore point** button creates a Windows System Restore point (needs System
  Protection enabled on C:).

## Notes

- Some tweaks need a **reboot/sign-out** to fully apply.
- A few are Windows-version specific (Win10 vs Win11) and no-op on the other.
- *Disable Defender real-time protection* may be blocked by **Tamper Protection** —
  turn that off in Windows Security first if you really want it.
- The *Cloudflare DNS* tweak assumes your adapter is named `Ethernet`; edit `tweaks.py`
  (then re-run `build_hta.py`) if yours differs.
- This changes **your own PC's settings** — read each tweak's description before toggling.

## Files

| File | Purpose |
|------|---------|
| `PC-Tweaker.hta` | **The app** — double-click to run (no install) |
| `make-exe.bat` | Wrap the `.hta` into `PC-Tweaker.exe` via built-in IExpress (no installs) |
| `get-presentmon.bat` | Download PresentMon so the FPS Benchmark works |
| `pc-tweaker.ico` / `.png` | App logo / window icon (keep the `.ico` next to the `.hta`) |
| `gen_icon.py` | Regenerates the logo (needs Pillow) |
| `tweaks.py` | All 155 tweak definitions (single source of truth) |
| `build_hta.py` | Regenerates `PC-Tweaker.hta` from `tweaks.py` |
| `pc_tweaker.py` | Optional Python/tkinter version of the app |
| `build.bat` | Optional: build `pc_tweaker.py` into a native `.exe` (needs Python) |
