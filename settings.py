"""
settings.py - Global configuration, constants, car catalog, difficulty presets,
and persistent save-data management for Pixel Racing.
"""

from typing import TYPE_CHECKING
import json
import os

if TYPE_CHECKING:
    import pygame

# ---------------------------------------------------------------------------
# Display & Timing
# ---------------------------------------------------------------------------
SCREEN_WIDTH = 960
SCREEN_HEIGHT = 720
FPS = 60
GAME_TITLE = "PIXEL RACING - Retro Arcade"

# ---------------------------------------------------------------------------
# Road Geometry (4-lane centered highway)
# ---------------------------------------------------------------------------
ROAD_WIDTH = 440
LANE_COUNT = 4
LANE_WIDTH = ROAD_WIDTH // LANE_COUNT  # 110 px per lane
SHOULDER_WIDTH = 16
ROAD_LEFT = (SCREEN_WIDTH - ROAD_WIDTH) // 2  # 260
ROAD_RIGHT = ROAD_LEFT + ROAD_WIDTH           # 700
LANE_CENTERS = [
    ROAD_LEFT + LANE_WIDTH * i + LANE_WIDTH // 2 for i in range(LANE_COUNT)
]

# ---------------------------------------------------------------------------
# Relative Asset & Data Paths
# ---------------------------------------------------------------------------
ASSETS_DIR = os.path.join("assets")
IMAGES_DIR = os.path.join(ASSETS_DIR, "images")
SOUNDS_DIR = os.path.join(ASSETS_DIR, "sounds")
FONTS_DIR = os.path.join(ASSETS_DIR, "fonts")
DATA_DIR = os.path.join("data")
HIGHSCORE_FILE = os.path.join(DATA_DIR, "highscore.json")

# ---------------------------------------------------------------------------
# Retro Arcade Color Palette
# ---------------------------------------------------------------------------
BLACK = (12, 12, 18)
WHITE = (245, 245, 250)
OFF_WHITE = (215, 220, 230)
GRAY = (110, 118, 132)
DARK_GRAY = (38, 42, 54)
UI_BG = (18, 22, 34)
UI_PANEL = (26, 32, 48)
UI_BORDER = (66, 82, 118)

NEON_CYAN = (0, 235, 255)
NEON_PINK = (255, 55, 135)
NEON_YELLOW = (255, 220, 50)
NEON_GREEN = (55, 240, 130)
NEON_ORANGE = (255, 140, 35)
NEON_RED = (255, 65, 65)
NEON_BLUE = (65, 145, 255)
GOLD = (255, 205, 45)

# ---------------------------------------------------------------------------
# Difficulty Presets
# ---------------------------------------------------------------------------
DIFFICULTY_ORDER = ["Easy", "Normal", "Hard"]

DIFFICULTIES = {
    "Easy": {
        "label": "EASY",
        "color": NEON_GREEN,
        "traffic_speed_mult": 0.85,
        "spawn_rate_mult": 0.82,
        "fuel_drain_mult": 0.78,
        "damage_mult": 0.75,
        "score_mult": 1.0,
        "ai_aggression": 0.25,
        "description": "Relaxed traffic, gentler damage & slower fuel burn.",
    },
    "Normal": {
        "label": "NORMAL",
        "color": NEON_YELLOW,
        "traffic_speed_mult": 1.0,
        "spawn_rate_mult": 1.0,
        "fuel_drain_mult": 1.0,
        "damage_mult": 1.0,
        "score_mult": 1.25,
        "ai_aggression": 0.55,
        "description": "Balanced arcade racing with active AI rivals.",
    },
    "Hard": {
        "label": "HARD",
        "color": NEON_RED,
        "traffic_speed_mult": 1.22,
        "spawn_rate_mult": 1.28,
        "fuel_drain_mult": 1.22,
        "damage_mult": 1.35,
        "score_mult": 1.6,
        "ai_aggression": 0.88,
        "description": "Dense high-speed traffic & aggressive opponents!",
    },
}

