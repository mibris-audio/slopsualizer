import copy
import json
import os
import time

import numpy as np
import pygame

from ..anim import ease_out_cubic
from ..config import DEFAULT_CONFIG, Config, _hex_to_rgb
from ..layout import compute_rects
from ..modules import REGISTRY, LABELS
from ..theme import THEMES
from .widgets import Button, ColorInput, Dropdown, Slider, TextInput, Toggle, rgb_to_hex

SECTIONS = ["General", "Audio", "Theme", "Colors", "Background & Font", "Modules"]
MODULE_LABELS = LABELS


class FakeEngine:
    def __init__(self):
        self.t = 0.0

    def get_waveform(self, n):
        self.t += 0.03
        x = np.linspace(self.t, self.t + n / 2000.0, n)
        return (0.6 * np.sin(2 * np.pi * 3 * x) + 0.3 * np.sin(2 * np.pi * 7 * x)).astype(np.float32)

    def get_spectrum(self, bins):
        self.t += 0.0
        b = np.arange(bins)
        peaks = 0.8 * np.exp(-((b - (8 + 4 * np.sin(self.t * 2))) ** 2) / 6) \
            + 0.6 * np.exp(-((b - (30 + 6 * np.sin(self.t * 1.3))) ** 2) / 10) \
            + 0.3 * np.exp(-((b - 48) ** 2) / 14)
        return np.clip(peaks, 0, 1).astype(np.float32)


def gui_colors(data):
    theme = Config(data).theme
    return {
        "bg": _hex_to_rgb(theme.background),
        "panel": _hex_to_rgb("#1a1a24"),
        "panel2": _hex_to_rgb("#262633"),
        "text": _hex_to_rgb(theme.text),
        "muted": _hex_to_rgb("#9a9aad"),
        "accent": _hex_to_rgb(theme.accent),
    }


