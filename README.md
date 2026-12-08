<p align="center">
  <img src="assets/rl_pulse_shield.png" alt="RL Live Dashboard Logo" width="110" />
</p>

<h1 align="center">Rocket League Live Dashboard</h1>

<p align="center">
  <strong>Real-time MMR, rank icons, session win/loss stats, MMR graph &amp; live scoreboard for your 2nd monitor.</strong><br />
  100% Easy Anti-Cheat safe &middot; No BakkesMod or memory injection required.
</p>

<p align="center">
  <a href="https://github.com/Phiillaah/rl-live-dashboard/releases/latest">
    <img src="https://img.shields.io/badge/Download-Windows%20Installer-f43f5e?style=for-the-badge&logo=windows" alt="Download Windows Installer" />
  </a>
  <a href="https://rl-dashboard.phlnet.de">
    <img src="https://img.shields.io/badge/Website-rl--dashboard.phlnet.de-7c3aed?style=for-the-badge" alt="Download Website" />
  </a>
  <img src="https://img.shields.io/badge/Anti--Cheat-100%25%20EAC%20Safe-22c55e?style=for-the-badge" alt="100% EAC Safe" />
</p>

---

<p align="center">
  <img src="docs/screenshot-dashboard.png" alt="Rocket League Live Dashboard Screenshot" width="100%" />
</p>

## Features

- **100% Easy Anti-Cheat Safe:** Uses only Rocket League's built-in local Game Data API (`TAStatsAPI.ini` on `127.0.0.1:49123`) — no DLL injection, no memory reading, no game file modifications.
- **Automatic Mode Detection:** Automatically detects `1v1`, `2v2`, `3v3`, `Hoops`, `Rumble`, `Dropshot`, `Snowday`, and `Tournaments` and switches to the matching rank thresholds & session stats.
- **Live Match Telemetry:** Real-time scoreboard for both teams (points, goals, assists, saves, shots, demos, boost), match clock, overtime indicator, arena, ball speed (`km/h`), and live boost bar.
- **Session Tracking & MMR Graph:** Automatically counts wins & losses (including forfeits), tracks win/loss streaks, averages per game, daily match history, and plots a live session MMR curve.
- **Coach / Strengths & Weaknesses (`v1.1.0`):** Analyzes live match telemetry (shooting accuracy, defense, boost management, speed/momentum, aerial time & ball presence) into a 6-axis radar chart with concrete improvement tips.
- **Career & Season Peaks (`v1.1.0`):** Automatically tracks your highest rank & peak MMR per mode and archives finished seasons so you can compare your last season against the current one.
- **Zero-Hassle Setup & Seamless Updates:** Automatically enables `TAStatsAPI.ini` on first launch, includes a multilingual Windows installer (13 languages), optional Windows autostart, and preserves your existing MMR, graph, and career data across updates.

---

## Download & Installation (Windows 10 / 11)

1. Download **`RL_Live_Dashboard_Setup.exe`** from [GitHub Releases](https://github.com/Phiillaah/rl-live-dashboard/releases/latest) or [rl-dashboard.phlnet.de](https://rl-dashboard.phlnet.de).
2. Run the installer (no admin rights and no Python required).
   > **Note about Windows SmartScreen:** Because this is a free, private community project without a paid Microsoft code-signing certificate, Windows may show *"Windows protected your PC"* once. Click **More info** &rarr; **Run anyway**.
3. On the **first launch**, enter your current MMR once for `2v2`, `3v3`, and `1v1` (your player name can be left blank — it is auto-detected in your first match).
4. If Rocket League was already running during setup, restart the game once so it loads `TAStatsAPI.ini`.

---

## Build from Source

```bash
pip install -r requirements.txt
python app.py
```

To build the standalone `.exe` and Windows installer (requires [Inno Setup 6](https://jrsoftware.org/isinfo.php)):

```powershell
python -m PyInstaller --noconfirm --onefile --windowed `
  --name "RL_Live_Dashboard" `
  --icon "assets\app.ico" `
  --add-data "ui;ui" `
  --add-data "assets\ranks;assets\ranks" `
  --hidden-import "webview.platforms.edgechromium" `
  --hidden-import "webview.platforms.winforms" `
  --hidden-import "clr" `
  app.py

iscc installer.iss
```

---

## Disclaimer

This is an unofficial, free, non-commercial fan project. It is not affiliated with, endorsed, sponsored, or specifically approved by Psyonix or Epic Games. Rocket League and all related marks and rank icons are trademarks of Psyonix LLC.