# ---------------------------------------------------------------------------
# Unlockable Player Cars (Garage Catalog)
# ---------------------------------------------------------------------------
CAR_CATALOG = [
    {
        "id": "street_blazer",
        "name": "Street Blazer",
        "cost": 0,
        "primary_color": (225, 48, 56),
        "secondary_color": (245, 245, 250),
        "accent_color": (255, 205, 50),
        "max_speed": 640,        # px/s (~210 km/h)
        "accel": 420,
        "handling": 360,
        "max_health": 100,
        "nitro_power": 1.38,
        "description": "Balanced crimson coupe. Reliable on every highway.",
    },
    {
        "id": "azure_volt",
        "name": "Azure Volt",
        "cost": 60,
        "primary_color": (36, 155, 245),
        "secondary_color": (0, 240, 255),
        "accent_color": (245, 245, 255),
        "max_speed": 690,
        "accel": 470,
        "handling": 410,
        "max_health": 95,
        "nitro_power": 1.42,
        "description": "Nimble electric tuner with crisp cornering.",
    },
    {
        "id": "desert_viper",
        "name": "Desert Viper",
        "cost": 140,
        "primary_color": (245, 165, 30),
        "secondary_color": (32, 34, 42),
        "accent_color": (255, 230, 80),
        "max_speed": 735,
        "accel": 495,
        "handling": 385,
        "max_health": 115,
        "nitro_power": 1.45,
        "description": "Twin-stripe muscle machine built for long hauls.",
    },
    {
        "id": "forest_ranger",
        "name": "Forest Rally",
        "cost": 220,
        "primary_color": (42, 200, 105),
        "secondary_color": (250, 235, 90),
        "accent_color": (245, 245, 245),
        "max_speed": 760,
        "accel": 520,
        "handling": 445,
        "max_health": 130,
        "nitro_power": 1.46,
        "description": "Reinforced rally chassis with superior armor & grip.",
    },
    {
        "id": "apex_phantom",
        "name": "Apex Phantom",
        "cost": 350,
        "primary_color": (168, 58, 255),
        "secondary_color": (255, 55, 145),
        "accent_color": (0, 245, 255),
        "max_speed": 830,
        "accel": 590,
        "handling": 470,
        "max_health": 125,
        "nitro_power": 1.54,
        "description": "Prototype hypercar with blistering top speed & nitro.",
    },
]


def get_car_by_id(car_id: str) -> dict:
    """Return the car spec dict matching car_id, falling back to starter car."""
    for car in CAR_CATALOG:
        if car["id"] == car_id:
            return car
    return CAR_CATALOG[0]


# ---------------------------------------------------------------------------
# Filesystem & Save Data Helpers
# ---------------------------------------------------------------------------
DEFAULT_SAVE_DATA = {
    "high_score": 0,
    "best_distance": 0,
    "coins": 0,
    "selected_car": "street_blazer",
    "unlocked_cars": ["street_blazer"],
    "highest_level_unlocked": 1,
    "difficulty": "Normal",
    "sound_enabled": True,
    "music_enabled": True,
    "leaderboard": [],
}


def ensure_directories() -> None:
    """Automatically create required project directories if missing."""
    for path in (ASSETS_DIR, IMAGES_DIR, SOUNDS_DIR, FONTS_DIR, DATA_DIR):
        os.makedirs(path, exist_ok=True)


def load_save_data() -> dict:
    """Load persistent save data from data/highscore.json safely."""
    ensure_directories()
    if not os.path.exists(HIGHSCORE_FILE):
        save_game_data(DEFAULT_SAVE_DATA)
        return dict(DEFAULT_SAVE_DATA)

    try:
        with open(HIGHSCORE_FILE, "r", encoding="utf-8") as fh:
            raw = json.load(fh)
        data = dict(DEFAULT_SAVE_DATA)
        if isinstance(raw, dict):
            data.update(raw)
        if not isinstance(data.get("unlocked_cars"), list) or "street_blazer" not in data["unlocked_cars"]:
            data["unlocked_cars"] = ["street_blazer"]
        if data.get("difficulty") not in DIFFICULTIES:
            data["difficulty"] = "Normal"
        if not isinstance(data.get("leaderboard"), list):
            data["leaderboard"] = []
        return data
    except (OSError, json.JSONDecodeError, ValueError):
        save_game_data(DEFAULT_SAVE_DATA)
        return dict(DEFAULT_SAVE_DATA)


def save_game_data(data: dict) -> bool:
    """Persist save data to data/highscore.json with error handling."""
    ensure_directories()
    try:
        with open(HIGHSCORE_FILE, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=4)
        return True
    except OSError:
        return False