class GuiApp:
    def __init__(self, args, config_path=None):
        self.args = args
        self.config_path = config_path or args.config or "config.json"
        loaded = Config.load(args.config) if args.config else Config.load(None)
        self.data = copy.deepcopy(loaded.data)
        self.section = "General"
        self.widgets = []
        self.done = False
        self.run_requested = False
        self.status = ""
        self.status_t = 0.0
        self.slide = 1.0
        self.sel_module = 0
        self.add_type = "oscilloscope"
        self.engine = FakeEngine()
        self.sidebar_widgets = []
        self.section_widgets = []
        self.bottom_widgets = []
        self.all_widgets = []
        self._pv_cache = []
        pygame.init()
        pygame.event.set_allowed(None)
        self.screen = pygame.display.set_mode((1120, 720))
        pygame.display.set_caption("slopsualizer — config")
        self.clock = pygame.time.Clock()

    def set_status(self, msg):
        self.status = msg
        self.status_t = time.time()

    def save(self):
        with open(self.config_path, "w", encoding="utf-8") as fh:
            json.dump(self.data, fh, indent=2)
        self.set_status(f"saved to {self.config_path}")

    def load(self):
        if os.path.exists(self.config_path):
            with open(self.config_path, "r", encoding="utf-8") as fh:
                from ..config import _deep_merge
                self.data = _deep_merge(DEFAULT_CONFIG, json.load(fh))
            self.set_status(f"loaded {self.config_path}")
        else:
            self.set_status(f"no file {self.config_path} yet")

    def reset(self):
        self.data = copy.deepcopy(DEFAULT_CONFIG)
        self.set_status("reset to defaults")

    def run(self):
        while not self.done:
            dt = self.clock.tick(60) / 1000.0
            mouse = pygame.mouse.get_pos()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.done = True
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    self.done = True
                elif event.type == getattr(pygame, "DROPFILE", -1):
                    path = event.file
                    ext = os.path.splitext(path)[1].lower()
                    if ext in (".mp3", ".wav", ".flac", ".ogg", ".m4a"):
                        self.data.setdefault("audio", {})["path"] = path
                        self.data["audio"]["mode"] = "file"
                    elif ext in (".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp"):
                        self.data["background_image"] = path
                else:
                    for w in self.all_widgets:
                        if w.handle(event):
                            break
            from .widgets import transfer_state
            prev = getattr(self, "_prev_all", [])
            self.sidebar_widgets = []
            self.section_widgets = []
            self.bottom_widgets = []
            self.draw(mouse, dt)
            self.all_widgets = self.sidebar_widgets + self.section_widgets + self.bottom_widgets
            transfer_state(prev, self.all_widgets)
            self._prev_all = self.all_widgets
            pygame.display.flip()
        pygame.quit()
        return self.run_requested

    def draw(self, mouse, dt):
        colors = gui_colors(self.data)
        self.screen.fill(colors["bg"])
        self._draw_sidebar(colors)
        self._draw_section(colors, dt)
        self._draw_preview(colors, dt)
        self._draw_bottom_bar(colors)
        allw = self.sidebar_widgets + self.section_widgets + self.bottom_widgets
        for w in allw:
            if not getattr(w, "open", False):
                w.update(dt, mouse)
                w.draw(self.screen, None, colors)
        for w in allw:
            if getattr(w, "open", False):
                w.draw(self.screen, None, colors)
        if self.status and time.time() - self.status_t < 3:
            f = pygame.font.Font(None, 18)
            surf = f.render(self.status, True, colors["accent"])
            self.screen.blit(surf, (216, 690))

    def _draw_sidebar(self, colors):
        pygame.draw.rect(self.screen, colors["panel"], (0, 0, 200, 720))
        f = pygame.font.Font(None, 30)
        title = f.render("slopsualizer", True, colors["accent"])
        self.screen.blit(title, (16, 18))
        for i, name in enumerate(SECTIONS):
            r = pygame.Rect(12, 70 + i * 46, 176, 38)
            active = name == self.section
            pygame.draw.rect(self.screen, colors["panel2"] if active else colors["panel"], r, border_radius=10)
            if active:
                pygame.draw.rect(self.screen, colors["accent"], r, width=1, border_radius=10)
            f = pygame.font.Font(None, 20)
            label = f.render(name, True, colors["text"])
            self.screen.blit(label, (r.centerx - label.get_width() // 2, r.centery - label.get_height() // 2))
            self.sidebar_widgets.append(Button(r.x, r.y, r.width, r.height, name, lambda n=name: self._switch(n)))

    def _switch(self, name):
        if name != self.section:
            self.section = name
            self.slide = 0.0

    def _draw_bottom_bar(self, colors):
        pygame.draw.rect(self.screen, colors["panel"], (0, 660, 1120, 60))
        y = 672
        self.bottom_widgets.append(Button(212, y, 90, 34, "Save", self.save, accent=True))
        self.bottom_widgets.append(Button(310, y, 90, 34, "Load", self.load))
        self.bottom_widgets.append(Button(408, y, 90, 34, "Reset", self.reset))
        self.bottom_widgets.append(Button(920, y, 90, 34, "Close", lambda: setattr(self, "done", True)))
        self.bottom_widgets.append(Button(1018, y, 90, 34, "Run", self._request_run, accent=True))
        self.bottom_widgets.append(TextInput(510, y + 2, 400, "config path", self.config_path,
                                             lambda v: setattr(self, "config_path", v)))

    def _request_run(self):
        self.save()
        self.run_requested = True
        self.done = True

    def _draw_section(self, colors, dt):
        x0 = 216
        w = 580
        slide_off = int((1.0 - ease_out_cubic(self.slide)) * 40)
        self.slide = min(1.0, self.slide + dt * 4)
        area = pygame.Rect(x0, 20, w, 630)
        pygame.draw.rect(self.screen, colors["panel"], area, border_radius=14)
        surf = pygame.Surface((w, 630), pygame.SRCALPHA)
        if self.section == "General":
            self._section_general(surf, 20, 20, w - 40)
        elif self.section == "Audio":
            self._section_audio(surf, 20, 20, w - 40)
        elif self.section == "Theme":
            self._section_theme(surf, 20, 20, w - 40)
        elif self.section == "Colors":
            self._section_colors(surf, 20, 20, w - 40)
        elif self.section == "Background & Font":
            self._section_bg_font(surf, 20, 20, w - 40)
        elif self.section == "Modules":
            self._section_modules(surf, 20, 20, w - 40)
        self.screen.blit(surf, (x0 + slide_off, 20))

    def _section_general(self, surf, x, y, w):
        win = self.data["window"]
        grid = self.data["grid"]
        self.section_widgets.append(Slider(x, y, w, "window width", 640, 2560, win["width"], lambda v: win.__setitem__("width", int(v))))
        self.section_widgets.append(Slider(x, y + 48, w, "window height", 360, 1440, win["height"], lambda v: win.__setitem__("height", int(v))))
        self.section_widgets.append(Slider(x, y + 96, w, "fps", 30, 144, win["fps"], lambda v: win.__setitem__("fps", int(v))))
        self.section_widgets.append(Slider(x, y + 144, w, "grid columns", 1, 16, grid["cols"], lambda v: grid.__setitem__("cols", int(v))))
        self.section_widgets.append(Slider(x, y + 192, w, "grid rows", 1, 9, grid["rows"], lambda v: grid.__setitem__("rows", int(v))))
        self.section_widgets.append(Slider(x, y + 240, w, "grid gap", 0, 64, grid["gap"], lambda v: grid.__setitem__("gap", int(v))))
        self.section_widgets.append(Slider(x, y + 288, w, "grid margin", 0, 96, grid["margin"], lambda v: grid.__setitem__("margin", int(v))))

    def _section_audio(self, surf, x, y, w):
        audio = self.data.setdefault("audio", {"mode": "file", "path": "assets/audio/demo.wav", "loop": False, "device": None})
        modes = ["system", "mic", "file"]
        self.section_widgets.append(Dropdown(x, y + 20, w, "audio source", modes,
                                             modes.index(audio.get("mode", "mic")),
                                             lambda v: audio.__setitem__("mode", v)))
        self.section_widgets.append(TextInput(x, y + 74, w, "audio file path", audio.get("path", ""),
                                              lambda v: audio.__setitem__("path", v)))
        self.section_widgets.append(Toggle(x, y + 128, w, "loop file", bool(audio.get("loop", False)),
                                           lambda v: audio.__setitem__("loop", v)))
        self.section_widgets.append(Slider(x, y + 176, w, "countdown before file (s)", 0, 10,
                                           int(audio.get("countdown", 0) or 0),
                                           lambda v: audio.__setitem__("countdown", int(v))))

    def _section_theme(self, surf, x, y, w):
        from ..theme import SHAPE_THEMES
        self.section_widgets.append(Dropdown(x, y + 20, w, "color theme", list(THEMES.keys()),
                                             list(THEMES.keys()).index(self.data.get("theme", "neon-dark")),
                                             lambda v: self.data.__setitem__("theme", v)))
        shape = self.data.get("shape_theme", "squircle")
        self.section_widgets.append(Dropdown(x, y + 74, w, "shape theme", SHAPE_THEMES,
                                             SHAPE_THEMES.index(shape) if shape in SHAPE_THEMES else 0,
                                             lambda v: self.data.__setitem__("shape_theme", v)))

    def _section_colors(self, surf, x, y, w):
        ov = self.data.setdefault("theme_overrides", {})
        theme = THEMES.get(self.data.get("theme", "neon-dark"))
        for i, key in enumerate(["background", "panel", "text", "accent", "accent2"]):
            current = ov.get(key, getattr(theme, key))
            self.section_widgets.append(ColorInput(x, y + 24 + i * 56, w, key, current,
                                           lambda v, k=key: ov.__setitem__(k, v)))

    def _section_bg_font(self, surf, x, y, w):
        self.section_widgets.append(TextInput(x, y + 20, w, "background image path", self.data.get("background_image", ""),
                                      lambda v: self.data.__setitem__("background_image", v)))
        self.section_widgets.append(TextInput(x, y + 74, w, "fonts folder", self.data.get("fonts_dir", "assets/fonts"),
                                      lambda v: self.data.__setitem__("fonts_dir", v)))
        fonts_dir = self.data.get("fonts_dir", "assets/fonts")
        fonts = ["(default)"] + sorted(f for f in os.listdir(fonts_dir) if f.lower().endswith((".ttf", ".otf"))) \
            if os.path.isdir(fonts_dir) else ["(default)"]
        current = self.data.get("theme_overrides", {}).get("font", "")
        idx = fonts.index(current) if current in fonts else 0
        self.section_widgets.append(Dropdown(x, y + 128, w, "title font", fonts, idx,
                                     lambda v: self.data["theme_overrides"].__setitem__("font", "" if v == "(default)" else v)))

    def _section_modules(self, surf, x, y, w):
        mods = self.data["modules"]
        labels = [f"{MODULE_LABELS.get(m['type'], m['type'])} #{i}" for i, m in enumerate(mods)]
        self.sel_module = max(0, min(self.sel_module, len(mods) - 1)) if mods else 0
        self.section_widgets.append(Dropdown(x, y + 20, w, "module", labels, self.sel_module,
                                     lambda v: setattr(self, "sel_module", labels.index(v))))
        if not mods:
            return
        m = mods[self.sel_module]
        cell = m["cell"]
        grid = self.data["grid"]
        self.section_widgets.append(Toggle(x, y + 74, w, "enabled", m.get("enabled", True),
                                   lambda v: m.__setitem__("enabled", v)))
        self.section_widgets.append(Slider(x, y + 108, w, "col", 0, grid["cols"] - 1, cell["col"], lambda v: cell.__setitem__("col", int(v))))
        self.section_widgets.append(Slider(x, y + 156, w, "row", 0, grid["rows"] - 1, cell["row"], lambda v: cell.__setitem__("row", int(v))))
        self.section_widgets.append(Slider(x, y + 204, w, "col span", 1, grid["cols"] - cell["col"], cell.get("col_span", 1),
                                   lambda v: cell.__setitem__("col_span", int(v))))
        self.section_widgets.append(Slider(x, y + 252, w, "row span", 1, grid["rows"] - cell["row"], cell.get("row_span", 1),
                                   lambda v: cell.__setitem__("row_span", int(v))))
        cfg = Config(self.data)
        self.section_widgets.append(ColorInput(x, y + 304, w, "color",
                                               rgb_to_hex(cfg.resolve_color(m.get("color", "accent"))),
                                               lambda v: m.__setitem__("color", v)))
        if m["type"] == "spectrogram":
            self.section_widgets.append(ColorInput(x, y + 360, w, "color2", m.get("color2", "#7cf7c4"),
                                           lambda v: m.__setitem__("color2", v)))
            self.section_widgets.append(Slider(x, y + 408, w, "bins", 16, 128, m.get("bins", 64), lambda v: m.__setitem__("bins", int(v))))
        if m["type"] == "oscilloscope":
            self.section_widgets.append(Slider(x, y + 360, w, "line width", 1, 12, m.get("line_width", 3), lambda v: m.__setitem__("line_width", int(v))))
        if m["type"] == "input":
            self.section_widgets.append(Slider(x, y + 360, w, "font size", 16, 160, m.get("font_size", 64), lambda v: m.__setitem__("font_size", int(v))))
            self.section_widgets.append(Dropdown(x, y + 412, w, "align", ["center", "left", "right"],
                                         ["center", "left", "right"].index(m.get("align", "center")),
                                         lambda v: m.__setitem__("align", v)))
        self.section_widgets.append(Dropdown(x, y + 470, w // 2 - 8, "add module", list(MODULE_LABELS.keys()), 0,
                                     lambda v: setattr(self, "add_type", v)))
        self.section_widgets.append(_mk_button(pygame.Rect(x + w // 2 + 8, y + 474, w // 2 - 8, 30), "Add",
                                       self._add_module))
        self.section_widgets.append(_mk_button(pygame.Rect(x, y + 512, w, 30), "Remove module", self._remove_module))

    def _add_module(self):
        self.data["modules"].append({
            "type": self.add_type,
            "cell": {"col": 0, "row": 0, "col_span": 1, "row_span": 1},
        })
        self.sel_module = len(self.data["modules"]) - 1

    def _remove_module(self):
        if self.data["modules"]:
            del self.data["modules"][self.sel_module]
            self.sel_module = max(0, self.sel_module - 1)

    def _draw_preview(self, colors, dt):
        area = pygame.Rect(812, 20, 296, 400)
        pygame.draw.rect(self.screen, colors["panel"], area, border_radius=14)
        pv = pygame.Surface((area.width - 16, area.height - 16), pygame.SRCALPHA)
        cfg = Config(self.data)
        grid = dict(cfg.grid)
        grid["_modules"] = [m for m in cfg.modules if m.get("enabled", True)]
        rects = compute_rects(grid, pv.get_width(), pv.get_height())
        from ..runtime import RuntimeState
        from ..config import _hex_to_rgb
        runtime = getattr(self, "_pv_runtime", None) or RuntimeState(120)
        self._pv_runtime = runtime
        resolver = lambda spec, key, fallback=None: cfg.resolve_color(
            (spec or {}).get(key) or (fallback or key))
        ctx = type("Ctx", (), {"config": cfg, "engine": self.engine, "title_text": "preview",
                               "runtime": runtime, "hud_buttons": [], "cell_rect": lambda c, r: (0, 0, 100, 100),
                               "resolve_color": staticmethod(resolver),
                               "get_font": staticmethod(lambda size, bold=False, italic=False: pygame.font.Font(None, max(10, size // 4)))})()
        while len(self._pv_cache) < len(rects):
            spec = grid["_modules"][len(self._pv_cache)]
            self._pv_cache.append(REGISTRY[spec["type"]](spec))
        self._pv_cache = self._pv_cache[:len(rects)]
        for i, (spec, rect) in enumerate(zip(grid["_modules"], rects)):
            if self._pv_cache[i].spec is not spec:
                self._pv_cache[i] = REGISTRY[spec["type"]](spec)
            mod = self._pv_cache[i]
            mod.update(dt, self.engine, ctx)
            layer = pygame.Surface((rect[2], rect[3]), pygame.SRCALPHA)
            mod.draw(layer, (0, 0, rect[2], rect[3]), ctx)
            pv.blit(layer, (rect[0], rect[1]))
        self.screen.blit(pv, (area.x + 8, area.y + 8))
        f = pygame.font.Font(None, 18)
        audio = self.data.get("audio", {})
        src = f"audio: {audio.get('mode', 'mic')}" + (f" ({os.path.basename(audio.get('path', ''))})" if audio.get("path") else "")
        self.screen.blit(f.render(src, True, colors["muted"]), (area.x + 4, area.bottom + 12))


def _mk_button(rect, label, on_click, accent=False):
    b = Button(rect.x, rect.y, rect.width, rect.height, label, on_click, accent=accent)
    return b


def run_gui(args):
    app = GuiApp(args)
    run_requested = app.run()
    if not run_requested:
        return
    from ..audio_engine import engine_from_config
    from ..renderer import Renderer
    config = Config.load(app.config_path)
    path = config.data.get("audio", {}).get("path") or None
    title = args.title
    if title is None and path:
        title = os.path.splitext(os.path.basename(path))[0]
    if title is None:
        title = "live input"
    engine = engine_from_config(config)
    try:
        Renderer(config, engine, title_text=title, config_path=app.config_path).run()
    finally:
        engine.stop()
