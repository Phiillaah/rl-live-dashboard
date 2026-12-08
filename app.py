"""
Rocket League Live Dashboard v1.1.0 – Desktop App (.exe)
100 % Easy-Anti-Cheat-sicher: nutzt ausschließlich Rocket Leagues offizielle
lokale Game Data API (TAStatsAPI.ini -> 127.0.0.1:49123).

Neu in v1.1.0:
- Coach / Stärken- & Schwächen-Analyse (Shooting, Defense, Boost-Management,
  Tempo, Luftspiel, Ballbeteiligung) aus echten Live-Telemetrie-Daten
- Karriere & Saison-Peaks: Automatisches Speichern des höchsten Rangs & Peak-MMR
  pro Modus & Saison + Saison-Archiv (aktuelle Saison -> nächste Saison)
"""

import datetime
import http.server
import json
import os
import re
import socket
import socketserver
import sys
import threading
import time
import urllib.parse
import winreg
from pathlib import Path

import webview

APP_VERSION = "1.1.0"
RL_HOST = "127.0.0.1"
RL_PORT = 49123

if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
    RES_DIR = Path(sys._MEIPASS)
else:
    RES_DIR = Path(__file__).parent

UI_DIR = RES_DIR / "ui"
RANKS_DIR = RES_DIR / "assets" / "ranks"

APPDATA_DIR = Path(os.environ.get("APPDATA", str(Path.home()))) / "RL_Live_Dashboard"
APPDATA_DIR.mkdir(parents=True, exist_ok=True)
STATE_FILE = APPDATA_DIR / "state.json"

PLAYLIST_MAP = {
    10: "1v1",
    11: "2v2",
    13: "3v3",
    27: "hoops",
    28: "rumble",
    29: "dropshot",
    30: "snowday",
    34: "tournament",
}

MODE_LABELS = {
    "1v1": "1v1 Duel",
    "2v2": "2v2 Doubles",
    "3v3": "3v3 Standard",
    "hoops": "Hoops",
    "rumble": "Rumble",
    "dropshot": "Dropshot",
    "snowday": "Snowday",
    "tournament": "Turnier",
}

ARENA_NAMES = {
    "Stadium_P": "DFH Stadium",
    "Stadium_Foggy_P": "DFH Stadium (Stormy)",
    "Stadium_Race_Day_P": "DFH Stadium (Day)",
    "EuroStadium_P": "Mannfield",
    "EuroStadium_Night_P": "Mannfield (Night)",
    "EuroStadium_Rainy_P": "Mannfield (Stormy)",
    "EuroStadium_Snowy_P": "Mannfield (Snowy)",
    "Park_P": "Beckwith Park",
    "Park_Night_P": "Beckwith Park (Midnight)",
    "Park_Rainy_P": "Beckwith Park (Stormy)",
    "TrainStation_P": "Urban Central",
    "TrainStation_Night_P": "Urban Central (Night)",
    "UtopiaStadium_P": "Utopia Coliseum",
    "UtopiaStadium_Dusk_P": "Utopia Coliseum (Dusk)",
    "Wasteland_s_P": "Wasteland",
    "NeoTokyo_Standard_P": "Neo Tokyo",
    "Underwater_P": "Aquadome",
    "ARC_Standard_P": "Starbase ARC",
    "CS_P": "Champions Field",
    "CS_Day_P": "Champions Field (Day)",
    "Farm_P": "Farmstead",
    "Beach_P": "Salty Shores",
    "HoopsStadium_P": "Dunk House",
}

THRESHOLDS_STANDARD = [
    (0,    1,  "Bronze I", "#cd7f32"),
    (175,  2,  "Bronze II", "#cd7f32"),
    (235,  3,  "Bronze III", "#cd7f32"),
    (295,  4,  "Silver I", "#c0ccda"),
    (355,  5,  "Silver II", "#c0ccda"),
    (415,  6,  "Silver III", "#c0ccda"),
    (475,  7,  "Gold I", "#f5be28"),
    (535,  8,  "Gold II", "#f5be28"),
    (595,  9,  "Gold III", "#f5be28"),
    (655,  10, "Platinum I", "#38d2e1"),
    (715,  11, "Platinum II", "#38d2e1"),
    (775,  12, "Platinum III", "#38d2e1"),
    (835,  13, "Diamond I", "#3a8cff"),
    (915,  14, "Diamond II", "#3a8cff"),
    (995,  15, "Diamond III", "#3a8cff"),
    (1075, 16, "Champion I", "#c064ff"),
    (1195, 17, "Champion II", "#c064ff"),
    (1315, 18, "Champion III", "#c064ff"),
    (1435, 19, "Grand Champion I", "#f52d4b"),
    (1575, 20, "Grand Champion II", "#f52d4b"),
    (1715, 21, "Grand Champion III", "#f52d4b"),
    (1875, 22, "Supersonic Legend", "#e8d5ff"),
]

THRESHOLDS_1V1 = [
    (0,    1,  "Bronze I", "#cd7f32"),
    (175,  2,  "Bronze II", "#cd7f32"),
    (235,  3,  "Bronze III", "#cd7f32"),
    (295,  4,  "Silver I", "#c0ccda"),
    (355,  5,  "Silver II", "#c0ccda"),
    (415,  6,  "Silver III", "#c0ccda"),
    (475,  7,  "Gold I", "#f5be28"),
    (535,  8,  "Gold II", "#f5be28"),
    (595,  9,  "Gold III", "#f5be28"),
    (655,  10, "Platinum I", "#38d2e1"),
    (715,  11, "Platinum II", "#38d2e1"),
    (775,  12, "Platinum III", "#38d2e1"),
    (815,  13, "Diamond I", "#3a8cff"),
    (875,  14, "Diamond II", "#3a8cff"),
    (935,  15, "Diamond III", "#3a8cff"),
    (995,  16, "Champion I", "#c064ff"),
    (1055, 17, "Champion II", "#c064ff"),
    (1115, 18, "Champion III", "#c064ff"),
    (1175, 19, "Grand Champion I", "#f52d4b"),
    (1235, 20, "Grand Champion II", "#f52d4b"),
    (1295, 21, "Grand Champion III", "#f52d4b"),
    (1355, 22, "Supersonic Legend", "#e8d5ff"),
]