# ---------------------------------------------------------------------------
# Procedural Pixel-Art Sprite & Retro Audio Generation
# ---------------------------------------------------------------------------
def _clamp_color(rgb: tuple, delta: int) -> tuple:
    return tuple(max(0, min(255, c + delta)) for c in rgb)


def draw_pixel_car_surface(
    primary: tuple,
    secondary: tuple,
    accent: tuple,
    style: str = "sport",
    facing_up: bool = True,
) -> "pygame.Surface":
    """
    Create a crisp pixel-art top-down car surface using Pygame shapes on a
    low-res grid scaled up 2x for authentic retro arcade aesthetics.
    """
    import pygame

    if style == "truck":
        gw, gh = 28, 62
    else:
        gw, gh = 24, 42

    grid = pygame.Surface((gw, gh), pygame.SRCALPHA)
    dark_body = _clamp_color(primary, -48)
    light_body = _clamp_color(primary, 36)
    tire_c = (20, 22, 28)
    rim_c = (72, 78, 92)
    glass_c = (28, 42, 68)
    glass_hi = (120, 195, 240)

    if style == "truck":
        # Drop shadow
        pygame.draw.rect(grid, (0, 0, 0, 70), (2, 3, gw - 2, gh - 4), border_radius=3)
        # 6 Tires
        for ty in (8, 30, 48):
            pygame.draw.rect(grid, tire_c, (1, ty, 3, 8))
            pygame.draw.rect(grid, tire_c, (gw - 4, ty, 3, 8))
        # Cargo trailer
        pygame.draw.rect(grid, secondary, (4, 22, gw - 8, 36))
        pygame.draw.rect(grid, _clamp_color(secondary, -35), (4, 22, gw - 8, 36), 1)
        pygame.draw.rect(grid, primary, (6, 26, gw - 12, 28))
        pygame.draw.rect(grid, accent, (8, 38, gw - 16, 4))
        # Cab
        pygame.draw.rect(grid, primary, (4, 4, gw - 8, 17))
        pygame.draw.rect(grid, dark_body, (4, 4, gw - 8, 17), 1)
        pygame.draw.rect(grid, glass_c, (6, 7, gw - 12, 6))
        pygame.draw.rect(grid, glass_hi, (7, 8, 4, 2))
        # Headlights & taillights
        pygame.draw.rect(grid, (255, 240, 150), (5, 3, 4, 2))
        pygame.draw.rect(grid, (255, 240, 150), (gw - 9, 3, 4, 2))
        pygame.draw.rect(grid, (235, 40, 40), (5, gh - 4, 4, 2))
        pygame.draw.rect(grid, (235, 40, 40), (gw - 9, gh - 4, 4, 2))
    else:
        # Shadow
        pygame.draw.rect(grid, (0, 0, 0, 75), (3, 3, gw - 4, gh - 3), border_radius=4)
        # Wheels
        for ty in (7, gh - 15):
            pygame.draw.rect(grid, tire_c, (1, ty, 3, 8))
            pygame.draw.rect(grid, rim_c, (1, ty + 2, 1, 4))
            pygame.draw.rect(grid, tire_c, (gw - 4, ty, 3, 8))
            pygame.draw.rect(grid, rim_c, (gw - 2, ty + 2, 1, 4))

        # Main chassis silhouette
        pygame.draw.rect(grid, dark_body, (4, 3, gw - 8, gh - 6), border_radius=3)
        pygame.draw.rect(grid, primary, (5, 4, gw - 10, gh - 8), border_radius=2)

        # Hood bevel & racing stripes
        pygame.draw.rect(grid, light_body, (6, 5, gw - 12, 9))
        if style in ("sport", "rival", "police"):
            pygame.draw.rect(grid, secondary, (10, 4, 1, gh - 9))
            pygame.draw.rect(grid, secondary, (13, 4, 1, gh - 9))
        elif style == "taxi":
            pygame.draw.rect(grid, (24, 24, 28), (6, 17, gw - 12, 2))
            pygame.draw.rect(grid, (255, 240, 130), (9, 19, 6, 3))

        # Cabin / Windshield / Rear glass
        pygame.draw.rect(grid, glass_c, (6, 13, gw - 12, 17), border_radius=2)
        pygame.draw.rect(grid, glass_hi, (7, 14, 4, 3))
        # Roof panel
        roof_c = secondary if style == "police" else primary
        pygame.draw.rect(grid, roof_c, (7, 18, gw - 14, 8))
        pygame.draw.rect(grid, _clamp_color(roof_c, 28), (8, 19, gw - 16, 2))

        if style == "police":
            pygame.draw.rect(grid, (255, 45, 55), (8, 20, 4, 3))
            pygame.draw.rect(grid, (45, 145, 255), (12, 20, 4, 3))

        # Side mirrors
        pygame.draw.rect(grid, dark_body, (3, 14, 2, 3))
        pygame.draw.rect(grid, dark_body, (gw - 5, 14, 2, 3))

        # Rear spoiler wing for sport/rivals
        if style in ("sport", "rival"):
            pygame.draw.rect(grid, dark_body, (3, gh - 7, gw - 6, 3))
            pygame.draw.rect(grid, accent, (4, gh - 6, gw - 8, 1))

        # Headlights & Taillights
        pygame.draw.rect(grid, (255, 245, 165), (5, 3, 4, 2))
        pygame.draw.rect(grid, (255, 245, 165), (gw - 9, 3, 4, 2))
        pygame.draw.rect(grid, (255, 50, 50), (5, gh - 4, 4, 2))
        pygame.draw.rect(grid, (255, 50, 50), (gw - 9, gh - 4, 4, 2))

    if not facing_up:
        grid = pygame.transform.flip(grid, False, True)

    return pygame.transform.scale(grid, (gw * 2, gh * 2))


