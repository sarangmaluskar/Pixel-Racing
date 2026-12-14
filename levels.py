"""
levels.py - Racing level definitions, environment color themes (city, desert,
forest), and difficulty-scaled level configuration helpers.
"""

from settings import DIFFICULTIES

LEVELS = [
    {
        "level_num": 1,
        "name": "Metro Outskirts",
        "environment": "city",
        "night_mode": False,
        "target_distance": 1600,
        "base_traffic_speed": 230,
        "spawn_interval": 1.15,
        "max_enemies": 6,
        "obstacle_chance": 0.12,
        "rival_chance": 0.18,
        "coin_reward": 40,
        "description": "Hit the city expressway. Dodge commuters and collect coins!",
        "theme": {
            "shoulder_bg": (56, 64, 78),
            "sidewalk": (92, 98, 112),
            "road": (48, 52, 62),
            "road_alt": (44, 48, 58),
            "lane_mark": (235, 235, 240),
            "center_line": (255, 200, 50),
            "curb_a": (210, 48, 55),
            "curb_b": (235, 235, 240),
        },
    },
    {
        "level_num": 2,
        "name": "Sunbaked Dunes",
        "environment": "desert",
        "night_mode": False,
        "target_distance": 2100,
        "base_traffic_speed": 265,
        "spawn_interval": 1.00,
        "max_enemies": 7,
        "obstacle_chance": 0.20,
        "rival_chance": 0.24,
        "coin_reward": 60,
        "description": "Scorching desert straightaway. Watch for roadwork barriers!",
        "theme": {
            "shoulder_bg": (212, 168, 98),
            "sidewalk": (188, 142, 78),
            "road": (62, 58, 56),
            "road_alt": (58, 54, 52),
            "lane_mark": (245, 225, 175),
            "center_line": (255, 175, 45),
            "curb_a": (220, 120, 40),
            "curb_b": (245, 232, 195),
        },
    },
    {
        "level_num": 3,
        "name": "Pinewood Pass",
        "environment": "forest",
        "night_mode": False,
        "target_distance": 2600,
        "base_traffic_speed": 295,
        "spawn_interval": 0.90,
        "max_enemies": 8,
        "obstacle_chance": 0.24,
        "rival_chance": 0.28,
        "coin_reward": 80,
        "description": "Tall pines and slick timber curves. Mind the oil slicks!",
        "theme": {
            "shoulder_bg": (38, 102, 54),
            "sidewalk": (48, 122, 66),
            "road": (50, 54, 58),
            "road_alt": (46, 50, 54),
            "lane_mark": (225, 238, 225),
            "center_line": (245, 210, 60),
            "curb_a": (200, 55, 55),
            "curb_b": (235, 240, 235),
        },
    },
    {
        "level_num": 4,
        "name": "Neon Downtown",
        "environment": "city",
        "night_mode": True,
        "target_distance": 3100,
        "base_traffic_speed": 325,
        "spawn_interval": 0.80,
        "max_enemies": 9,
        "obstacle_chance": 0.26,
        "rival_chance": 0.34,
        "coin_reward": 100,
        "description": "Midnight city sprint under neon lights. Heavy rival traffic!",
        "theme": {
            "shoulder_bg": (22, 26, 42),
            "sidewalk": (40, 46, 68),
            "road": (30, 34, 46),
            "road_alt": (26, 30, 42),
            "lane_mark": (0, 225, 255),
            "center_line": (255, 60, 150),
            "curb_a": (0, 210, 240),
            "curb_b": (255, 55, 135),
        },
    },
    {
        "level_num": 5,
        "name": "Canyon Scorcher",
        "environment": "desert",
        "night_mode": False,
        "target_distance": 3600,
        "base_traffic_speed": 355,
        "spawn_interval": 0.72,
        "max_enemies": 10,
        "obstacle_chance": 0.30,
        "rival_chance": 0.38,
        "coin_reward": 130,
        "description": "Red-rock desert gauntlet packed with freight trucks & rivals.",
        "theme": {
            "shoulder_bg": (182, 92, 54),
            "sidewalk": (156, 76, 44),
            "road": (56, 50, 50),
            "road_alt": (51, 45, 45),
            "lane_mark": (250, 220, 165),
            "center_line": (255, 145, 35),
            "curb_a": (195, 55, 45),
            "curb_b": (245, 220, 165),
        },
    },
    {
        "level_num": 6,
        "name": "Redwood Apex",
        "environment": "forest",
        "night_mode": True,
        "target_distance": 4200,
        "base_traffic_speed": 385,
        "spawn_interval": 0.65,
        "max_enemies": 11,
        "obstacle_chance": 0.32,
        "rival_chance": 0.45,
        "coin_reward": 180,
        "description": "Championship twilight run through ancient redwoods. Full throttle!",
        "theme": {
            "shoulder_bg": (22, 56, 38),
            "sidewalk": (30, 72, 48),
            "road": (36, 42, 46),
            "road_alt": (32, 38, 42),
            "lane_mark": (140, 245, 175),
            "center_line": (255, 210, 60),
            "curb_a": (220, 60, 70),
            "curb_b": (140, 245, 175),
        },
    },
]

TOTAL_LEVELS = len(LEVELS)


def get_level_config(level_num: int, difficulty_name: str = "Normal") -> dict:
    """Return a copy of the level config scaled by the chosen difficulty."""
    idx = max(0, min(level_num - 1, TOTAL_LEVELS - 1))
    base = dict(LEVELS[idx])
    base["theme"] = dict(LEVELS[idx]["theme"])

    diff = DIFFICULTIES.get(difficulty_name, DIFFICULTIES["Normal"])
    base["difficulty_name"] = difficulty_name
    base["base_traffic_speed"] = base["base_traffic_speed"] * diff["traffic_speed_mult"]
    base["spawn_interval"] = max(0.38, base["spawn_interval"] / diff["spawn_rate_mult"])
    base["fuel_drain_mult"] = diff["fuel_drain_mult"]
    base["damage_mult"] = diff["damage_mult"]
    base["score_mult"] = diff["score_mult"]
    base["ai_aggression"] = diff["ai_aggression"]
    return base
