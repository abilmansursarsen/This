import json
import os

SETTINGS_FILE = "settings.json"
LEADERBOARD_FILE = "leaderboard.json"

DEFAULT_SETTINGS = {
    "sound": True,
    "car_color": "blue",
    "difficulty": "normal"
}

CAR_COLORS = {
    "blue": (40, 120, 255),
    "red": (230, 60, 60),
    "green": (60, 200, 100),
    "yellow": (240, 210, 60),
    "purple": (170, 90, 230)
}

DIFFICULTY = {
    "easy": {"traffic": 0.018, "obstacles": 0.012, "speed": 5},
    "normal": {"traffic": 0.026, "obstacles": 0.018, "speed": 6},
    "hard": {"traffic": 0.038, "obstacles": 0.026, "speed": 7}
}


def load_json(filename, default):
    if not os.path.exists(filename):
        save_json(filename, default)
        return default.copy() if isinstance(default, dict) else list(default)
    try:
        with open(filename, "r", encoding="utf-8") as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError):
        save_json(filename, default)
        return default.copy() if isinstance(default, dict) else list(default)


def save_json(filename, data):
    with open(filename, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)


def load_settings():
    data = load_json(SETTINGS_FILE, DEFAULT_SETTINGS)
    fixed = DEFAULT_SETTINGS.copy()
    fixed.update(data)
    if fixed["car_color"] not in CAR_COLORS:
        fixed["car_color"] = "blue"
    if fixed["difficulty"] not in DIFFICULTY:
        fixed["difficulty"] = "normal"
    return fixed


def save_settings(settings):
    save_json(SETTINGS_FILE, settings)


def load_leaderboard():
    data = load_json(LEADERBOARD_FILE, [])
    if not isinstance(data, list):
        data = []
    return data


def add_score(name, score, distance, coins):
    leaderboard = load_leaderboard()
    leaderboard.append({
        "name": name,
        "score": int(score),
        "distance": int(distance),
        "coins": int(coins)
    })
    leaderboard.sort(key=lambda item: item["score"], reverse=True)
    leaderboard = leaderboard[:10]
    save_json(LEADERBOARD_FILE, leaderboard)
    return leaderboard