def _generate_wav_file(path: str, samples) -> None:
    """Write mono 16-bit PCM samples (-1.0..1.0 float array) to a WAV file."""
    import wave
    import numpy as np

    clipped = np.clip(samples, -1.0, 1.0)
    pcm = (clipped * 32767).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(22050)
        wf.writeframes(pcm.tobytes())


def ensure_all_assets() -> None:
    """
    Generate pixel-art PNG sprites in assets/images/ and retro arcade WAV
    effects/music in assets/sounds/ if they do not already exist.
    """
    import pygame
    import numpy as np

    ensure_directories()

    # --- Fonts marker ---
    font_note = os.path.join(FONTS_DIR, "README.txt")
    if not os.path.exists(font_note):
        try:
            with open(font_note, "w", encoding="utf-8") as fh:
                fh.write("Place optional custom .ttf pixel fonts here (e.g., arcade.ttf).\n")
        except OSError:
            pass

    # --- Player & NPC Car PNG Sprites ---
    car_specs = [
        ("car_street_blazer.png", (225, 48, 56), (245, 245, 250), (255, 205, 50), "sport", True),
        ("car_azure_volt.png", (36, 155, 245), (0, 240, 255), (245, 245, 255), "sport", True),
        ("car_desert_viper.png", (245, 165, 30), (32, 34, 42), (255, 230, 80), "sport", True),
        ("car_forest_ranger.png", (42, 200, 105), (250, 235, 90), (245, 245, 245), "sport", True),
        ("car_apex_phantom.png", (168, 58, 255), (255, 55, 145), (0, 245, 255), "sport", True),
        ("enemy_sedan_blue.png", (65, 130, 210), (195, 215, 235), (255, 255, 255), "sedan", True),
        ("enemy_sedan_green.png", (70, 165, 110), (210, 230, 215), (255, 255, 255), "sedan", True),
        ("enemy_taxi.png", (240, 195, 35), (25, 25, 30), (255, 245, 150), "taxi", True),
        ("enemy_truck.png", (185, 72, 62), (220, 224, 232), (255, 190, 50), "truck", True),
        ("enemy_rival.png", (255, 50, 115), (250, 225, 65), (0, 235, 255), "rival", True),
        ("enemy_police.png", (26, 30, 40), (245, 245, 250), (0, 185, 255), "police", True),
    ]
    for filename, c1, c2, c3, style, up in car_specs:
        fpath = os.path.join(IMAGES_DIR, filename)
        if not os.path.exists(fpath):
            try:
                surf = draw_pixel_car_surface(c1, c2, c3, style=style, facing_up=up)
                pygame.image.save(surf, fpath)
            except Exception:
                pass

    # --- Retro Arcade WAV Sound Effects & Chiptune Music ---
    sr = 22050
    try:
        # 1. Coin chime (two-tone square wave)
        p_coin = os.path.join(SOUNDS_DIR, "coin.wav")
        if not os.path.exists(p_coin):
            t1 = np.linspace(0, 0.07, int(sr * 0.07), False)
            t2 = np.linspace(0, 0.14, int(sr * 0.14), False)
            w1 = 0.35 * np.sign(np.sin(2 * np.pi * 987.77 * t1))
            w2 = 0.35 * np.sign(np.sin(2 * np.pi * 1318.51 * t2)) * np.exp(-8 * t2)
            _generate_wav_file(p_coin, np.concatenate([w1, w2]))

        # 2. Pickup (fuel / repair arpeggio)
        p_pickup = os.path.join(SOUNDS_DIR, "pickup.wav")
        if not os.path.exists(p_pickup):
            parts = []
            for freq in (523.25, 659.25, 783.99, 1046.5):
                t = np.linspace(0, 0.065, int(sr * 0.065), False)
                parts.append(0.30 * np.sign(np.sin(2 * np.pi * freq * t)) * np.exp(-5 * t))
            _generate_wav_file(p_pickup, np.concatenate(parts))

        # 3. Crash / collision
        p_crash = os.path.join(SOUNDS_DIR, "crash.wav")
        if not os.path.exists(p_crash):
            t = np.linspace(0, 0.38, int(sr * 0.38), False)
            rng = np.random.default_rng(42)
            noise = rng.uniform(-1.0, 1.0, len(t))
            boom = np.sign(np.sin(2 * np.pi * np.linspace(140, 38, len(t)) * t))
            env = np.exp(-7.5 * t)
            _generate_wav_file(p_crash, (0.55 * noise + 0.45 * boom) * env * 0.65)

        # 4. Nitro boost whoosh + power rise
        p_nitro = os.path.join(SOUNDS_DIR, "nitro.wav")
        if not os.path.exists(p_nitro):
            t = np.linspace(0, 0.45, int(sr * 0.45), False)
            rng = np.random.default_rng(7)
            noise = rng.uniform(-0.5, 0.5, len(t))
            sweep = 0.4 * np.sin(2 * np.pi * np.linspace(240, 920, len(t)) * t * 0.5)
            env = np.sin(np.pi * t / 0.45)
            _generate_wav_file(p_nitro, (noise + sweep) * env * 0.55)

        # 5. Brake screech
        p_brake = os.path.join(SOUNDS_DIR, "brake.wav")
        if not os.path.exists(p_brake):
            t = np.linspace(0, 0.22, int(sr * 0.22), False)
            rng = np.random.default_rng(13)
            squeal = 0.28 * np.sin(2 * np.pi * np.linspace(1750, 1380, len(t)) * t)
            grit = 0.15 * rng.uniform(-1.0, 1.0, len(t))
            _generate_wav_file(p_brake, (squeal + grit) * np.exp(-6 * t))

        # 6. Engine loop
        p_engine = os.path.join(SOUNDS_DIR, "engine.wav")
        if not os.path.exists(p_engine):
            t = np.linspace(0, 0.30, int(sr * 0.30), False)
            base = 0.18 * np.sin(2 * np.pi * 72 * t) + 0.10 * np.sign(np.sin(2 * np.pi * 108 * t))
            _generate_wav_file(p_engine, base)

        # 7. Menu click
        p_click = os.path.join(SOUNDS_DIR, "click.wav")
        if not os.path.exists(p_click):
            t = np.linspace(0, 0.045, int(sr * 0.045), False)
            _generate_wav_file(p_click, 0.32 * np.sign(np.sin(2 * np.pi * 740 * t)) * np.exp(-35 * t))

        # 8. Game over jingle
        p_gameover = os.path.join(SOUNDS_DIR, "gameover.wav")
        if not os.path.exists(p_gameover):
            notes = [(392.0, 0.16), (349.23, 0.16), (311.13, 0.18), (261.63, 0.42)]
            parts = []
            for freq, dur in notes:
                t = np.linspace(0, dur, int(sr * dur), False)
                parts.append(0.32 * np.sign(np.sin(2 * np.pi * freq * t)) * np.exp(-3.5 * t))
            _generate_wav_file(p_gameover, np.concatenate(parts))

        # 9. Level complete fanfare
        p_win = os.path.join(SOUNDS_DIR, "level_complete.wav")
        if not os.path.exists(p_win):
            notes = [(523.25, 0.10), (659.25, 0.10), (783.99, 0.10), (1046.5, 0.34)]
            parts = []
            for freq, dur in notes:
                t = np.linspace(0, dur, int(sr * dur), False)
                parts.append(0.34 * np.sign(np.sin(2 * np.pi * freq * t)) * np.exp(-3.0 * t))
            _generate_wav_file(p_win, np.concatenate(parts))

        # 10. Background racing chiptune loop (~6.4s seamless loop at 150 BPM)
        p_bgm = os.path.join(SOUNDS_DIR, "bgm_race.wav")
        if not os.path.exists(p_bgm):
            step_dur = 0.125
            bass_notes = [
                110.0, 110.0, 130.81, 146.83, 110.0, 110.0, 164.81, 146.83,
                98.0, 98.0, 110.0, 130.81, 146.83, 146.83, 164.81, 130.81,
            ] * 2
            lead_notes = [
                440.0, 523.25, 659.25, 523.25, 440.0, 523.25, 659.25, 783.99,
                392.0, 493.88, 587.33, 493.88, 587.33, 659.25, 783.99, 659.25,
            ] * 2
            chunks = []
            for b_f, l_f in zip(bass_notes, lead_notes):
                t = np.linspace(0, step_dur, int(sr * step_dur), False)
                bass = 0.14 * np.sign(np.sin(2 * np.pi * b_f * t))
                lead = 0.10 * np.sin(2 * np.pi * l_f * t) * np.exp(-6.0 * t)
                chunks.append(bass + lead)
            _generate_wav_file(p_bgm, np.concatenate(chunks))
    except Exception:
        pass


