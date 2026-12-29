import os
from .widgets import Button, ColorInput, Dropdown, FoldHeader, Label, Slider, TextInput, Toggle, rgb_to_hex
from .modules import TEXT_MODULE_TYPES
from .theme import THEMES, SHAPE_THEMES

PANEL_SHAPES = ["theme"] + SHAPE_THEMES + ["cube"]

NUMERIC_FIELDS = {
    "line_width": (1, 12), "bins": (16, 128), "bars": (4, 128), "length": (0.1, 1.0),
    "dots": (4, 64), "dot_size": (3, 40), "font_size": (12, 200), "size": (0.1, 0.95),
    "duty": (0.05, 0.9), "amount": (0.0, 2.0), "decay": (1.0, 12.0), "turns_per_beat": (0.1, 4.0),
    "cols": (4, 48), "rows": (2, 24), "inner": (0.05, 0.45), "outer": (0.2, 0.49),
    "radius": (0.1, 0.45), "trail": (0.0, 1.0), "beats": (2, 8), "swing": (0.0, 1.0),
    "lift": (0.0, 1.0), "spread": (0.1, 0.5), "speed": (10.0, 300.0), "amplitude": (0.05, 0.5),
    "waves": (1.0, 6.0), "echoes": (2, 8), "tilt": (0.0, 1.2), "react": (0.0, 1.5), "depth": (0.01, 0.12), "scale": (0.4, 1.0),
}
BOOL_FIELDS = {"bold", "italic", "enabled"}
STR_FIELDS = {"align": ["center", "left", "right"],
              "shape": ["theme", "squircle", "circle", "sharp", "hexagon", "triangle", "diamond", "star", "cube"],
              "shape3d": ["cube", "sphere", "pyramid", "octahedron"],
              "fit": ["cover", "contain", "stretch"],
              "effect": ["none", "pulse", "gradient", "blink"],
              "orientation": ["horizontal", "vertical"],
              "panel_shape": PANEL_SHAPES}
TEXT_FIELDS = {"text", "path"}


def _cur_save(renderer, saves):
    real = [x for x in saves if x != "(none)"]
    if not real:
        return ""
    return getattr(renderer, "_last_save_pick", None) if getattr(renderer, "_last_save_pick", None) in real else real[0]


