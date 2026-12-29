import copy
import json
import os

from .presets import preset_for
from .theme import Theme, get_theme

DEFAULT_CONFIG = {
    "window": {"width": 1920, "height": 1080, "fps": 120},
    "window_mode": "borderless",
    "sensitivity": 4.0,
    "auto_fit": True,
    "theme": "neon-dark",
    "shape_theme": "squircle",
    "theme_overrides": {},
    "overrides": {"main": "", "all_modules": "", "panel_alpha": "", "panel_alpha_on": False},
    "audio": {"mode": "system", "path": "assets/audio/demo.wav", "loop": False, "device": None, "countdown": 0},
    "bpm": 112,
    "background_image": "",
    "fonts_dir": "assets/fonts",
    "grid": {"cols": 16, "rows": 9, "gap": 4, "margin": 48},
    "modules": [
    {
        "type": "echo_text",
        "cell": {
            "col": 5,
            "row": 3,
            "col_span": 6,
            "row_span": 3
        },
        "text": "Slopsualizer",
        "color": "text",
        "color2": "accent",
        "font_size": 72,
        "echoes": 5,
        "bold": False,
        "italic": False
    },
    {
        "type": "oscilloscope",
        "cell": {
            "col": 0,
            "row": 0,
            "col_span": 5,
            "row_span": 5
        },
        "color": "accent",
        "line_width": 3
    },
    {
        "type": "bars",
        "cell": {
            "col": 0,
            "row": 5,
            "col_span": 5,
            "row_span": 4
        },
        "color": "accent2",
        "color2": "accent",
        "bars": 24,
        "shape": "theme"
    },
    {
        "type": "input",
        "cell": {
            "col": 5,
            "row": 0,
            "col_span": 6,
            "row_span": 3
        },
        "color": "text",
        "font_size": 44,
        "align": "center",
        "bold": False,
        "italic": False
    },
    {
        "type": "vu",
        "cell": {
            "col": 5,
            "row": 6,
            "col_span": 6,
            "row_span": 3
        },
        "color": "accent",
        "color2": "accent2",
        "shape": "theme"
    },
    {
        "type": "spectrogram",
        "cell": {
            "col": 11,
            "row": 0,
            "col_span": 5,
            "row_span": 5
        },
        "color": "accent2",
        "color2": "accent",
        "bins": 48
    },
    {
        "type": "bpm",
        "cell": {
            "col": 11,
            "row": 5,
            "col_span": 2,
            "row_span": 4
        },
        "color": "text",
        "font_size": 40,
        "bold": False,
        "italic": False
    },
    {
        "type": "pulse",
        "cell": {
            "col": 13,
            "row": 5,
            "col_span": 3,
            "row_span": 4
        },
        "color": "accent2",
        "size": 0.35,
        "amount": 0.6,
        "decay": 4.0,
        "shape": "theme"
    }
],
}


def _hex_to_rgb(value):
    value = value.lstrip("#")
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))


class Config:
    def __init__(self, data):
        self.data = data
        theme_name = data.get("theme", "neon-dark")
        overrides = data.get("theme_overrides", {})
        theme = get_theme(theme_name)
        for key, value in overrides.items():
            if hasattr(theme, key):
                setattr(theme, key, value)
        self.theme: Theme = theme
        self.shape_theme = data.get("shape_theme", theme.shape or "squircle")
        self.window = data.get("window", DEFAULT_CONFIG["window"])
        self.background_image = data.get("background_image", "")
        self.fonts_dir = data.get("fonts_dir", "assets/fonts")
        if "grid" in data:
            self.grid = data["grid"]
        else:
            self.grid = {"cols": 16, "rows": 9, "gap": 4, "margin": 48}
            data["grid"] = dict(self.grid)
        self.modules = data.get("modules") or preset_for(theme_name, (16, 9))
        self.overrides = data.get("overrides", DEFAULT_CONFIG["overrides"])

    def resolve_color(self, value, fallback="#ffffff"):
        if isinstance(value, str) and value in ("accent", "accent2", "text", "panel", "background"):
            value = getattr(self.theme, value)
        if isinstance(value, str):
            return _hex_to_rgb(value)
        return _hex_to_rgb(fallback)

    @classmethod
    def load(cls, path=None):
        if path and os.path.exists(path):
            with open(path, "r", encoding="utf-8") as fh:
                data = json.load(fh)
            merged = _deep_merge(DEFAULT_CONFIG, data)
            return cls(merged)
        return cls(_deep_merge(DEFAULT_CONFIG, {}))

    @classmethod
    def load_with_default_save(cls, path=None):
        cfg = cls.load(path)
        name = cfg.data.get("default_save")
        save_path = os.path.join("saves", (name or "") + ".json")
        if name and os.path.exists(save_path):
            with open(save_path, "r", encoding="utf-8") as fh:
                payload = json.load(fh)
            audio = dict(payload.get("audio", {}))
            for k in ("mode", "device", "device_name"):
                audio.pop(k, None)
            cur = dict(cfg.data.get("audio", {}))
            for k in ("mode", "device", "device_name"):
                if k in cur:
                    audio[k] = cur[k]
            payload["audio"] = audio
            payload.pop("default_save", None)
            cfg.data.update(payload)
            cfg = cls(cfg.data)
        return cfg


def _deep_merge(base, override):
    result = copy.deepcopy(base)
    for key, value in override.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = _deep_merge(result[key], value)
        else:
            result[key] = value
    return result