def load_sprite_safe(filename: str, fallback_fn) -> "pygame.Surface":
    """Load an image from assets/images/ via relative path or generate fallback."""
    import pygame

    path = os.path.join(IMAGES_DIR, filename)
    if os.path.exists(path):
        try:
            return pygame.image.load(path).convert_alpha()
        except Exception:
            pass
    return fallback_fn()


class SoundManager:
    """Manages retro SFX and looping racing music with safe mixer fallback."""

    def __init__(self, sound_enabled: bool = True, music_enabled: bool = True):
        import pygame

        self.available = False
        self.sound_enabled = sound_enabled
        self.music_enabled = music_enabled
        self.sounds: dict[str, "pygame.mixer.Sound"] = {}
        self.engine_channel = None
        self.music_playing = False

        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
            self.available = True
        except Exception:
            self.available = False
            return

        sound_names = [
            "coin", "pickup", "crash", "nitro", "brake",
            "engine", "click", "gameover", "level_complete",
        ]
        for name in sound_names:
            spath = os.path.join(SOUNDS_DIR, f"{name}.wav")
            if os.path.exists(spath):
                try:
                    snd = pygame.mixer.Sound(spath)
                    snd.set_volume(0.35 if name != "engine" else 0.16)
                    self.sounds[name] = snd
                except Exception:
                    pass

    def play(self, name: str) -> None:
        if not self.available or not self.sound_enabled:
            return
        snd = self.sounds.get(name)
        if snd is not None:
            try:
                snd.play()
            except Exception:
                pass

    def start_music(self) -> None:
        import pygame

        if not self.available or not self.music_enabled or self.music_playing:
            return
        bgm_path = os.path.join(SOUNDS_DIR, "bgm_race.wav")
        if os.path.exists(bgm_path):
            try:
                pygame.mixer.music.load(bgm_path)
                pygame.mixer.music.set_volume(0.28)
                pygame.mixer.music.play(-1)
                self.music_playing = True
            except Exception:
                pass

    def stop_music(self) -> None:
        import pygame

        if not self.available:
            return
        try:
            pygame.mixer.music.stop()
        except Exception:
            pass
        self.music_playing = False

    def set_engine_active(self, active: bool, boost: bool = False) -> None:
        if not self.available or not self.sound_enabled:
            self.stop_engine()
            return
        snd = self.sounds.get("engine")
        if snd is None:
            return
        try:
            if active:
                snd.set_volume(0.24 if boost else 0.14)
                if self.engine_channel is None or not self.engine_channel.get_busy():
                    self.engine_channel = snd.play(-1)
            else:
                self.stop_engine()
        except Exception:
            pass

    def stop_engine(self) -> None:
        if self.engine_channel is not None:
            try:
                self.engine_channel.stop()
            except Exception:
                pass
            self.engine_channel = None