THRESHOLDS_EXTRA = [
    (0,    1,  "Bronze I", "#cd7f32"),
    (175,  2,  "Bronze II", "#cd7f32"),
    (235,  3,  "Bronze III", "#cd7f32"),
    (295,  4,  "Silver I", "#c0ccda"),
    (355,  5,  "Silver II", "#c0ccda"),
    (415,  6,  "Silver III", "#c0ccda"),
    (475,  7,  "Gold I", "#f5be28"),
    (535,  8,  "Gold II", "#f5be28"),
    (595,  9,  "Gold III", "#f5be28"),
    (635,  10, "Platinum I", "#38d2e1"),
    (695,  11, "Platinum II", "#38d2e1"),
    (755,  12, "Platinum III", "#38d2e1"),
    (815,  13, "Diamond I", "#3a8cff"),
    (875,  14, "Diamond II", "#3a8cff"),
    (935,  15, "Diamond III", "#3a8cff"),
    (995,  16, "Champion I", "#c064ff"),
    (1055, 17, "Champion II", "#c064ff"),
    (1115, 18, "Champion III", "#c064ff"),
    (1175, 19, "Grand Champion I", "#f52d4b"),
    (1235, 20, "Grand Champion II", "#f52d4b"),
    (1295, 21, "Grand Champion III", "#f52d4b"),
    (1355, 22, "Supersonic Legend", "#e8d5ff"),
]


def get_documents_dirs() -> list[Path]:
    dirs = []
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Explorer\Shell Folders") as k:
            val, _ = winreg.QueryValueEx(k, "Personal")
            if val:
                dirs.append(Path(val))
    except Exception:
        pass
    home = Path.home()
    for rel in ["Documents", "Dokumente", r"OneDrive\Documents", r"OneDrive\Dokumente"]:
        p = home / rel
        if p not in dirs:
            dirs.append(p)
    return dirs


def ensure_rl_stats_api() -> str:
    found_any = False
    activated_now = False
    already_active = False

    for doc_dir in get_documents_dirs():
        cfg_dir = doc_dir / "My Games" / "Rocket League" / "TAGame" / "Config"
        if not cfg_dir.exists():
            continue
        found_any = True
        ini_path = cfg_dir / "TAStatsAPI.ini"
        if ini_path.exists():
            try:
                content = ini_path.read_text(encoding="utf-8", errors="replace")
                m = re.search(r"(?im)^PacketSendRate\s*=\s*(\d+)", content)
                if m and int(m.group(1)) > 0:
                    already_active = True
                    continue
                if m:
                    new_content = re.sub(r"(?im)^PacketSendRate\s*=\s*\d+", "PacketSendRate=5", content)
                else:
                    new_content = content.rstrip() + "\nPacketSendRate=5\n"
                ini_path.write_text(new_content, encoding="utf-8")
                activated_now = True
            except Exception:
                pass
        else:
            try:
                ini_path.write_text(
                    "[TAGame.MatchStatsExporter_TA]\nPort=49123\nWebPort=49124\nPacketSendRate=5\n",
                    encoding="utf-8",
                )
                activated_now = True
            except Exception:
                pass

    if activated_now:
        return "activated_now"
    if already_active:
        return "already_active"
    return "not_found" if not found_any else "already_active"


def get_autostart() -> bool:
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run") as k:
            winreg.QueryValueEx(k, "RL_Live_Dashboard")
            return True
    except Exception:
        return False


def set_autostart(enabled: bool):
    try:
        with winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\CurrentVersion\Run",
            0,
            winreg.KEY_SET_VALUE,
        ) as k:
            if enabled:
                exe = sys.executable if getattr(sys, "frozen", False) else f'"{sys.executable}" "{Path(__file__).resolve()}"'
                winreg.SetValueEx(k, "RL_Live_Dashboard", 0, winreg.REG_SZ, f'"{exe}"' if getattr(sys, "frozen", False) else exe)
            else:
                try:
                    winreg.DeleteValue(k, "RL_Live_Dashboard")
                except FileNotFoundError:
                    pass
    except Exception:
        pass


def get_thresholds(mode: str):
    if mode == "1v1":
        return THRESHOLDS_1V1
    if mode in ("hoops", "rumble", "dropshot", "snowday"):
        return THRESHOLDS_EXTRA
    return THRESHOLDS_STANDARD


def mmr_to_rank(mmr: int, mode: str = "3v3") -> dict:
    table = get_thresholds(mode)
    idx = 0
    for i, (min_m, _, _, _) in enumerate(table):
        if mmr >= min_m:
            idx = i
        else:
            break
    min_m, tier, name, color = table[idx]
    if tier >= 22:
        return {"tier": tier, "div": 0, "div_str": "", "name": name, "color": color, "next_mmr": None, "min_mmr": min_m}
    next_m = table[idx + 1][0]
    span = max(1, next_m - min_m)
    rel = (mmr - min_m) / span
    div = min(4, max(1, int(rel * 4) + 1))
    div_names = ["", "Div I", "Div II", "Div III", "Div IV"]
    return {
        "tier": tier,
        "div": div,
        "div_str": div_names[div],
        "name": name,
        "color": color,
        "next_mmr": next_m,
        "min_mmr": min_m,
    }


def today_str() -> str:
    return datetime.date.today().isoformat()


def default_mode_entry(mmr: int) -> dict:
    return {
        "mmr": mmr,
        "start_mmr": mmr,
        "wins": 0,
        "losses": 0,
        "streak": 0,
        "mmr_history": [mmr],
    }


