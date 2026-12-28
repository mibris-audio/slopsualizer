import os

from .gui.app import gui_colors
from .gui.widgets import Button, ColorInput, Dropdown, Slider, TextInput, Toggle, rgb_to_hex
from .modules import LABELS
from .theme import THEMES

NUMERIC_FIELDS = {
    "line_width": (1, 12), "bins": (16, 128), "bars": (4, 128), "length": (0.1, 1.0),
    "dots": (4, 64), "dot_size": (3, 40), "font_size": (12, 200), "size": (0.1, 0.95),
    "duty": (0.05, 0.9), "amount": (0.0, 2.0), "decay": (1.0, 12.0), "turns_per_beat": (0.1, 4.0),
}
BOOL_FIELDS = {"bold", "italic", "enabled"}
STR_FIELDS = {"align": ["center", "left", "right"]}


def settings_widgets(renderer, x, y, w):
    data = renderer.config.data
    widgets = []
    widgets.append(TextInput(x, y + 24, w, "fonts folder (drop .ttf/.otf here)",
                             data.get("fonts_dir", "assets/fonts"),
                             lambda v: data.__setitem__("fonts_dir", v)))
    widgets.append(TextInput(x, y + 78, w, "background image path",
                             data.get("background_image", ""),
                             lambda v: (data.__setitem__("background_image", v), renderer.reload_background())))
    theme_names = list(THEMES.keys())
    widgets.append(Dropdown(x, y + 132, w, "theme", theme_names,
                            theme_names.index(data.get("theme", "neon-dark")),
                            lambda v: renderer.set_theme(v)))
    widgets.append(ColorInput(x, y + 186, w, "MAIN override (whole program)",
                              data.get("overrides", {}).get("main", ""),
                              lambda v: renderer.set_override("main", v)))
    widgets.append(ColorInput(x, y + 240, w, "ALL MODULES override",
                              data.get("overrides", {}).get("all_modules", ""),
                              lambda v: renderer.set_override("all_modules", v)))
    ov = data.setdefault("theme_overrides", {})
    theme = THEMES.get(data.get("theme", "neon-dark"))
    for i, key in enumerate(["background", "panel", "text", "accent", "accent2"]):
        current = ov.get(key, getattr(theme, key))
        widgets.append(ColorInput(x, y + 294 + i * 54, w, f"theme: {key}", current,
                                  lambda v, k=key: ov.__setitem__(k, v)))
    widgets.append(Button(x, y + 294 + 5 * 54 + 8, (w - 16) // 2, 34, "Save config", renderer.save_config, accent=True))
    widgets.append(Button(x + (w + 16) // 2, y + 294 + 5 * 54 + 8, (w - 16) // 2, 34, "Close",
                          lambda: renderer.close_popup()))
    return widgets


def module_widgets(renderer, x, y, w, spec):
    widgets = []
    title = LABELS.get(spec["type"], spec["type"])
    for key, value in spec.items():
        if key in ("type", "cell"):
            continue
        cy = y + 24 + len(widgets) * 54
        if key in BOOL_FIELDS:
            widgets.append(Toggle(x, cy, w, key, bool(value), lambda v, k=key: spec.__setitem__(k, v)))
        elif key in STR_FIELDS:
            opts = STR_FIELDS[key]
            idx = opts.index(value) if value in opts else 0
            widgets.append(Dropdown(x, cy, w, key, opts, idx, lambda v, k=key: spec.__setitem__(k, v)))
        elif isinstance(value, (int, float)) and not isinstance(value, bool):
            lo, hi = NUMERIC_FIELDS.get(key, (0, 100))
            if isinstance(value, float):
                lo, hi = float(lo), float(hi)
            widgets.append(Slider(x, cy, w, key, lo, hi, value,
                                  lambda v, k=key: spec.__setitem__(k, v)))
        elif isinstance(value, str):
            current = value if value.startswith("#") else rgb_to_hex(renderer.config.resolve_color(value or "accent"))
            widgets.append(ColorInput(x, cy, w, key + ("" if value else " (empty=off)"), current,
                                      lambda v, k=key: spec.__setitem__(k, v)))
    by = y + 24 + len(widgets) * 54 + 8
    widgets.append(Button(x, by, (w - 16) // 2, 34, "Remove module",
                          lambda: renderer.remove_module(spec), accent=False))
    widgets.append(Button(x + (w + 16) // 2, by, (w - 16) // 2, 34, "Close",
                          lambda: renderer.close_popup(), accent=True))
    return widgets