def settings_widgets(renderer, x, y, w):
    data = renderer.config.data
    audio = data.setdefault("audio", {"mode": "file", "path": "assets/audio/demo.wav", "loop": False, "device": None})
    widgets = []
    col_w = (w - 24) // 2
    rx = x + col_w + 24
    folded = getattr(renderer, "_folded", set())

    def section(col_x, cy, key, text):
        is_folded = key in folded

        def toggle(f, k=key):
            fld = getattr(renderer, "_folded", set())
            if f:
                fld.add(k)
            else:
                fld.discard(k)
            renderer._folded = fld

        widgets.append(FoldHeader(col_x, cy, col_w, text, is_folded, toggle))
        return cy + 30, is_folded

    # ---- left column ----
    cy, skip = section(x, y, "audio", "Audio")
    if not skip:
        modes = ["system", "mic", "file"]
        widgets.append(Dropdown(x, cy, col_w, "audio source", modes,
                                modes.index(audio.get("mode", "file")), renderer.set_audio_mode))
        widgets.append(TextInput(x, cy + 54, col_w, "audio file path", audio.get("path", ""),
                                 renderer.set_audio_path))
        widgets.append(TextInput(x, cy + 108, col_w, "audio folder", renderer.browse_folder,
                                 lambda v: setattr(renderer, "browse_folder", v)))
        half = col_w // 2 - 4
        widgets.append(Button(x, cy + 162, half, 30, "Open in explorer",
                              lambda: renderer.open_explorer(renderer.browse_folder), accent=True))
        widgets.append(Button(x + half + 8, cy + 162, half, 30, "Refresh",
                              lambda: renderer.refresh_files()))
        files = ["(none in folder)"] + renderer.audio_files()
        cur = audio.get("path", "")
        cur_name = os.path.basename(cur) if cur else "(none in folder)"
        widgets.append(Dropdown(x, cy + 202, col_w, "pick audio file", files,
                                files.index(cur_name) if cur_name in files else 0,
                                lambda v: renderer.set_audio_path(
                                    "" if v == "(none in folder)" else os.path.join(renderer.browse_folder, v))))
        cy += 246
    cy, skip = section(x, cy, "playback", "Playback & device")
    if not skip:
        widgets.append(Toggle(x, cy, col_w, "loop file", bool(audio.get("loop", False)),
                              renderer.set_audio_loop))
        widgets.append(Slider(x, cy + 40, col_w, "countdown before file (s)", 0, 10,
                              int(audio.get("countdown", 0) or 0),
                              lambda v: audio.__setitem__("countdown", int(v))))
        devs = renderer.audio_devices()
        current = audio.get("device")
        label = audio.get("device_name") or ("default" if current is None else next((d for d in devs if d.startswith(f"[{current}]")), "default"))
        widgets.append(Dropdown(x, cy + 94, col_w, "audio device", devs,
                                devs.index(label) if label in devs else 0, renderer.set_audio_device))
        widgets.append(Label(x, cy + 142, col_w, renderer.audio_status or " ", size=15, color_key="accent"))
        widgets.append(Slider(x, cy + 178, col_w, "sensitivity", 0.5, 20.0,
                              float(data.get("sensitivity", 4.0)), renderer.set_sensitivity, fmt="{:.1f}", step=0.5))
        cy += 232
    cy, skip = section(x, cy, "window", "Window, grid & panels")
    if not skip:
        modes = ["borderless", "fullscreen", "windowed"]
        widgets.append(Dropdown(x, cy, col_w, "window mode", modes,
                                modes.index(data.get("window_mode", "borderless")), renderer.apply_window_mode))
        resolutions = ["1280x720", "1600x900", "1920x1080", "2560x1440", "3840x2160"]
        current_res = f"{data['window']['width']}x{data['window']['height']}"
        if current_res not in resolutions:
            resolutions.append(current_res)
        widgets.append(Dropdown(x, cy + 54, col_w, "resolution", resolutions,
                                resolutions.index(current_res), renderer.set_resolution))
        widgets.append(Toggle(x, cy + 108, col_w, "refuse overlapping moves", bool(data.get("auto_fit", True)),
                              renderer.set_auto_fit))
        ovr = data.setdefault("overrides", {})
        widgets.append(Toggle(x, cy + 152, col_w, "override ALL panel alpha", bool(ovr.get("panel_alpha_on", False)),
                              lambda v: ovr.__setitem__("panel_alpha_on", v)))
        widgets.append(Slider(x, cy + 196, col_w, "panel alpha (all)", 0, 255,
                              int(ovr.get("panel_alpha") or 220),
                              lambda v: ovr.__setitem__("panel_alpha", int(v))))
        cy += 250
    cy, skip = section(x, cy, "saves", "Saved configurations")
    if not skip:
        save_name = getattr(renderer, "_save_name", "my setup")
        widgets.append(TextInput(x, cy, col_w, "configuration name", save_name,
                                 lambda v: setattr(renderer, "_save_name", v)))
        widgets.append(Button(x, cy + 54, col_w, 34, "Save configuration",
                              lambda: renderer.save_named(getattr(renderer, "_save_name", "save")), accent=True))
        saves = ["(none)"] + renderer.list_saves()
        cur_save = data.get("default_save", "")
        widgets.append(Dropdown(x, cy + 98, col_w, "saved configurations", saves,
                                saves.index(cur_save) if cur_save in saves else 0,
                                lambda v: setattr(renderer, "_last_save_pick", v)))
        bthird = (col_w - 16) // 3
        widgets.append(Button(x, cy + 142, bthird, 30, "Load",
                            lambda: renderer.load_named(_cur_save(renderer, saves))))
        widgets.append(Button(x + bthird + 8, cy + 142, bthird, 30, "Set default",
                            lambda: renderer.set_default_save(_cur_save(renderer, saves))))
        widgets.append(Button(x + 2 * (bthird + 8), cy + 142, bthird, 30, "Delete",
                            lambda: renderer.delete_save(_cur_save(renderer, saves))))
        cy += 182

    # ---- right column ----
    cy, skip = section(rx, y, "theme", "Theme")
    if not skip:
        theme_names = list(THEMES.keys())
        widgets.append(Dropdown(rx, cy, col_w, "color theme", theme_names,
                                theme_names.index(data.get("theme", "neon-dark")),
                                lambda v: renderer.set_theme(v)))
        shape = data.get("shape_theme", "squircle")
        widgets.append(Dropdown(rx, cy + 54, col_w, "shape theme", SHAPE_THEMES,
                                SHAPE_THEMES.index(shape) if shape in SHAPE_THEMES else 0,
                                lambda v: renderer.set_shape_theme(v)))
        fonts = renderer.font_options()
        cur_font = data.get("theme_overrides", {}).get("font", "")
        cur_label = cur_font if cur_font in fonts else "(default: DejaVu Sans Mono)"
        widgets.append(Dropdown(rx, cy + 108, col_w, "module font", fonts,
                                fonts.index(cur_label), renderer.set_font))
        widgets.append(TextInput(rx, cy + 162, col_w, "fonts folder (drop .ttf/.otf here)",
                                 data.get("fonts_dir", "assets/fonts"),
                                 lambda v: data.__setitem__("fonts_dir", v)))
        widgets.append(TextInput(rx, cy + 216, col_w, "background image path",
                                 data.get("background_image", ""),
                                 lambda v: (data.__setitem__("background_image", v), renderer.reload_background())))
        cy += 260
    cy, skip = section(rx, cy, "colors", "Color overrides")
    if not skip:
        widgets.append(ColorInput(rx, cy, col_w, "MAIN override (whole program)",
                                  data.get("overrides", {}).get("main", ""),
                                  lambda v: renderer.set_override("main", v)))
        widgets.append(ColorInput(rx, cy + 50, col_w, "ALL MODULES override",
                                  data.get("overrides", {}).get("all_modules", ""),
                                  lambda v: renderer.set_override("all_modules", v)))
        ov = data.setdefault("theme_overrides", {})
        theme = THEMES.get(data.get("theme", "neon-dark"))
        for i, key in enumerate(["background", "panel", "text", "accent", "accent2"]):
            current = ov.get(key, getattr(theme, key))
            widgets.append(ColorInput(rx, cy + 100 + i * 50, col_w, f"theme: {key}", current,
                                      lambda v, k=key: ov.__setitem__(k, v)))
        cy += 350
    cy, skip = section(rx, cy, "grid", "Grid size (16:9)")
    if not skip:
        grid = data.setdefault("grid", {"cols": 16, "rows": 9, "gap": 4, "margin": 48})
        widgets.append(Slider(rx, cy, col_w, "grid columns", 16, 48, grid["cols"],
                              lambda v: renderer.set_grid("cols", v)))
        widgets.append(Slider(rx, cy + 48, col_w, "grid rows", 9, 27, grid["rows"],
                              lambda v: renderer.set_grid("rows", v)))
        cy += 106
    by = cy + 10
    third = (col_w - 16) // 3
    widgets.append(Button(rx, by, third, 34, "Save config", renderer.save_config, accent=True))
    widgets.append(Button(rx + third + 8, by, third, 34, "Reset modules",
                          renderer.reset_preset))
    widgets.append(Button(rx + 2 * (third + 8), by, third, 34, "Close",
                          lambda: renderer.close_popup()))
    return widgets