def clamp(v: float, lo: float = 0.0, hi: float = 100.0) -> int:
    return int(round(max(lo, min(hi, v))))


class MatchTelemetry:
    """Sammelt echte Live-Telemetrie während eines laufenden Matches für die Coach-Analyse."""
    def __init__(self):
        self.reset()

    def reset(self):
        self.ticks = 0
        self.boost_sum = 0.0
        self.low_boost_ticks = 0     # Boost < 10
        self.high_boost_ticks = 0    # Boost >= 85
        self.air_ticks = 0           # bOnGround == False
        self.speed_sum = 0.0
        self.slow_ticks = 0          # Speed < 0.20 (sehr langsam / Stillstand)
        self.my_touches = 0
        self.lobby_touches_avg = 0.0

    def sample(self, me: dict, players: list[dict]):
        self.ticks += 1
        boost = float(me.get("Boost", 0))
        self.boost_sum += boost
        if boost < 10:
            self.low_boost_ticks += 1
        elif boost >= 85:
            self.high_boost_ticks += 1

        if not bool(me.get("bOnGround", True)):
            self.air_ticks += 1

        spd = float(me.get("Speed", 0))
        self.speed_sum += spd
        if spd < 0.20:
            self.slow_ticks += 1

        self.my_touches = max(self.my_touches, int(me.get("Touches", 0)))
        if players:
            self.lobby_touches_avg = sum(int(p.get("Touches", 0)) for p in players) / len(players)

    def summarize(self, my_stats: dict, goals_against: int) -> dict:
        t = max(1, self.ticks)
        avg_boost = round(self.boost_sum / t, 1)
        low_boost_pct = round((self.low_boost_ticks / t) * 100.0, 1)
        high_boost_pct = round((self.high_boost_ticks / t) * 100.0, 1)
        air_pct = round((self.air_ticks / t) * 100.0, 1)
        avg_speed = round(self.speed_sum / t, 2)
        slow_pct = round((self.slow_ticks / t) * 100.0, 1)
        touch_ratio = round(self.my_touches / max(1.0, self.lobby_touches_avg), 2) if self.lobby_touches_avg > 0 else 1.0
        return {
            "goals": int(my_stats.get("goals", 0)),
            "shots": int(my_stats.get("shots", 0)),
            "assists": int(my_stats.get("assists", 0)),
            "saves": int(my_stats.get("saves", 0)),
            "demos": int(my_stats.get("demos", 0)),
            "score_pts": int(my_stats.get("score", 0)),
            "goals_against": int(goals_against),
            "touches": self.my_touches,
            "touch_ratio": touch_ratio,
            "avg_boost": avg_boost,
            "low_boost_pct": low_boost_pct,
            "high_boost_pct": high_boost_pct,
            "air_pct": air_pct,
            "avg_speed": avg_speed,
            "slow_pct": slow_pct,
            "has_telemetry": self.ticks >= 15,
        }


class DashboardEngine:
    def __init__(self):
        self.lock = threading.Lock()
        self.running = True
        self.api_status = ensure_rl_stats_api()

        self.setup_done = False
        self.player_name = ""
        self.active_mode = "2v2"

        self.modes: dict[str, dict] = {}
        self.matches: list[dict] = []          # Heutige Match-Historie
        self.coach_history: list[dict] = []    # Dauerhafte Telemetrie-Historie (letzte 50 Matches)

        # Karriere & Saison-Peaks (automatisch getrackt!)
        self.current_season_name = "Aktuelle Saison"
        self.current_season_peaks: dict[str, dict] = {}  # mode -> {"mmr": int, "date": str}
        self.all_time_peaks: dict[str, dict] = {}        # mode -> {"mmr": int, "date": str}
        self.past_seasons: list[dict] = []               # [{"name": "Letzte Saison", "ended": "...", "peaks": {mode: {"mmr": int}}}]

        # Live-Match-Zustand
        self.rl_connected = False
        self.in_match = False
        self.current_guid = ""
        self.counted_guids: set[str] = set()
        self.playlist_id = 0
        self.my_team = -1
        self.blue_score = 0
        self.orange_score = 0
        self.clock_str = "05:00"
        self.overtime = False
        self.arena = ""
        self.ball_speed = 0
        self.my_boost = 0
        self.my_stats = {"score": 0, "goals": 0, "assists": 0, "saves": 0, "shots": 0, "demos": 0}
        self.players: list[dict] = []
        self.telemetry = MatchTelemetry()

        self._load_state()

    def _ensure_mode(self, mode: str, default_mmr: int = 800) -> dict:
        if mode not in self.modes:
            self.modes[mode] = default_mode_entry(default_mmr)
        m = self.modes[mode]
        m.setdefault("start_mmr", m["mmr"])
        m.setdefault("wins", 0)
        m.setdefault("losses", 0)
        m.setdefault("streak", 0)
        if not m.get("mmr_history"):
            m["mmr_history"] = [m["start_mmr"]]
        return m

    def _update_peaks(self, mode: str, mmr: int):
        """Aktualisiert automatisch Saison-Peak und All-Time-Peak für den Modus."""
        now_d = today_str()
        sp = self.current_season_peaks.get(mode)
        if not sp or mmr > int(sp.get("mmr", 0)):
            self.current_season_peaks[mode] = {"mmr": int(mmr), "date": now_d}
        ap = self.all_time_peaks.get(mode)
        if not ap or mmr > int(ap.get("mmr", 0)):
            self.all_time_peaks[mode] = {"mmr": int(mmr), "date": now_d}

    def _load_state(self):
        raw = {}
        existed = STATE_FILE.exists()
        if existed:
            try:
                raw = json.loads(STATE_FILE.read_text(encoding="utf-8"))
            except Exception:
                raw = {}
                existed = False

        same_day = (raw.get("date") == today_str())
        self.setup_done = bool(raw.get("setup_done", existed))
        self.player_name = raw.get("player_name", "")
        self.active_mode = raw.get("active_mode", "2v2")

        if "modes" in raw and isinstance(raw["modes"], dict):
            for mode, d in raw["modes"].items():
                mmr_val = int(d.get("mmr", 800))
                if same_day:
                    self.modes[mode] = {
                        "mmr": mmr_val,
                        "start_mmr": int(d.get("start_mmr", mmr_val)),
                        "wins": int(d.get("wins", 0)),
                        "losses": int(d.get("losses", 0)),
                        "streak": int(d.get("streak", 0)),
                        "mmr_history": list(d.get("mmr_history", [mmr_val])),
                    }
                else:
                    self.modes[mode] = default_mode_entry(mmr_val)
        else:
            self.modes["1v1"] = default_mode_entry(600)
            self.modes["2v2"] = default_mode_entry(800)
            self.modes["3v3"] = default_mode_entry(800)

        for base_m, def_mmr in [("1v1", 600), ("2v2", 800), ("3v3", 800)]:
            self._ensure_mode(base_m, def_mmr)

        if same_day and isinstance(raw.get("matches"), list):
            self.matches = raw["matches"][:50]
        else:
            self.matches = []

        self.coach_history = list(raw.get("coach_history", []))[:50]
        self.current_season_name = raw.get("current_season_name", "Aktuelle Saison")
        self.current_season_peaks = dict(raw.get("current_season_peaks", {}))
        self.all_time_peaks = dict(raw.get("all_time_peaks", {}))
        self.past_seasons = list(raw.get("past_seasons", []))[:12]

        # Sicherstellen, dass für alle vorhandenen Modi mindestens das aktuelle MMR als Peak existiert
        for m, d in self.modes.items():
            self._update_peaks(m, d["mmr"])

        if existed:
            self._save_state()

    def _save_state(self):
        try:
            data = {
                "date": today_str(),
                "setup_done": self.setup_done,
                "player_name": self.player_name,
                "active_mode": self.active_mode,
                "modes": self.modes,
                "matches": self.matches[:50],
                "coach_history": self.coach_history[:50],
                "current_season_name": self.current_season_name,
                "current_season_peaks": self.current_season_peaks,
                "all_time_peaks": self.all_time_peaks,
                "past_seasons": self.past_seasons[:12],
            }
            STATE_FILE.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        except Exception:
            pass

    def complete_setup(self, player_name: str, mmrs: dict):
        with self.lock:
            self.player_name = (player_name or "").strip()
            for m, val in (mmrs or {}).items():
                if m in MODE_LABELS:
                    try:
                        v = max(0, min(3500, int(val)))
                        self.modes[m] = default_mode_entry(v)
                        self._update_peaks(m, v)
                    except (ValueError, TypeError):
                        pass
            self.setup_done = True
            self._save_state()

    def set_mode(self, mode: str):
        with self.lock:
            if mode in MODE_LABELS:
                self.active_mode = mode
                self._ensure_mode(mode)
                self._save_state()

    def set_mmr(self, mode: str, mmr: int):
        with self.lock:
            m = self._ensure_mode(mode)
            m["mmr"] = max(0, min(3500, int(mmr)))
            if m["wins"] == 0 and m["losses"] == 0:
                m["start_mmr"] = m["mmr"]
                m["mmr_history"] = [m["mmr"]]
            else:
                m["mmr_history"].append(m["mmr"])
                m["mmr_history"] = m["mmr_history"][-40:]
            self._update_peaks(mode, m["mmr"])
            self.active_mode = mode
            self._save_state()

    def reset_session(self, mode: str | None = None):
        with self.lock:
            targets = [mode] if (mode and mode in self.modes) else list(self.modes.keys())
            for k in targets:
                m = self.modes[k]
                m["start_mmr"] = m["mmr"]
                m["wins"] = 0
                m["losses"] = 0
                m["streak"] = 0
                m["mmr_history"] = [m["mmr"]]
            if not mode:
                self.matches = []
            else:
                self.matches = [x for x in self.matches if x.get("mode") != mode]
            self._save_state()

    def start_new_season(self, new_name: str = ""):
        """Archiviert alle automatisch gesammelten Peaks der aktuellen Saison als 'Letzte Saison'."""
        with self.lock:
            archived = {
                "name": self.current_season_name or "Vorherige Saison",
                "ended": today_str(),
                "peaks": {k: dict(v) for k, v in self.current_season_peaks.items()},
            }
            self.past_seasons.insert(0, archived)
            self.past_seasons = self.past_seasons[:12]

            self.current_season_name = (new_name or "").strip() or f"Saison ({today_str()[:7]})"
            # Neue Saison startet mit aktuellem MMR als Start-Peak
            self.current_season_peaks = {
                m: {"mmr": d["mmr"], "date": today_str()} for m, d in self.modes.items()
            }
            self._save_state()

    def set_last_season_peaks(self, name: str, peaks: dict):
        """Erlaubt einmaliges Nachtragen der letzten Saison (vor App-Nutzung)."""
        with self.lock:
            cleaned = {}
            for m, val in (peaks or {}).items():
                if m in MODE_LABELS:
                    try:
                        v = max(0, min(3500, int(val)))
                        cleaned[m] = {"mmr": v, "date": ""}
                        self._update_peaks(m, v)
                    except (ValueError, TypeError):
                        pass
            entry = {
                "name": (name or "").strip() or "Letzte Saison",
                "ended": "Manuell eingetragen",
                "peaks": cleaned,
            }
            if self.past_seasons and self.past_seasons[0].get("ended") == "Manuell eingetragen":
                self.past_seasons[0] = entry
            else:
                self.past_seasons.insert(0, entry)
            self.past_seasons = self.past_seasons[:12]
            self._save_state()

    def set_settings(self, player_name: str | None = None, autostart: bool | None = None):
        with self.lock:
            if player_name is not None:
                self.player_name = player_name.strip()
            if autostart is not None:
                set_autostart(bool(autostart))
            self._save_state()

    def record_result(
        self,
        won: bool,
        guid: str | None = None,
        mmr_step: int = 9,
        score_str: str | None = None,
        pstats: dict | None = None,
        coach_entry: dict | None = None,
    ):
        with self.lock:
            if guid and guid in self.counted_guids:
                return
            if guid:
                self.counted_guids.add(guid)

            m = self._ensure_mode(self.active_mode)
            delta = mmr_step if won else -mmr_step
            if won:
                m["wins"] += 1
                m["streak"] = (m["streak"] + 1) if m["streak"] >= 0 else 1
            else:
                m["losses"] += 1
                m["streak"] = (m["streak"] - 1) if m["streak"] <= 0 else -1

            m["mmr"] = max(0, m["mmr"] + delta)
            m["mmr_history"].append(m["mmr"])
            m["mmr_history"] = m["mmr_history"][-40:]
            self._update_peaks(self.active_mode, m["mmr"])

            st = pstats if pstats is not None else dict(self.my_stats)
            goals_against = self.blue_score if self.my_team == 1 else self.orange_score
            if score_str is None:
                if self.my_team == 1:
                    score_str = f"{self.orange_score} : {self.blue_score}"
                else:
                    score_str = f"{self.blue_score} : {self.orange_score}"

            self.matches.insert(0, {
                "time": datetime.datetime.now().strftime("%H:%M"),
                "mode": self.active_mode,
                "won": won,
                "score": score_str,
                "delta": delta,
                "mmr_after": m["mmr"],
                "goals": int(st.get("goals", 0)),
                "assists": int(st.get("assists", 0)),
                "saves": int(st.get("saves", 0)),
                "shots": int(st.get("shots", 0)),
                "score_pts": int(st.get("score", 0)),
            })
            self.matches = self.matches[:50]

            # Coach-Telemetrie dauerhaft speichern
            ce = coach_entry if coach_entry is not None else self.telemetry.summarize(st, goals_against)
            ce["mode"] = self.active_mode
            ce["won"] = won
            ce["date"] = today_str()
            self.coach_history.insert(0, ce)
            self.coach_history = self.coach_history[:50]
            self.telemetry.reset()

            self._save_state()

    def compute_coach_analysis(self) -> dict:
        """Berechnet 6 echte Stärken-/Schwächen-Scores (0..100) + konkrete Tipps."""
        hist = self.coach_history
        n = len(hist)
        if n == 0:
            return {
                "sample_count": 0,
                "radar": {
                    "shooting": 0,
                    "defense": 0,
                    "boost": 0,
                    "speed": 0,
                    "aerials": 0,
                    "control": 0,
                },
                "metrics": {},
                "strengths": [],
                "weaknesses": [],
            }

        tot_goals = sum(x.get("goals", 0) for x in hist)
        tot_shots = sum(x.get("shots", 0) for x in hist)
        tot_assists = sum(x.get("assists", 0) for x in hist)
        tot_saves = sum(x.get("saves", 0) for x in hist)
        tot_ga = sum(x.get("goals_against", 2) for x in hist)
        tot_demos = sum(x.get("demos", 0) for x in hist)

        shot_pct = (tot_goals / max(1, tot_shots)) * 100.0 if tot_shots > 0 else 0.0
        goals_pg = tot_goals / n
        shots_pg = tot_shots / n
        saves_pg = tot_saves / n
        ga_pg = tot_ga / n
        assists_pg = tot_assists / n
        demos_pg = tot_demos / n

        tele = [x for x in hist if x.get("has_telemetry")]
        nt = len(tele)
        if nt > 0:
            avg_boost = sum(x.get("avg_boost", 45) for x in tele) / nt
            low_boost_pct = sum(x.get("low_boost_pct", 15) for x in tele) / nt
            high_boost_pct = sum(x.get("high_boost_pct", 20) for x in tele) / nt
            air_pct = sum(x.get("air_pct", 18) for x in tele) / nt
            avg_speed = sum(x.get("avg_speed", 0.55) for x in tele) / nt
            slow_pct = sum(x.get("slow_pct", 12) for x in tele) / nt
            touch_ratio = sum(x.get("touch_ratio", 1.0) for x in tele) / nt
        else:
            avg_boost, low_boost_pct, high_boost_pct = 48.0, 14.0, 22.0
            air_pct, avg_speed, slow_pct, touch_ratio = 18.0, 0.58, 12.0, 1.0

        # 6 Scores (0..100)
        shooting_score = clamp(shot_pct * 1.45 + min(30, shots_pg * 7.5))
        defense_score = clamp(55 + saves_pg * 15 - max(0, ga_pg - 1.5) * 14)
        boost_score = clamp(92 - low_boost_pct * 2.4 - max(0, high_boost_pct - 32) * 1.2)
        speed_score = clamp(avg_speed * 115 - slow_pct * 1.1 + 15)
        aerial_score = clamp(air_pct * 3.1 + 12)
        control_score = clamp(touch_ratio * 58 + assists_pg * 14 + demos_pg * 6)

        radar = {
            "shooting": shooting_score,
            "defense": defense_score,
            "boost": boost_score,
            "speed": speed_score,
            "aerials": aerial_score,
            "control": control_score,
        }

        strengths = []
        weaknesses = []

        # Konkrete, ehrliche Tipps aus den Messwerten
        if shot_pct >= 34 and goals_pg >= 1.5:
            strengths.append(f"Eiskalter Abschluss: {shot_pct:.0f}% Schussquote ({goals_pg:.1f} Tore/Spiel).")
        elif shots_pg >= 3.0 and shot_pct < 24:
            weaknesses.append(f"Abschluss / Shooting: Viele Schüsse ({shots_pg:.1f}/Spiel), aber nur {shot_pct:.0f}% Quote – Fokus auf Platzierung & Power-Shots.")
        elif shots_pg < 2.0:
            weaknesses.append(f"Torgefahr: Nur {shots_pg:.1f} Schüsse pro Spiel – trau dich häufiger abzuziehen oder offensiver nachzurücken.")

        if saves_pg >= 2.0 and ga_pg <= 2.2:
            strengths.append(f"Stabile Verteidigung: {saves_pg:.1f} Saves/Spiel bei nur {ga_pg:.1f} Gegentoren.")
        elif ga_pg >= 2.8 and saves_pg < 1.8:
            weaknesses.append(f"Verteidigung: {ga_pg:.1f} Gegentore/Spiel bei {saves_pg:.1f} Saves – achte auf Shadow-Defense & Backpost-Rotation.")

        if nt > 0:
            if low_boost_pct >= 18:
                weaknesses.append(f"Boost-Mangel: Du warst {low_boost_pct:.0f}% der Zeit unter 10 Boost – sammle mehr kleine Boost-Pads auf deinen Routen.")
            elif high_boost_pct >= 38:
                weaknesses.append(f"Boost-Nutzung: Du hattest {high_boost_pct:.0f}% der Zeit >85 Boost – nutze Boost aktiver fürs Tempo & Herausforderungen.")
            else:
                strengths.append(f"Starkes Boost-Management: Ø {avg_boost:.0f} Boost bei nur {low_boost_pct:.0f}% Leerlauf.")

            if air_pct < 12:
                weaknesses.append(f"Luftspiel / Aerials: Nur {air_pct:.0f}% Zeit in der Luft – trainiere Fast-Aerials & hohe Clears.")
            elif air_pct >= 22:
                strengths.append(f"Starkes Luftspiel: {air_pct:.0f}% Luft-Anteil in deinen Matches.")

            if slow_pct >= 18:
                weaknesses.append(f"Spieltempo / Bodenkontrolle: {slow_pct:.0f}% sehr langsames Tempo – halte dein Momentum mit Wavedashes & Powerslides.")
            elif speed_score >= 72:
                strengths.append("Hohes Spieltempo & gutes Momentum auf dem Feld.")

            if touch_ratio < 0.82:
                weaknesses.append(f"Ballführung / Beteiligung: Weniger Ballkontakte als der Lobby-Schnitt ({touch_ratio:.2f}x) – früher challengen & näher am Play bleiben.")
            elif touch_ratio >= 1.12:
                strengths.append(f"Hohe Ballpräsenz: {touch_ratio:.2f}x so viele Ballkontakte wie der Lobby-Schnitt.")

        if not strengths:
            best_k = max(radar, key=radar.get)
            labels = {"shooting": "Shooting", "defense": "Verteidigung", "boost": "Boost-Management", "speed": "Tempo", "aerials": "Luftspiel", "control": "Ballkontrolle"}
            strengths.append(f"Dein stärkster Bereich aktuell: {labels[best_k]} ({radar[best_k]}/100).")
        if not weaknesses:
            worst_k = min(radar, key=radar.get)
            labels = {"shooting": "Shooting", "defense": "Verteidigung", "boost": "Boost-Management", "speed": "Tempo", "aerials": "Luftspiel", "control": "Ballkontrolle"}
            weaknesses.append(f"Größtes Ausbaupotenzial aktuell: {labels[worst_k]} ({radar[worst_k]}/100).")

        return {
            "sample_count": n,
            "telemetry_count": nt,
            "radar": radar,
            "metrics": {
                "shot_pct": round(shot_pct, 1),
                "goals_pg": round(goals_pg, 1),
                "shots_pg": round(shots_pg, 1),
                "saves_pg": round(saves_pg, 1),
                "ga_pg": round(ga_pg, 1),
                "avg_boost": round(avg_boost, 0),
                "low_boost_pct": round(low_boost_pct, 1),
                "air_pct": round(air_pct, 1),
                "slow_pct": round(slow_pct, 1),
                "touch_ratio": round(touch_ratio, 2),
            },
            "strengths": strengths[:4],
            "weaknesses": weaknesses[:4],
        }

    def handle_rl_event(self, obj: dict):
        ev = obj.get("Event") or obj.get("event")
        raw_data = obj.get("Data")
        if isinstance(raw_data, str):
            try:
                data = json.loads(raw_data)
            except json.JSONDecodeError:
                return
        elif isinstance(raw_data, dict):
            data = raw_data
        else:
            return

        if ev == "UpdateState":
            guid = data.get("MatchGuid", "")
            game = data.get("Game") or {}
            players = data.get("Players") or []
            teams = game.get("Teams") or []
            playlist = int(game.get("PlaylistId", 0))

            with self.lock:
                if guid and guid != self.current_guid:
                    self.current_guid = guid
                    self.my_team = -1
                    self.telemetry.reset()

                self.playlist_id = playlist
                self.in_match = bool(guid)

                if playlist in PLAYLIST_MAP:
                    new_mode = PLAYLIST_MAP[playlist]
                    if new_mode != self.active_mode:
                        self.active_mode = new_mode
                        self._ensure_mode(new_mode)
                        self._save_state()

                target = game.get("Target") or {}
                tname = (target.get("Name") or "").strip()
                if not self.player_name and tname:
                    self.player_name = tname
                    self._save_state()

                pname_low = self.player_name.lower()
                if pname_low and tname.lower() == pname_low and "TeamNum" in target:
                    self.my_team = int(target["TeamNum"])

                parsed_players = []
                me_raw = None
                for p in players:
                    is_me = bool(pname_low) and (p.get("Name", "").lower() == pname_low)
                    if is_me:
                        me_raw = p
                        if "TeamNum" in p:
                            self.my_team = int(p["TeamNum"])
                        self.my_boost = int(round(float(p.get("Boost", 0))))
                        self.my_stats = {
                            "score": int(p.get("Score", 0)),
                            "goals": int(p.get("Goals", 0)),
                            "assists": int(p.get("Assists", 0)),
                            "saves": int(p.get("Saves", 0)),
                            "shots": int(p.get("Shots", 0)),
                            "demos": int(p.get("Demos", 0)),
                        }
                    parsed_players.append({
                        "name": p.get("Name", "?"),
                        "team": int(p.get("TeamNum", 0)),
                        "score": int(p.get("Score", 0)),
                        "goals": int(p.get("Goals", 0)),
                        "assists": int(p.get("Assists", 0)),
                        "saves": int(p.get("Saves", 0)),
                        "shots": int(p.get("Shots", 0)),
                        "demos": int(p.get("Demos", 0)),
                        "boost": int(round(float(p.get("Boost", 0)))),
                        "is_me": is_me,
                    })
                parsed_players.sort(key=lambda x: (-x["score"], x["name"].lower()))
                self.players = parsed_players

                # Live-Telemetrie für Coach-Analyse sammeln (nur während aktivem Spiel, nicht im Replay)
                if me_raw and not bool(game.get("bReplay", False)) and not bool(game.get("bHasWinner", False)):
                    self.telemetry.sample(me_raw, players)

                for t in teams:
                    if t.get("TeamNum") == 0:
                        self.blue_score = int(t.get("Score", 0))
                    elif t.get("TeamNum") == 1:
                        self.orange_score = int(t.get("Score", 0))

                sec = int(game.get("TimeSeconds", 0))
                self.overtime = bool(game.get("bOvertime", False))
                self.clock_str = f"{'+' if self.overtime else ''}{sec // 60:02d}:{sec % 60:02d}"

                raw_arena = game.get("Arena", "")
                self.arena = ARENA_NAMES.get(raw_arena, raw_arena.replace("_P", "").replace("_", " "))

                ball = game.get("Ball") or {}
                self.ball_speed = int(round(float(ball.get("Speed", 0))))

                has_winner = bool(game.get("bHasWinner"))
                can_count = (
                    has_winner
                    and guid
                    and guid not in self.counted_guids
                    and self.my_team in (0, 1)
                    and self.playlist_id in PLAYLIST_MAP
                )
                won = (self.blue_score > self.orange_score) if self.my_team == 0 else (self.orange_score > self.blue_score)

            if can_count:
                self.record_result(won, guid=guid)

        elif ev == "MatchDestroyed":
            with self.lock:
                guid = data.get("MatchGuid") or self.current_guid
                can_count = (
                    guid
                    and guid not in self.counted_guids
                    and self.my_team in (0, 1)
                    and self.blue_score != self.orange_score
                    and self.playlist_id in PLAYLIST_MAP
                )
                won = (self.blue_score > self.orange_score) if self.my_team == 0 else (self.orange_score > self.blue_score)

            if can_count:
                self.record_result(won, guid=guid)

            with self.lock:
                self.in_match = False
                self.current_guid = ""
                self.my_team = -1
                self.players = []
                self.ball_speed = 0
                self.telemetry.reset()

    def rl_loop(self):
        decoder = json.JSONDecoder()
        while self.running:
            try:
                with socket.create_connection((RL_HOST, RL_PORT), timeout=2.5) as sock:
                    with self.lock:
                        self.rl_connected = True
                    sock.settimeout(4.0)
                    buf = b""
                    while self.running:
                        try:
                            chunk = sock.recv(65536)
                            if not chunk:
                                break
                            buf += chunk
                            text = buf.decode("utf-8", errors="replace")
                            pos = 0
                            consumed = 0
                            while pos < len(text):
                                idx = text.find("{", pos)
                                if idx == -1:
                                    break
                                try:
                                    obj, end = decoder.raw_decode(text, idx)
                                    consumed = end
                                    pos = end
                                    if isinstance(obj, dict):
                                        self.handle_rl_event(obj)
                                except json.JSONDecodeError:
                                    break
                            if consumed > 0:
                                buf = text[consumed:].encode("utf-8")
                            elif len(buf) > 512_000:
                                buf = buf[-65536:]
                        except socket.timeout:
                            continue
            except (ConnectionRefusedError, TimeoutError, OSError):
                time.sleep(2.0)
            finally:
                with self.lock:
                    self.rl_connected = False
                    self.in_match = False

    def _enrich_peaks(self, peaks_dict: dict) -> dict:
        out = {}
        for k in ["1v1", "2v2", "3v3", "hoops", "rumble", "dropshot", "snowday", "tournament"]:
            if k in peaks_dict or k in ("1v1", "2v2", "3v3"):
                entry = peaks_dict.get(k)
                if entry and int(entry.get("mmr", 0)) > 0:
                    mmr_v = int(entry["mmr"])
                    out[k] = {
                        "label": MODE_LABELS[k],
                        "mmr": mmr_v,
                        "date": entry.get("date", ""),
                        "rank": mmr_to_rank(mmr_v, k),
                    }
        return out

    def get_snapshot(self) -> dict:
        with self.lock:
            cur = self._ensure_mode(self.active_mode)
            cur_rank = mmr_to_rank(cur["mmr"], self.active_mode)
            total = cur["wins"] + cur["losses"]
            winrate = round((cur["wins"] / total) * 100) if total > 0 else 0

            mode_matches = [m for m in self.matches if m.get("mode") == self.active_mode]
            n = len(mode_matches)
            avg_goals = round(sum(x["goals"] for x in mode_matches) / n, 1) if n else 0.0
            avg_saves = round(sum(x["saves"] for x in mode_matches) / n, 1) if n else 0.0
            avg_assists = round(sum(x["assists"] for x in mode_matches) / n, 1) if n else 0.0
            avg_pts = round(sum(x["score_pts"] for x in mode_matches) / n) if n else 0

            modes_overview = {}
            for k in ["1v1", "2v2", "3v3", "hoops", "rumble", "dropshot", "snowday", "tournament"]:
                if k in self.modes or k in ("1v1", "2v2", "3v3"):
                    md = self._ensure_mode(k)
                    ri = mmr_to_rank(md["mmr"], k)
                    modes_overview[k] = {
                        "label": MODE_LABELS[k],
                        "mmr": md["mmr"],
                        "delta": md["mmr"] - md["start_mmr"],
                        "wins": md["wins"],
                        "losses": md["losses"],
                        "rank": ri,
                    }

            past_enriched = []
            for ps in self.past_seasons:
                past_enriched.append({
                    "name": ps.get("name", "Letzte Saison"),
                    "ended": ps.get("ended", ""),
                    "peaks": self._enrich_peaks(ps.get("peaks", {})),
                })

            return {
                "version": APP_VERSION,
                "setup_done": self.setup_done,
                "api_status": self.api_status,
                "autostart": get_autostart(),
                "rl_connected": self.rl_connected,
                "in_match": self.in_match,
                "player_name": self.player_name,
                "active_mode": self.active_mode,
                "active_mode_label": MODE_LABELS.get(self.active_mode, self.active_mode),
                "current": {
                    "mmr": cur["mmr"],
                    "start_mmr": cur["start_mmr"],
                    "delta": cur["mmr"] - cur["start_mmr"],
                    "wins": cur["wins"],
                    "losses": cur["losses"],
                    "winrate": winrate,
                    "streak": cur["streak"],
                    "rank": cur_rank,
                    "mmr_history": cur["mmr_history"],
                    "avg": {
                        "goals": avg_goals,
                        "saves": avg_saves,
                        "assists": avg_assists,
                        "pts": avg_pts,
                    },
                },
                "modes": modes_overview,
                "live": {
                    "blue": self.blue_score,
                    "orange": self.orange_score,
                    "my_team": self.my_team,
                    "clock": self.clock_str,
                    "overtime": self.overtime,
                    "arena": self.arena,
                    "ball_speed": self.ball_speed,
                    "my_boost": self.my_boost,
                    "my_stats": self.my_stats,
                    "players": self.players,
                },
                "matches": self.matches[:25],
                "coach": self.compute_coach_analysis(),
                "career": {
                    "current_season_name": self.current_season_name,
                    "current_peaks": self._enrich_peaks(self.current_season_peaks),
                    "all_time_peaks": self._enrich_peaks(self.all_time_peaks),
                    "past_seasons": past_enriched,
                },
            }