def module_widgets(renderer, x, y, w, spec):
    widgets = []
    if spec.get("type") in TEXT_MODULE_TYPES:
        fonts = renderer.font_options()
        cur = spec.get("font", "")
        cur_label = cur if cur in fonts else "(default: DejaVu Sans Mono)"
        widgets.append(Dropdown(x, y + 24, w, "font", fonts, fonts.index(cur_label),
                                lambda v: spec.__setitem__("font", "" if v.startswith("(default") else v)))
    for key, value in spec.items():
        if key in ("type", "cell", "panel_alpha", "font"):
            continue

        cy = y + 24 + len(widgets) * 54
        if key in BOOL_FIELDS:
            widgets.append(Toggle(x, cy, w, key, bool(value), lambda v, k=key: spec.__setitem__(k, v)))
        elif key in TEXT_FIELDS:
            widgets.append(TextInput(x, cy, w, key, str(value), lambda v, k=key: spec.__setitem__(k, v)))
        elif key in STR_FIELDS:
            opts = STR_FIELDS[key]
            idx = opts.index(value) if value in opts else 0
            widgets.append(Dropdown(x, cy, w, key, opts, idx, lambda v, k=key: spec.__setitem__(k, v)))
        elif isinstance(value, (int, float)) and not isinstance(value, bool):
            lo, hi = NUMERIC_FIELDS.get(key, (0, 100))
            if isinstance(value, float):
                lo, hi = float(lo), float(hi)
                step = 0.05 if key == "scale" else 0.1
                widgets.append(Slider(x, cy, w, key, lo, hi, value,
                                      lambda v, k=key: spec.__setitem__(k, float(v)), step=step))
            else:
                widgets.append(Slider(x, cy, w, key, int(lo), int(hi), int(value),
                                      lambda v, k=key: spec.__setitem__(k, int(round(v)))))
        elif isinstance(value, str):
            current = value if value.startswith("#") else rgb_to_hex(renderer.config.resolve_color(value or "accent"))
            widgets.append(ColorInput(x, cy, w, key + ("" if value else " (empty=off)"), current,
                                      lambda v, k=key: spec.__setitem__(k, v)))
    widgets.append(Slider(x, y + 24 + len(widgets) * 54, w, "panel alpha", 0, 255,
                          int(spec.get("panel_alpha", 220)),
                          lambda v: spec.__setitem__("panel_alpha", int(v))))
    by = y + 24 + (len(widgets) + 1) * 54 + 8
    widgets.append(Button(x, by, (w - 16) // 2, 34, "Remove module",
                          lambda: renderer.remove_module(spec), accent=False))
    widgets.append(Button(x + (w + 16) // 2, by, (w - 16) // 2, 34, "Close",
                          lambda: renderer.close_popup(), accent=True))
    return widgets