def make_handler(engine: DashboardEngine):
    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, format, *args):
            pass

        def _send_json(self, obj, code=200):
            body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            path = urllib.parse.urlparse(self.path).path

            if path == "/api/state":
                self._send_json(engine.get_snapshot())
                return

            if path.startswith("/ranks/"):
                fname = Path(path).name
                fpath = RANKS_DIR / fname
                if fpath.exists() and fpath.suffix.lower() == ".png":
                    data = fpath.read_bytes()
                    self.send_response(200)
                    self.send_header("Content-Type", "image/png")
                    self.send_header("Content-Length", str(len(data)))
                    self.send_header("Cache-Control", "public, max-age=86400")
                    self.end_headers()
                    self.wfile.write(data)
                    return

            if path in ("/", "/index.html"):
                idx = UI_DIR / "index.html"
                data = idx.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
                return

            self.send_error(404)

        def do_POST(self):
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length) if length > 0 else b"{}"
            try:
                body = json.loads(raw.decode("utf-8"))
            except Exception:
                body = {}

            path = urllib.parse.urlparse(self.path).path
            if path == "/api/complete_setup":
                engine.complete_setup(body.get("player_name", ""), body.get("mmrs", {}))
            elif path == "/api/set_mode":
                engine.set_mode(body.get("mode", "2v2"))
            elif path == "/api/set_mmr":
                engine.set_mmr(body.get("mode", engine.active_mode), int(body.get("mmr", 800)))
            elif path == "/api/reset_session":
                engine.reset_session(body.get("mode"))
            elif path == "/api/new_season":
                engine.start_new_season(body.get("name", ""))
            elif path == "/api/set_last_season":
                engine.set_last_season_peaks(body.get("name", "Letzte Saison"), body.get("peaks", {}))
            elif path == "/api/settings":
                engine.set_settings(
                    player_name=body.get("player_name"),
                    autostart=body.get("autostart"),
                )
            elif path == "/api/sim_match":
                won = bool(body.get("won", True))
                demo_coach = {
                    "goals": 2 if won else 1,
                    "shots": 5,
                    "assists": 1,
                    "saves": 2 if won else 1,
                    "demos": 1,
                    "score_pts": 495 if won else 290,
                    "goals_against": 1 if won else 3,
                    "touches": 44,
                    "touch_ratio": 1.12 if won else 0.85,
                    "avg_boost": 47.0,
                    "low_boost_pct": 14.0 if won else 22.0,
                    "high_boost_pct": 18.0,
                    "air_pct": 21.0 if won else 11.0,
                    "avg_speed": 0.64 if won else 0.49,
                    "slow_pct": 10.0 if won else 19.0,
                    "has_telemetry": True,
                }
                engine.record_result(
                    won=won,
                    score_str="3 : 1" if won else "1 : 3",
                    pstats={"goals": 2 if won else 1, "assists": 1, "saves": 2 if won else 1, "shots": 5, "score": 495 if won else 290},
                    coach_entry=demo_coach,
                )
            self._send_json(engine.get_snapshot())

    return Handler


class ReusableTCPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def main():
    engine = DashboardEngine()
    threading.Thread(target=engine.rl_loop, daemon=True).start()

    server = ReusableTCPServer(("127.0.0.1", 0), make_handler(engine))
    port = server.server_address[1]
    threading.Thread(target=server.serve_forever, daemon=True).start()

    url = f"http://127.0.0.1:{port}/"
    webview.create_window(
        title=f"Rocket League Live Dashboard v{APP_VERSION}",
        url=url,
        width=1280,
        height=820,
        min_size=(880, 620),
        background_color="#070a11",
    )

    try:
        webview.start(gui="edgechromium")
    finally:
        engine.running = False
        server.shutdown()


if __name__ == "__main__":
    main()
