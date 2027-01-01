import json
import math
import os
import sys
from types import SimpleNamespace

import pygame

from .anim import ease_out_back, ease_out_cubic, stagger_progress
from .config import Config
from .layout import compute_rects
from .modules import REGISTRY, LABELS, CATEGORIES, CATEGORY_ORDER, default_spec
from .popups import settings_widgets, module_widgets
from .runtime import RuntimeState

UI_FONT = os.path.join(os.path.dirname(__file__), "..", "assets", "fonts", "DejaVuSansMono.ttf")


class Renderer:
    def __init__(self, config: Config, engine, title_text="", config_path=None):
        self.config = config
        self.engine = engine
        self.title_text = title_text
        self.config_path = config_path or "config.json"
        self.runtime = RuntimeState(config.data.get("bpm", 112))
        self.runtime.overrides.update(config.overrides)
        pygame.init()
        pygame.event.set_allowed(None)
        self.win = None
        self.apply_window_mode(self.config.data.get("window_mode", "borderless"))
        self.clock = pygame.time.Clock()
        self.fonts = {}
        self.font_files = self._scan_fonts(config.fonts_dir)
        self.background = self._load_background(config.background_image)
        self.rebuild_modules()
        self.mouse = (0, 0)
        self.hover_index = None
        self.shelf_open = False
        self.shelf_anim = 0.0
        self.drag = None
        self.popup = None
        self.popup_widgets = []
        self.settings_scroll = 0
        self._folded = set()
        self.popup_close_rect = None
        self.hud_buttons = []
        self.gear_hover = 0.0
        self.quit_hover = 0.0
        self.settle = {}
        self.error_pulse = {}
        self.shelf_scroll = 0
        self.shelf_query = ""
        self.countdown_end = None
        self._module_errors = {}
        from .widgets import TextInput
        self.shelf_search = TextInput(16, 0, 240, "search modules", "",
                                      lambda v: setattr(self, "shelf_query", v))
        self._popup_key = None
        self.pause_hover = 0.0
        self.stop_hover = 0.0
        self.mouse_inside = True
        self.loop_hover = 0.0
        self.mini_hover = 0.0
        self.audio_status = ""
        self.drop_status = ""
        self.drop_status_t = 0.0
        self.browse_open = False
        self.browse_folder = "assets/audio"
        self._files_cache = None

    def apply_window_mode(self, mode):
        self.config.data["window_mode"] = mode
        w, h = self.config.window["width"], self.config.window["height"]
        if self.win is not None:
            self.win.destroy()
        if mode == "fullscreen":
            self.win = pygame.Window(size=(w, h))
            self.win.set_fullscreen(True)
        elif mode == "windowed":
            self.win = pygame.Window(size=(w, h), resizable=True)
        else:
            self.win = pygame.Window(size=(w, h), borderless=True)
        self.screen = self.win.get_surface()
        self.reload_background()
        self.rebuild_modules()

    def set_sensitivity(self, value):
        self.config.data["sensitivity"] = float(value)
        self.engine.sensitivity = float(value)

    def set_grid(self, key, value):
        g = self.config.data.setdefault("grid", {})
        if key == "cols":
            cols = max(16, min(48, int(value)))
            rows = max(9, min(27, round(cols * 9 / 16)))
            g["cols"], g["rows"] = cols, rows
            self.config.grid["cols"], self.config.grid["rows"] = cols, rows
        else:
            rows = max(9, min(27, int(value)))
            cols = max(16, min(48, round(rows * 16 / 9)))
            g["rows"], g["cols"] = rows, cols
            self.config.grid["rows"], self.config.grid["cols"] = rows, cols
        if self.config.data.get("auto_fit", True):
            self.fit_modules()
        self.rebuild_modules()

    def set_auto_fit(self, value):
        self.config.data["auto_fit"] = bool(value)
        if value:
            self.fit_modules()
            self.rebuild_modules()

    def fit_modules(self):
        grid = self.config.grid
        for spec in self.config.modules:
            if spec.get("type") == "anchor":
                spec["cell"]["col_span"] = 1
                spec["cell"]["row_span"] = 1
            cell = spec["cell"]
            cell["col"] = max(0, min(grid["cols"] - 1, cell["col"]))
            cell["row"] = max(0, min(grid["rows"] - 1, cell["row"]))
            cell["col_span"] = max(1, min(grid["cols"] - cell["col"], cell.get("col_span", 1)))
            cell["row_span"] = max(1, min(grid["rows"] - cell["row"], cell.get("row_span", 1)))

    def free_cell(self):
        grid = self.config.grid
        used = set()
        for m in self.config.modules:
            c = m["cell"]
            for cc in range(c["col"], c["col"] + c.get("col_span", 1)):
                for rr in range(c["row"], c["row"] + c.get("row_span", 1)):
                    used.add((cc, rr))
        for r in range(grid["rows"]):
            for c in range(grid["cols"]):
                if (c, r) not in used:
                    return c, r
        return 0, 0

    def set_resolution(self, label):
        try:
            w, h = (int(v) for v in label.split("x"))
        except ValueError:
            return
        self.config.window["width"], self.config.window["height"] = w, h
        self.config.data["window"]["width"], self.config.data["window"]["height"] = w, h
        self.apply_window_mode(self.config.data.get("window_mode", "borderless"))

    def rebuild_modules(self):
        grid = dict(self.config.grid)
        grid["_modules"] = [m for m in self.config.modules if m.get("enabled", True)]
        self.rects = compute_rects(grid, self.config.window["width"], self.config.window["height"])
        self.module_specs = grid["_modules"]
        self.modules = []
        for spec, rect in zip(self.module_specs, self.rects):
            cls = REGISTRY.get(spec["type"])
            if cls is not None:
                self.modules.append((cls(spec), rect))

    def _scan_fonts(self, fonts_dir):
        found = []
        if os.path.isdir(fonts_dir):
            for name in sorted(os.listdir(fonts_dir)):
                if name.lower().endswith((".ttf", ".otf")):
                    found.append(os.path.join(fonts_dir, name))
        return found

    def get_font(self, size, bold=False, italic=False, font_name=""):
        key = (size, bold, italic, font_name)
        if key not in self.fonts:
            path = None
            theme_font = self.config.theme.font
            if theme_font:
                candidate = os.path.join(self.config.fonts_dir, theme_font)
                if os.path.exists(candidate):
                    path = candidate
            if path is None and font_name:
                candidate = os.path.join(self.config.fonts_dir, font_name)
                if os.path.exists(candidate):
                    path = candidate
            if path is None:
                bundled = [f for f in self.font_files if "DejaVuSansMono.ttf" in f]
                others = [f for f in self.font_files if f not in bundled]
                pool = bundled + others or ([UI_FONT] if os.path.exists(UI_FONT) else [])
                path = pool[0] if pool else None
            font = pygame.font.Font(path, size) if path else pygame.font.Font(None, size)
            font.set_bold(bold)
            font.set_italic(italic)
            self.fonts[key] = font
        return self.fonts[key]

    def ui_font(self, size):
        key = ("ui", size)
        if key not in self.fonts:
            self.fonts[key] = pygame.font.Font(UI_FONT if os.path.exists(UI_FONT) else None, size)
        return self.fonts[key]

    def resolve_color(self, spec, key, fallback=None):
        main = self.runtime.overrides.get("main", "")
        if main:
            return self.config.resolve_color(main)
        all_mod = self.runtime.overrides.get("all_modules", "")
        if all_mod:
            return self.config.resolve_color(all_mod)
        if spec is not None and spec.get(key):
            return self.config.resolve_color(spec[key])
        return self.config.resolve_color(fallback if fallback else key)

    def _load_background(self, path):
        if path and os.path.exists(path):
            image = pygame.image.load(path).convert()
            return pygame.transform.smoothscale(image, self.screen.get_size())
        return None

    def reload_background(self):
        self.background = self._load_background(self.config.background_image)

    def set_theme(self, name):
        from .theme import get_theme
        self.config.data["theme"] = name
        overrides = self.config.data.get("theme_overrides", {})
        theme = get_theme(name)
        for k, v in overrides.items():
            if hasattr(theme, k):
                setattr(theme, k, v)
        self.config.theme = theme
        self.fonts.clear()
        if theme.shape:
            self.set_shape_theme(theme.shape)


    def font_options(self):
        names = sorted(os.path.basename(f) for f in getattr(self, "font_files", []))
        return ["(default: DejaVu Sans Mono)"] + names

    def set_font(self, name):
        ov = self.config.data.setdefault("theme_overrides", {})
        ov["font"] = "" if name.startswith("(default") else name
        self.config.theme.font = ov["font"]
        self.fonts.clear()

    def set_shape_theme(self, name):
        self.config.data["shape_theme"] = name
        self.config.shape_theme = name

    def set_override(self, key, value):
        self.runtime.overrides[key] = value
        self.config.data.setdefault("overrides", {})[key] = value

    SAVES_DIR = "saves"

    def list_saves(self):
        import os
        if not os.path.isdir(self.SAVES_DIR):
            return []
        return sorted(f[:-5] for f in os.listdir(self.SAVES_DIR) if f.endswith(".json"))

    def save_named(self, name):
        import copy, os, re
        name = re.sub(r'[^\w\- ]', "", name).strip() or "save"
        os.makedirs(self.SAVES_DIR, exist_ok=True)
        payload = copy.deepcopy(self.config.data)
        payload["bpm"] = float(self.config.data.get("bpm", 112))
        audio = dict(payload.get("audio", {}))
        for k in ("mode", "device", "device_name"):  # input method is not saved
            audio.pop(k, None)
        payload["audio"] = audio
        payload.pop("default_save", None)
        with open(os.path.join(self.SAVES_DIR, name + ".json"), "w", encoding="utf-8") as fh:
            json.dump(payload, fh, indent=2)
        return name

    def load_named(self, name):
        import os
        path = os.path.join(self.SAVES_DIR, name + ".json")
        if not os.path.exists(path):
            return False
        with open(path, "r", encoding="utf-8") as fh:
            payload = json.load(fh)
        audio = dict(payload.get("audio", {}))
        for k in ("mode", "device", "device_name"):
            audio.pop(k, None)
        payload["audio"] = audio
        payload.pop("default_save", None)
        cur_audio = dict(self.config.data.get("audio", {}))
        for k in ("mode", "device", "device_name"):  # keep the current input method
            if k in cur_audio:
                audio[k] = cur_audio[k]
        self.config.data.update(payload)
        self.config.modules = self.config.data.get("modules", [])
        # re-apply everything
        if "bpm" in payload:
            self.runtime.bpm = float(payload["bpm"])
        if "theme" in payload:
            self.set_theme(payload["theme"])
        if "shape_theme" in payload:
            self.set_shape_theme(payload["shape_theme"])
        if "grid" in payload:
            self.config.grid.update(payload["grid"])
            self.config.data["grid"] = dict(self.config.grid)
        if "background_image" in payload:
            self.reload_background()
        if "fonts_dir" in payload:
            self.font_files = self._scan_fonts(self.config.fonts_dir)
            self.fonts.clear()
        self._apply_audio()
        self.rebuild_modules()
        return True

    def set_default_save(self, name):
        self.config.data["default_save"] = name
        self.save_config()

    def delete_save(self, name):
        import os
        path = os.path.join(self.SAVES_DIR, name + ".json")
        if os.path.exists(path):
            os.remove(path)
        if self.config.data.get("default_save") == name:
            self.config.data.pop("default_save", None)
            self.save_config()

    def save_config(self):
        with open(self.config_path, "w", encoding="utf-8") as fh:
            json.dump(self.config.data, fh, indent=2)

    def close_popup(self):
        self.popup = None

    def set_audio_mode(self, mode):
        self.config.data.setdefault("audio", {})["mode"] = mode
        if mode == "file":
            path = self.config.data["audio"].get("path", "")
            self.title_text = os.path.basename(path) if path else "no file"
        elif mode == "mic":
            self.title_text = "microphone"
        else:
            self.title_text = "system output"
        self._apply_audio()

    def set_audio_path(self, path):
        self.config.data.setdefault("audio", {})["path"] = path
        if path:
            self.config.data["audio"]["mode"] = "file"
            self.title_text = os.path.basename(path)
        else:
            self.title_text = "live input"
        self._apply_audio()

    def set_audio_loop(self, value):
        self.config.data.setdefault("audio", {})["loop"] = value
        self._apply_audio()

    def set_audio_device(self, label):
        import sys
        audio = self.config.data.setdefault("audio", {})
        if audio.get("mode") == "system" and sys.platform.startswith("win"):
            audio["device_name"] = None if label == "default" else label
        elif label == "default" or not label.startswith("["):
            audio["device"] = None
        else:
            audio["device"] = int(label[1:label.index("]")])
        self._apply_audio()

    def select_audio_file(self, name):
        self.set_audio_path(os.path.join(self.browse_folder, name))

    def refresh_files(self):
        self._files_cache = None

    def audio_files(self):
        cache = getattr(self, "_files_cache", None)
        if cache is not None:
            return cache
        exts = (".mp3", ".wav", ".flac", ".ogg", ".m4a")
        try:
            cache = sorted(f for f in os.listdir(self.browse_folder) if f.lower().endswith(exts))
        except OSError:
            cache = []
        self._files_cache = cache
        return cache

    def audio_devices(self):
        import sys
        audio = self.config.data.get("audio", {})
        if audio.get("mode") == "system" and sys.platform.startswith("win"):
            try:
                import soundcard as sc
                return ["default"] + [m.name for m in sc.all_microphones(include_loopback=True)]
            except Exception:
                return ["default"]
        try:
            from .audio_engine import list_devices
            return ["default"] + [f"[{i}] {d['name']}" for i, d in enumerate(list_devices())]
        except Exception:
            return ["default"]

    def _apply_audio(self):
        from .audio_engine import AudioEngine
        audio = self.config.data.setdefault("audio", {})
        mode = audio.get("mode", "mic")
        path = audio.get("path") or None
        if mode == "file" and not path:
            mode = "mic"
        try:
            self.engine.stop()
            self.engine = AudioEngine(mode=mode, path=path,
                                      device=audio.get("device"), loop=audio.get("loop", False),
                                      device_name=audio.get("device_name"))
            self.engine.sensitivity = float(self.config.data.get("sensitivity", 4.0))
            self.engine.set_paused(self.runtime.paused)
            self._start_engine_with_countdown()
            self.audio_status = f"audio: {mode}" + (f" ({os.path.basename(path)})" if path else "")
        except Exception as exc:
            self.audio_status = f"audio error: {exc}"

    def _start_engine_with_countdown(self):
        audio = self.config.data.get("audio", {})
        countdown = int(audio.get("countdown", 0) or 0)
        try:
            if audio.get("mode") == "file" and countdown > 0 and not self.engine.running:
                self.countdown_end = self._now() + countdown
                self._countdown_was_paused = self.runtime.paused
                self.runtime.set_paused(True)
                self.engine.set_paused(True)
            else:
                self.engine.start()
                self.engine.set_paused(self.runtime.paused)
        except RuntimeError as exc:
            self.audio_status = f"audio error: {exc}"
            if audio.get("mode") == "system":
                audio["mode"] = "mic"
                self._apply_audio()

    def remove_module(self, spec):
        if spec in self.config.modules:
            self.config.modules.remove(spec)
        self.close_popup()
        self.rebuild_modules()

    def cell_rect(self, col, row):
        grid = self.config.grid
        margin, gap = grid["margin"], grid["gap"]
        w, h = self.screen.get_size()
        cw = (w - 2 * margin - (grid["cols"] - 1) * gap) / grid["cols"]
        ch = (h - 2 * margin - (grid["rows"] - 1) * gap) / grid["rows"]
        return (int(margin + col * (cw + gap)), int(margin + row * (ch + gap)),
                int(cw), int(ch))

    def cell_at(self, mx, my):
        grid = self.config.grid
        margin, gap = grid["margin"], grid["gap"]
        w, h = self.screen.get_size()
        inner_w = w - 2 * margin - (grid["cols"] - 1) * gap
        inner_h = h - 2 * margin - (grid["rows"] - 1) * gap
        cw, ch = inner_w / grid["cols"], inner_h / grid["rows"]
        col = int((mx - margin) // (cw + gap))
        row = int((my - margin) // (ch + gap))
        return max(0, min(grid["cols"] - 1, col)), max(0, min(grid["rows"] - 1, row))

    def run(self):
        ctx = SimpleNamespace(
            config=self.config, engine=self.engine, title_text=self.title_text,
            get_font=self.get_font, resolve_color=self.resolve_color,
            runtime=self.runtime, hud_buttons=self.hud_buttons,
            cell_rect=self.cell_rect,
        )
        running = True
        start_ticks = pygame.time.get_ticks()
        if not self.engine.running:
            self._start_engine_with_countdown()
        while running:
            dt = self.clock.tick(min(self.config.window.get("fps", 120), 120)) / 1000.0
            ctx.engine = self.engine
            self.mouse = pygame.mouse.get_pos()
            if self.countdown_end is not None:
                remaining = self.countdown_end - self._now()
                if remaining <= 0:
                    self.countdown_end = None
                    self.engine.start()
                    was = getattr(self, "_countdown_was_paused", False)
                    self.engine.set_paused(was)
                    self.runtime.set_paused(was)
                else:
                    w, h = self.screen.get_size()
                    f = self.ui_font(min(220, h // 3))
                    t = f.render(str(int(remaining) + 1), True, self.resolve_color(None, "accent", "accent"))
                    self.screen.blit(t, (w / 2 - t.get_width() / 2, h / 2 - t.get_height() / 2))
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_ESCAPE, pygame.K_q):
                        if self.popup is not None:
                            self.close_popup()
                        else:
                            running = False
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
                    if self._top_buttons()["pause"].collidepoint(event.pos):
                        self.popup = {"kind": "countdown"}
                    elif self.popup is None and self.drag is None:
                        self._module_press(event.pos, button=3)
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    clicked = self._click(event.pos)
                    if clicked == "quit":
                        running = False
                    elif not clicked:
                        if self._corner_resize_zone(event.pos):
                            self.drag = {"kind": "winresize"}
                        elif (self.config.data.get("window_mode") == "borderless"
                              and event.pos[1] <= 30):
                            pos = self.win.position
                            self.drag = {"kind": "winmove",
                                         "grab": (pos[0] - event.pos[0], pos[1] - event.pos[1])}
                        else:
                            self._module_press(event.pos, button=event.button)
                elif event.type == getattr(pygame, "WINDOWLEAVE", -99):
                    self.mouse_inside = False
                elif event.type in (getattr(pygame, "WINDOWENTER", -98), pygame.MOUSEMOTION):
                    self.mouse_inside = True
                elif event.type == pygame.MOUSEMOTION:
                    if self.drag and self.drag.get("kind") == "winmove":
                        g = self.drag["grab"]
                        self.win.position = (event.pos[0] + g[0], event.pos[1] + g[1])
                    elif self.drag and self.drag.get("kind") == "winresize":
                        nw = max(640, event.pos[0])
                        nh = max(360, event.pos[1])
                        if abs(nw - self.config.window["width"]) > 3 or abs(nh - self.config.window["height"]) > 3:
                            self.config.window["width"], self.config.window["height"] = nw, nh
                            self.config.data["window"]["width"], self.config.data["window"]["height"] = nw, nh
                            self.apply_window_mode(self.config.data.get("window_mode", "borderless"))
                elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                    self._drop(event.pos)
                elif event.type in (getattr(pygame, "DROPFILE", -1), getattr(pygame, "DROPFILES", -1)):
                    files = getattr(event, "files", None) or [getattr(event, "file", "")]
                    for f in files:
                        if f:
                            self.handle_drop(f)
                elif event.type == pygame.MOUSEWHEEL:
                    pr = getattr(self, "_popup_rect", None)
                    if (self.popup is not None and self.popup.get("kind") == "settings"
                            and pr is not None and pr.collidepoint(event.pos)):
                        mx = getattr(self, "_settings_max_scroll", 0)
                        self.settings_scroll = max(0, min(mx, getattr(self, "settings_scroll", 0) - event.y * 36))
                    elif self.shelf_open and self._shelf_rect().collidepoint(self.mouse):
                        max_scroll = max(0, self._shelf_content_height() - self._shelf_rect().height)
                        self.shelf_scroll = max(0, min(max_scroll, self.shelf_scroll - event.y * 36))
                elif event.type == pygame.VIDEORESIZE or event.type == getattr(pygame, "WINDOWRESIZED", -1):
                    size = getattr(event, "size", None) or (event.x, event.y)
                    self.config.window["width"], self.config.window["height"] = size
                    self.config.data["window"]["width"], self.config.data["window"]["height"] = size
                    self.reload_background()
                    self.rebuild_modules()
                if self.popup is not None:
                    open_dds = [w for w in self.popup_widgets if getattr(w, "open", False)]
                    targets = open_dds if open_dds else self.popup_widgets
                    for w in targets:
                        if w.handle(event):
                            break
                elif self.shelf_open and event.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
                    self.shelf_search.handle(event)
            self._update_hover()
            elapsed = (pygame.time.get_ticks() - start_ticks) / 1000.0
            if self.background is not None:
                self.screen.blit(self.background, (0, 0))
            else:
                self.screen.fill(self.resolve_color(None, "background", "background"))
            self.hud_buttons.clear()
            for i, (module, rect) in enumerate(self.modules):
                try:
                    module.update(dt, self.engine, ctx)
                    x, y, w, h = rect
                    layer = pygame.Surface((w, h), pygame.SRCALPHA)
                    module.draw(layer, (0, 0, w, h), ctx)
                except Exception as exc:
                    if not self._module_errors.get(i):
                        self._module_errors[i] = str(exc)
                        print(f"module {module.spec.get('type')} error: {exc}")
                    continue
                self._module_errors.pop(i, None)
                p = stagger_progress(elapsed, i)
                scale = 0.85 + 0.15 * ease_out_back(p)
                alpha = int(255 * p)
                settle_start = self.settle.get(i)
                if settle_start is not None:
                    sp = (self._now() - settle_start) / 0.35
                    if sp >= 1.0:
                        del self.settle[i]
                    else:
                        scale *= 1.0 + 0.07 * (1.0 - ease_out_back(sp))
                        alpha = min(alpha, int(255 * ease_out_back(sp)))
                if scale >= 1.0 and alpha >= 255:
                    self.screen.blit(layer, (x, y))
                else:
                    sw, sh = max(1, int(w * scale)), max(1, int(h * scale))
                    scaled = pygame.transform.smoothscale(layer, (sw, sh))
                    scaled.set_alpha(alpha)
                    self.screen.blit(scaled, (x + (w - sw) // 2, y + (h - sh) // 2))
                pulse_start = self.error_pulse.get(i)
                if pulse_start is not None:
                    pt = (self._now() - pulse_start) / 0.6
                    if pt >= 1.0:
                        del self.error_pulse[i]
                    else:
                        overlay = pygame.Surface((w, h), pygame.SRCALPHA)
                        overlay.fill((255, 40, 40, int(130 * (1.0 - pt))))
                        self.screen.blit(overlay, (x, y))
            self._draw_hud(ctx)
            if self.popup is not None:
                self._draw_popup(ctx)
            self.win.flip()
        pygame.quit()

    def _update_hover(self):
        self.hover_index = None
        if self.popup is not None or self.drag is not None:
            return
        if self.shelf_open and self._shelf_rect().collidepoint(self.mouse):
            return
        for i, (module, rect) in enumerate(self.modules):
            if pygame.Rect(rect).collidepoint(self.mouse):
                self.hover_index = i
                return

    def _click(self, pos):
        if self.popup is not None:
            if self.popup.get("kind") == "countdown":
                hit = False
                for secs, rect in getattr(self, "_cd_rects", {}).items():
                    if rect.collidepoint(pos):
                        self.config.data.setdefault("audio", {})["countdown"] = int(secs)
                        hit = True
                        break
                self.close_popup()
                return True
            if self.popup_close_rect is not None and self.popup_close_rect.collidepoint(pos):
                self.close_popup()
            return True
        for rect, cb in self.hud_buttons:
            if rect.collidepoint(pos):
                cb()
                return True
        btns = self._top_buttons()
        if btns["quit"].collidepoint(pos):
            return "quit"
        if btns["gear"].collidepoint(pos):
            self._folded = {"playback", "window", "saves", "theme", "colors", "grid"}
            self.settings_scroll = 0
            self.popup = {"kind": "settings"}
            return True
        if btns["mini"].collidepoint(pos):
            try:
                self.win.minimize()
            except Exception:
                pygame.display.iconify()
            return True
        for name, rect in btns.items():
            if name in ("pause", "clear", "loop", "stop") and rect.collidepoint(pos):
                {"pause": self._toggle_pause, "clear": self.clear_modules,
                 "loop": self._toggle_loop, "stop": self._stop_all}[name]()
                return True
        if self.shelf_open and self._shelf_close_rect().collidepoint(pos):
            self.shelf_open = False
            return True
        if self._shelf_tab_rect().collidepoint(pos):
            self.shelf_open = not self.shelf_open
            return True
        if self.shelf_open and self._shelf_rect().collidepoint(pos):
            if self.shelf_search.rect.collidepoint(pos):
                return True
            for mtype, r in self._shelf_abs_items():
                if r.collidepoint(pos):
                    self.drag = {"kind": "new", "type": mtype}
                    return True
            return True
        return False

    def _now(self):
        return pygame.time.get_ticks() / 1000.0

    def _top_buttons(self):
        w = self.screen.get_width()
        return {"stop": pygame.Rect(w - 316, 8, 36, 36),
                "pause": pygame.Rect(w - 272, 8, 36, 36),
                "loop": pygame.Rect(w - 228, 8, 36, 36),
                "clear": pygame.Rect(w - 184, 8, 36, 36),
                "gear": pygame.Rect(w - 140, 8, 36, 36),
                "mini": pygame.Rect(w - 96, 8, 36, 36),
                "quit": pygame.Rect(w - 52, 8, 36, 36)}

    def clear_modules(self):
        self.config.modules.clear()
        self.config.data["modules"] = self.config.modules
        self.rebuild_modules()

    def reset_preset(self):
        from .presets import preset_for
        self.config.data["modules"] = preset_for(self.config.data.get("theme", "neon-dark"),
                                                 (self.config.grid["cols"], self.config.grid["rows"]))
        self.config.modules = self.config.data["modules"]
        self.rebuild_modules()

    def open_explorer(self, path=None):
        import subprocess
        path = path or os.path.abspath(".")
        if not os.path.isdir(path):
            path = os.path.dirname(path) or "."
        try:
            if sys.platform.startswith("win"):
                os.startfile(path)
            elif sys.platform == "darwin":
                subprocess.Popen(["open", path])
            else:
                subprocess.Popen(["xdg-open", path])
        except Exception as exc:
            self.audio_status = f"could not open explorer: {exc}"

    def handle_drop(self, path):
        ext = os.path.splitext(path)[1].lower()
        audio_exts = (".mp3", ".wav", ".flac", ".ogg", ".m4a")
        image_exts = (".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp")
        if (self.hover_index is not None
                and self.module_specs[self.hover_index].get("type") == "image"):
            self.module_specs[self.hover_index]["path"] = path
            self.drop_status = f"image: {os.path.basename(path)}"
            self.drop_status_t = self._now()
            return
        if ext in audio_exts:
            audio = self.config.data.setdefault("audio", {})
            audio["path"] = path
            audio["mode"] = "file"
            self.title_text = os.path.basename(path)
            self.drop_status = f"audio: {os.path.basename(path)}"
            self.drop_status_t = self._now()
            self._apply_audio()
        elif ext in image_exts:
            self.config.data["background_image"] = path
            self.reload_background()
            self.drop_status = f"background: {os.path.basename(path)}"
            self.drop_status_t = self._now()
        elif ext in (".ttf", ".otf"):
            import shutil
            os.makedirs(self.config.fonts_dir, exist_ok=True)
            shutil.copy(path, os.path.join(self.config.fonts_dir, os.path.basename(path)))
            self.font_files = self._scan_fonts(self.config.fonts_dir)

    def _stop_all(self):
        self.engine.stop_playback()
        import time as _time
        now = _time.time()
        self.runtime.start_time = now
        self.runtime._paused_total = 0.0
        self.runtime._pause_start = now if self.runtime.paused else None
        for module, _rect in self.modules:
            try:
                module.reset()
            except Exception:
                pass

    def _toggle_loop(self):
        audio = self.config.data.setdefault("audio", {})
        audio["loop"] = not bool(audio.get("loop", False))
        self._apply_audio()

    def _toggle_pause(self):
        if self.runtime.paused:
            audio = self.config.data.get("audio", {})
            countdown = int(audio.get("countdown", 0) or 0)
            if (audio.get("mode") == "file" and countdown > 0
                    and self.countdown_end is None):
                # delay play: count down first, then resume
                self._countdown_was_paused = False
                self.countdown_end = self._now() + countdown
                self.runtime.set_paused(True)
                self.engine.set_paused(True)
                return
            paused = False
        else:
            paused = True
        self.runtime.set_paused(paused)
        self.engine.set_paused(paused)

    def _corner_resize_zone(self, pos):
        if self.config.data.get("window_mode", "borderless") != "borderless":
            return False
        w, h = self.screen.get_size()
        return pos[0] >= w - 24 and pos[1] >= h - 24

    def _resize_corner(self, rect, pos):
        corners = {"tl": (rect[0], rect[1]), "tr": (rect[0] + rect[2], rect[1]),
                   "bl": (rect[0], rect[1] + rect[3]), "br": (rect[0] + rect[2], rect[1] + rect[3])}
        for name, (cx, cy) in corners.items():
            if abs(pos[0] - cx) <= 24 and abs(pos[1] - cy) <= 24:
                return name
        return None

    def _prospective_cell(self, spec, corner, col, row):
        grid = self.config.grid
        c = spec["cell"]
        if corner == "br":
            new = {"col": c["col"], "row": c["row"],
                   "col_span": col - c["col"] + 1, "row_span": row - c["row"] + 1}
        elif corner == "bl":
            new = {"col": col, "row": c["row"],
                   "col_span": c["col"] + c.get("col_span", 1) - col, "row_span": row - c["row"] + 1}
        elif corner == "tr":
            new = {"col": c["col"], "row": row,
                   "col_span": col - c["col"] + 1, "row_span": c["row"] + c.get("row_span", 1) - row}
        else:
            new = {"col": col, "row": row,
                   "col_span": c["col"] + c.get("col_span", 1) - col,
                   "row_span": c["row"] + c.get("row_span", 1) - row}
        new["col"] = max(0, min(grid["cols"] - 1, new["col"]))
        new["row"] = max(0, min(grid["rows"] - 1, new["row"]))
        new["col_span"] = max(1, min(grid["cols"] - new["col"], new["col_span"]))
        new["row_span"] = max(1, min(grid["rows"] - new["row"], new["row_span"]))
        if spec.get("type") == "anchor":
            new["col_span"] = 1
            new["row_span"] = 1
        return new

    def _cells_overlap(self, a, b):
        return (a["col"] < b["col"] + b.get("col_span", 1)
                and b["col"] < a["col"] + a.get("col_span", 1)
                and a["row"] < b["row"] + b.get("row_span", 1)
                and b["row"] < a["row"] + a.get("row_span", 1))

    def _duplicate_module(self, index):
        import copy
        spec = copy.deepcopy(self.module_specs[index])
        grid = self.config.grid
        used = set()
        for m in self.config.modules:
            c = m["cell"]
            for cc in range(c["col"], c["col"] + c.get("col_span", 1)):
                for rr in range(c["row"], c["row"] + c.get("row_span", 1)):
                    used.add((cc, rr))
        oc = spec["cell"]
        ocx, ocy = oc["col"] + oc.get("col_span", 1) / 2, oc["row"] + oc.get("row_span", 1) / 2
        best = None
        for rr in range(grid["rows"]):
            for cc in range(grid["cols"]):
                if (cc, rr) in used:
                    continue
                d = (cc - ocx) ** 2 + (rr - ocy) ** 2
                if best is None or d < best[0]:
                    best = (d, cc, rr)
        if best is None:
            self.error_pulse[index] = self._now()
            return
        _, cc, rr = best
        spec["cell"] = {"col": cc, "row": rr,
                        "col_span": min(oc.get("col_span", 1), grid["cols"] - cc),
                        "row_span": min(oc.get("row_span", 1), grid["rows"] - rr)}
        self.config.modules.append(spec)
        self.config.data["modules"] = self.config.modules
        self.rebuild_modules()
        self.settle[len(self.modules) - 1] = self._now()

    def _module_press(self, pos, button=1):
        if self.hover_index is None:
            return
        rect = self.rects[self.hover_index]
        dup = pygame.Rect(rect[0] + rect[2] - 60, rect[1] + 8, 24, 24)
        delete = pygame.Rect(rect[0] + rect[2] - 30, rect[1] + 8, 24, 24)
        if button == 3:
            self.popup = {"kind": "module", "spec": self.module_specs[self.hover_index]}
            return
        if delete.collidepoint(pos):
            idx = self.hover_index
            del self.config.modules[idx]
            self.config.data["modules"] = self.config.modules
            self.rebuild_modules()
            return
        if dup.collidepoint(pos):
            self._duplicate_module(self.hover_index)
            return
        corner = self._resize_corner(rect, pos)
        if corner is not None:
            self.drag = {"kind": "resize", "index": self.hover_index, "corner": corner}
            return
        cell = self.module_specs[self.hover_index]["cell"]
        ccol, crow = self.cell_at(*pos)
        self.drag = {"kind": "move", "index": self.hover_index,
                     "off": (ccol - cell["col"], crow - cell["row"])}

    def _drop(self, pos):
        if self.drag is None:
            return
        drag, self.drag = self.drag, None
        if drag["kind"] in ("winresize", "winmove"):
            return
        w, h = self.screen.get_size()
        if drag["kind"] in ("move", "resize") or (0 <= pos[0] <= w and 0 <= pos[1] <= h - 90):
            col, row = self.cell_at(*pos)
            grid = self.config.grid
            refuse = self.config.data.get("auto_fit", True)
            if drag["kind"] == "new":
                spec = default_spec(drag["type"])
                cell = {"col": col, "row": row, "col_span": 1, "row_span": 1}
                if refuse:
                    blocker = next((i for i, m in enumerate(self.config.modules)
                                    if self._cells_overlap(cell, m["cell"])), None)
                    if blocker is not None:
                        self.error_pulse[blocker] = self._now()
                        return
                spec["cell"] = cell
                self.config.modules.append(spec)
                self.rebuild_modules()
                self.settle[len(self.modules) - 1] = self._now()
            else:
                spec = self.module_specs[drag["index"]]
                old_cell = dict(spec["cell"])
                if drag["kind"] == "resize":
                    new_cell = self._prospective_cell(spec, drag.get("corner", "br"), col, row)
                else:
                    off = drag.get("off", (0, 0))
                    col = max(0, min(grid["cols"] - 1, col - off[0]))
                    row = max(0, min(grid["rows"] - 1, row - off[1]))
                    new_cell = {
                        "col": col, "row": row,
                        "col_span": min(old_cell.get("col_span", 1), grid["cols"] - col),
                        "row_span": min(old_cell.get("row_span", 1), grid["rows"] - row),
                    }
                if refuse and any(m is not spec and self._cells_overlap(new_cell, m["cell"])
                                  for m in self.config.modules):
                    self.error_pulse[drag["index"]] = self._now()
                    return
                spec["cell"] = new_cell
                self.rebuild_modules()
                self.settle[drag["index"]] = self._now()

    def _shelf_metrics(self):
        w, h = self.screen.get_size()
        f = self.ui_font(17)
        hf = self.ui_font(15)
        entries = []  # ("header", label, Rect) or ("item", mtype, Rect)
        x, y = 20, 80
        row_h = 70
        q = self.shelf_query.strip().lower()
        for cat in CATEGORY_ORDER:
            cat_types = [t for t in REGISTRY if CATEGORIES.get(t, "Utility") == cat]
            cat_types = [t for t in cat_types
                         if not q or q in LABELS.get(t, t).lower() or q in t]
            if not cat_types:
                continue
            if y > 80:
                y += 10
            x = 20  # headers always snap to the left edge
            entries.append(("header", cat, pygame.Rect(x, y, 200, 22)))
            y += 30
            for mtype in cat_types:
                label = LABELS.get(mtype, mtype)
                tw = f.render(label, True, (255, 255, 255)).get_width()
                bw = max(120, tw + 40)
                if x > 20 and x + bw > w - 70:
                    x = 20
                    y += row_h
                entries.append(("item", mtype, pygame.Rect(x, y, bw, 56)))
                x += bw + 14
            y += row_h
        shelf_h = min(h - 110, h * 0.25, y - 80 + 24)
        return entries, shelf_h

    def _shelf_abs_items(self):
        entries, _ = self._shelf_metrics()
        top = self._shelf_rect().top - self.shelf_scroll
        return [(mtype, pygame.Rect(r.x, r.y + top, r.width, r.height))
                for kind, mtype, r in entries if kind == "item"]

    def _shelf_abs_entries(self):
        entries, _ = self._shelf_metrics()
        top = self._shelf_rect().top - self.shelf_scroll
        return [(kind, label, pygame.Rect(r.x, r.y + top, r.width, r.height))
                for kind, label, r in entries]

    def _shelf_content_height(self):
        entries, shelf_h = self._shelf_metrics()
        if not entries:
            return shelf_h
        return entries[-1][2].bottom + 18

    def _shelf_rect(self):
        w, h = self.screen.get_size()
        _, sh = self._shelf_metrics()
        open_h = int(sh * ease_out_cubic(self.shelf_anim))
        return pygame.Rect(0, h - open_h, w, open_h)

    def _shelf_tab_rect(self):
        w, h = self.screen.get_size()
        return pygame.Rect(w // 2 - 70, h - 26, 140, 26)

    def _shelf_close_rect(self):
        r = self._shelf_rect()
        return pygame.Rect(r.right - 44, r.top + 8, 30, 30)

    def _draw_hud(self, ctx):
        w, h = self.screen.get_size()
        if self.popup is None and getattr(self, "mouse_inside", True) and not (self.shelf_open and self._shelf_rect().collidepoint(self.mouse)):
            col, row = self.cell_at(*self.mouse)
            cr = pygame.Rect(self.cell_rect(col, row))
            glow = pygame.Surface((cr.width, cr.height), pygame.SRCALPHA)
            glow.fill((*self.resolve_color(None, "accent", "accent"), 22))
            self.screen.blit(glow, cr.topleft)
            pygame.draw.rect(self.screen, (*self.resolve_color(None, "accent", "accent"), 70),
                             cr, width=1, border_radius=6)
        hot_bottom = self.mouse[1] > h - 70 or self.shelf_open
        if hot_bottom:
            tab = self._shelf_tab_rect()
            pygame.draw.rect(self.screen, self.resolve_color(None, "panel", "panel"), tab, border_radius=8)
            f = self.ui_font(18)
            t = f.render("+ modules" if not self.shelf_open else "close", True, self.resolve_color(None, "text", "text"))
            self.screen.blit(t, (tab.centerx - t.get_width() // 2, tab.centery - t.get_height() // 2))
        self.shelf_anim += ((1.0 if self.shelf_open else 0.0) - self.shelf_anim) * 0.2
        if self.shelf_anim > 0.02:
            r = self._shelf_rect()
            dragging_new = self.drag is not None and self.drag.get("kind") in ("new", "move")
            if dragging_new:
                shelf_surf = pygame.Surface(r.size, pygame.SRCALPHA)
                pygame.draw.rect(shelf_surf, (*self.resolve_color(None, "panel", "panel"), 80), shelf_surf.get_rect())
                self.screen.blit(shelf_surf, r.topleft)
            else:
                pygame.draw.rect(self.screen, self.resolve_color(None, "panel", "panel"), r)
            pygame.draw.line(self.screen, self.resolve_color(None, "accent", "accent"), r.topleft, r.topright, 2)
            cr = self._shelf_close_rect()
            pygame.draw.rect(self.screen, self.resolve_color(None, "accent", "accent"), cr, border_radius=6)
            f0 = self.ui_font(18)
            x = f0.render("x", True, self.resolve_color(None, "background", "#000000"))
            self.screen.blit(x, (cr.centerx - x.get_width() // 2, cr.centery - x.get_height() // 2))
            self.shelf_search.rect = pygame.Rect(16, r.top + 14, 260, 34)
            self.shelf_search.label = ""
            colors = {"panel2": self.resolve_color(None, "panel", "panel"),
                      "text": self.resolve_color(None, "text", "text"),
                      "muted": (154, 154, 173), "accent": self.resolve_color(None, "accent", "accent")}
            f = self.ui_font(17)
            hf = self.ui_font(15)
            dragging_new = self.drag is not None and self.drag.get("kind") in ("new", "move")
            self.screen.set_clip(r)
            for kind, label, ir in self._shelf_abs_entries():
                if kind == "header":
                    t = hf.render(label.upper(), True, self.resolve_color(None, "accent", "accent"))
                    self.screen.blit(t, (ir.x, ir.y))  # left-aligned
                    pygame.draw.line(self.screen, (*self.resolve_color(None, "accent", "accent"), 90),
                                     (ir.x, ir.bottom + 2), (ir.x + 180, ir.bottom + 2), 1)
                    continue
                if dragging_new:
                    item_surf = pygame.Surface(ir.size, pygame.SRCALPHA)
                    pygame.draw.rect(item_surf, (*self.resolve_color(None, "accent", "accent"), 90),
                                     item_surf.get_rect(), width=1, border_radius=10)
                    t = f.render(LABELS.get(label, label), True, (*self.resolve_color(None, "text", "text"), 110))
                    item_surf.blit(t, (ir.width / 2 - t.get_width() // 2, ir.height / 2 - t.get_height() // 2))
                    self.screen.blit(item_surf, ir.topleft)
                else:
                    pygame.draw.rect(self.screen, self.resolve_color(None, "accent", "accent"), ir, width=1, border_radius=10)
                    t = f.render(LABELS.get(label, label), True, self.resolve_color(None, "text", "text"))
                    self.screen.blit(t, (ir.centerx - t.get_width() // 2, ir.centery - t.get_height() // 2))
            self.screen.set_clip(None)
            # search bar styled like the shelf module boxes, drawn after the widget
            # so the input's own fill can't cover it
            self.shelf_search.draw(self.screen, None, colors)
            sr = self.shelf_search.rect
            pygame.draw.rect(self.screen, self.resolve_color(None, "accent", "accent"),
                             sr, width=1, border_radius=10)
            if not self.shelf_search.value and not self.shelf_search.focused:
                ph = self.ui_font(15).render("search modules", True,
                                              (*self.resolve_color(None, "text", "text"), 200))
                self.screen.blit(ph, (sr.x + 10, sr.centery - ph.get_height() // 2))
        buttons = self._top_buttons()
        self.gear_hover += ((1.0 if buttons["gear"].inflate(50, 50).collidepoint(self.mouse) else 0.0) - self.gear_hover) * 0.25
        self.quit_hover += ((1.0 if buttons["quit"].inflate(50, 50).collidepoint(self.mouse) else 0.0) - self.quit_hover) * 0.25
        self.pause_hover += ((1.0 if buttons["pause"].inflate(50, 50).collidepoint(self.mouse) else 0.0) - self.pause_hover) * 0.25
        self.stop_hover += ((1.0 if buttons["stop"].inflate(50, 50).collidepoint(self.mouse) else 0.0) - self.stop_hover) * 0.25
        self.loop_hover += ((1.0 if buttons["loop"].inflate(50, 50).collidepoint(self.mouse) else 0.0) - self.loop_hover) * 0.25
        self.mini_hover += ((1.0 if buttons["mini"].inflate(50, 50).collidepoint(self.mouse) else 0.0) - self.mini_hover) * 0.25
        self.extra_hover = getattr(self, "extra_hover", {})
        for n in ("clear",):
            tgt = 1.0 if buttons[n].inflate(50, 50).collidepoint(self.mouse) else 0.0
            self.extra_hover[n] = self.extra_hover.get(n, 0.0) + (tgt - self.extra_hover.get(n, 0.0)) * 0.25
        col = self.resolve_color(None, "text", "text")
        if self.stop_hover > 0.05:
            a = int(255 * min(1.0, self.stop_hover * 1.6))
            surf = pygame.Surface((36, 36), pygame.SRCALPHA)
            pygame.draw.rect(surf, (*col, a), (4, 4, 28, 28), width=3, border_radius=8)
            pygame.draw.rect(surf, (*col, a), (12, 12, 12, 12), border_radius=3)
            self.screen.blit(surf, buttons["stop"].topleft)
        if self.loop_hover > 0.05:
            a = int(255 * min(1.0, self.loop_hover * 1.6))
            surf = pygame.Surface((36, 36), pygame.SRCALPHA)
            pygame.draw.rect(surf, (*col, a), (4, 4, 28, 28), width=3, border_radius=8)
            looping = bool(self.config.data.get("audio", {}).get("loop", False))
            c = (*col, a) if looping else (*col, a // 2)
            pygame.draw.arc(surf, c, (10, 10, 16, 16), 0.6, 4.6, 2)
            pygame.draw.arc(surf, c, (10, 10, 16, 16), 3.7, 5.9, 2)
            pygame.draw.polygon(surf, c, [(24, 12), (24, 18), (19, 15)])
            pygame.draw.polygon(surf, c, [(12, 24), (12, 18), (17, 21)])
            self.screen.blit(surf, buttons["loop"].topleft)
        if self.mini_hover > 0.05:
            a = int(255 * min(1.0, self.mini_hover * 1.6))
            surf = pygame.Surface((36, 36), pygame.SRCALPHA)
            pygame.draw.rect(surf, (*col, a), (4, 4, 28, 28), width=3, border_radius=8)
            pygame.draw.line(surf, (*col, a), (12, 21), (24, 21), 3)
            self.screen.blit(surf, buttons["mini"].topleft)
        if self.pause_hover > 0.05:
            a = int(255 * min(1.0, self.pause_hover * 1.6))
            surf = pygame.Surface((36, 36), pygame.SRCALPHA)
            pygame.draw.rect(surf, (*col, a), (4, 4, 28, 28), width=3, border_radius=8)
            if self.runtime.paused:
                pygame.draw.polygon(surf, (*col, a), [(14, 11), (14, 25), (26, 18)])
            else:
                pygame.draw.rect(surf, (*col, a), (12, 11, 5, 14))
                pygame.draw.rect(surf, (*col, a), (20, 11, 5, 14))
            self.screen.blit(surf, buttons["pause"].topleft)
            fh = self.ui_font(11)
            hint = fh.render("right-click: countdown", True, (*col, 150))
            self.screen.blit(hint, (buttons["pause"].centerx - hint.get_width() // 2, buttons["pause"].bottom + 4))
        f = self.ui_font(13)
        for name, label in (("clear", "C"),):
            hv = self.extra_hover.get(name, 0.0)
            if hv > 0.05:
                a = int(255 * min(1.0, hv * 1.6))
                r = buttons[name]
                pygame.draw.rect(self.screen, (*col, a), r, width=2, border_radius=8)
                t = f.render(label, True, (*col, a))
                self.screen.blit(t, (r.centerx - t.get_width() // 2, r.centery - t.get_height() // 2))
        if self.gear_hover > 0.05:
            a = int(255 * min(1.0, self.gear_hover * 1.6))
            surf = pygame.Surface((36, 36), pygame.SRCALPHA)
            pygame.draw.circle(surf, (*col, a), (18, 18), 10, width=3)
            for k in range(8):
                ang = k * 3.14159 / 4
                pygame.draw.line(surf, (*col, a),
                                 (18 + 10 * math.cos(ang), 18 + 10 * math.sin(ang)),
                                 (18 + 14 * math.cos(ang), 18 + 14 * math.sin(ang)), 3)
            self.screen.blit(surf, buttons["gear"].topleft)
        if self.quit_hover > 0.05:
            a = int(255 * min(1.0, self.quit_hover * 1.6))
            surf = pygame.Surface((36, 36), pygame.SRCALPHA)
            pygame.draw.rect(surf, (*col, a), (4, 4, 28, 28), width=3, border_radius=8)
            pygame.draw.line(surf, (*col, a), (12, 12), (24, 24), 3)
            pygame.draw.line(surf, (*col, a), (24, 12), (12, 24), 3)
            self.screen.blit(surf, buttons["quit"].topleft)
        if self.drop_status and self._now() - self.drop_status_t < 3.0:
            f = self.ui_font(18)
            t = f.render(self.drop_status, True, self.resolve_color(None, "accent", "accent"))
            self.screen.blit(t, (16, h - 120))
        if self._corner_resize_zone(self.mouse):
            pygame.draw.polygon(self.screen, self.resolve_color(None, "accent", "accent"),
                                [(w - 4, h - 20), (w - 4, h - 4), (w - 20, h - 4)])
        if self.hover_index is not None and self.popup is None:
            rect = self.rects[self.hover_index]
            pygame.draw.rect(self.screen, self.resolve_color(None, "accent", "accent"),
                             pygame.Rect(rect), width=2, border_radius=10)
            dup = pygame.Rect(rect[0] + rect[2] - 60, rect[1] + 8, 24, 24)
            delete = pygame.Rect(rect[0] + rect[2] - 30, rect[1] + 8, 24, 24)
            pygame.draw.rect(self.screen, (255, 70, 70, 220), delete, border_radius=6)
            pygame.draw.rect(self.screen, (255, 40, 40), delete, width=2, border_radius=6)
            pygame.draw.rect(self.screen, (*self.resolve_color(None, "accent", "accent"), 160),
                             dup, border_radius=6)
            pygame.draw.rect(self.screen, self.resolve_color(None, "accent", "accent"),
                             dup, width=1, border_radius=6)
            xf = self.ui_font(14)
            xt = xf.render("x", True, (255, 90, 90))
            self.screen.blit(xt, (delete.centerx - xt.get_width() // 2, delete.centery - xt.get_height() // 2))
            xe = xf.render("+", True, self.resolve_color(None, "text", "text"))
            self.screen.blit(xe, (dup.centerx - xe.get_width() // 2, dup.centery - xe.get_height() // 2))
            for cn, (cx, cy) in {"tl": (rect[0], rect[1]), "tr": (rect[0] + rect[2], rect[1]),
                                 "bl": (rect[0], rect[1] + rect[3]), "br": (rect[0] + rect[2], rect[1] + rect[3])}.items():
                active = self._resize_corner(rect, self.mouse) == cn
                size = 18 if active else 11
                if cn == "tl":
                    pts = [(cx, cy), (cx + size, cy), (cx, cy + size)]
                elif cn == "tr":
                    pts = [(cx, cy), (cx - size, cy), (cx, cy + size)]
                elif cn == "bl":
                    pts = [(cx, cy), (cx + size, cy), (cx, cy - size)]
                else:
                    pts = [(cx, cy), (cx - size, cy), (cx, cy - size)]
                pygame.draw.polygon(self.screen, self.resolve_color(None, "accent", "accent"), pts)
            module = self.modules[self.hover_index][0]
            if hasattr(module, "draw_hud"):
                module.draw_hud(self.screen, rect, ctx)
        if self.drag is not None and self.drag.get("kind") == "resize":
            spec = self.module_specs[self.drag["index"]]
            col, row = self.cell_at(*self.mouse)
            cell = self._prospective_cell(spec, self.drag.get("corner", "br"), col, row)
            grid = self.config.grid
            margin, gap = grid["margin"], grid["gap"]
            w, h = self.screen.get_size()
            cw = (w - 2 * margin - (grid["cols"] - 1) * gap) / grid["cols"]
            ch = (h - 2 * margin - (grid["rows"] - 1) * gap) / grid["rows"]
            px = margin + cell["col"] * (cw + gap)
            py = margin + cell["row"] * (ch + gap)
            pw = cell["col_span"] * cw + (cell["col_span"] - 1) * gap
            ph = cell["row_span"] * ch + (cell["row_span"] - 1) * gap
            ghost = pygame.Rect(int(px), int(py), int(pw), int(ph))
            pygame.draw.rect(self.screen, self.resolve_color(None, "accent", "accent"), ghost, width=2, border_radius=10)
            f = self.ui_font(16)
            t = f.render(f"{cell['col_span']} x {cell['row_span']}", True, self.resolve_color(None, "text", "text"))
            self.screen.blit(t, (ghost.centerx - t.get_width() // 2, ghost.centery - t.get_height() // 2))
        if self.drag is not None and self.drag.get("kind") in ("new", "move"):
            col, row = self.cell_at(*self.mouse)
            grid = self.config.grid
            margin, gap = grid["margin"], grid["gap"]
            w, h = self.screen.get_size()
            cw = (w - 2 * margin - (grid["cols"] - 1) * gap) / grid["cols"]
            ch = (h - 2 * margin - (grid["rows"] - 1) * gap) / grid["rows"]
            if self.drag.get("kind") == "move":
                spec = self.module_specs[self.drag["index"]]
                off = self.drag.get("off", (0, 0))
                col = max(0, min(grid["cols"] - 1, col - off[0]))
                row = max(0, min(grid["rows"] - 1, row - off[1]))
                cw_span = min(spec["cell"].get("col_span", 1), grid["cols"] - col)
                ch_span = min(spec["cell"].get("row_span", 1), grid["rows"] - row)
            else:
                cw_span, ch_span = 1, 1
            px = margin + col * (cw + gap)
            py = margin + row * (ch + gap)
            pw = cw_span * cw + (cw_span - 1) * gap
            ph = ch_span * ch + (ch_span - 1) * gap
            cell_rect = pygame.Rect(int(px), int(py), int(pw), int(ph))
            ghost = pygame.Surface((max(1, cell_rect.width), max(1, cell_rect.height)), pygame.SRCALPHA)
            ghost.fill((*self.resolve_color(None, "accent", "accent"), 60))
            pygame.draw.rect(ghost, self.resolve_color(None, "accent", "accent"),
                             ghost.get_rect(), width=2, border_radius=10)
            self.screen.blit(ghost, cell_rect.topleft)
            f = self.ui_font(18)
            label = LABELS.get(self.drag.get("type", ""), "move")
            t = f.render(f"{label}  {cw_span}x{ch_span}", True, self.resolve_color(None, "text", "text"))
            self.screen.blit(t, (self.mouse[0] + 14, self.mouse[1] + 10))

    def _draw_popup(self, ctx):
        popup = self.popup
        if popup is None:
            return
        w, h = self.screen.get_size()
        if popup.get("kind") == "countdown":
            self.popup_widgets = []
            mw, mh = 180, 4 * 34 + 44
            mx = max(8, w - 272 - mw + 36)
            my = 52
            accent = self.resolve_color(None, "accent", "accent")
            text = self.resolve_color(None, "text", "text")
            panel_c = self.resolve_color(None, "panel", "panel")
            text_c = self.resolve_color(None, "text", "text")
            panel2_c = tuple(int(panel_c[i] + (text_c[i] - panel_c[i]) * 0.16) for i in range(3))
            pygame.draw.rect(self.screen, panel_c, (mx, my, mw, mh), border_radius=12)
            pygame.draw.rect(self.screen, accent, (mx, my, mw, mh), width=1, border_radius=12)
            f = self.ui_font(15)
            t = f.render("countdown before play", True, text)
            self.screen.blit(t, (mx + 12, my + 10))
            cur = int(self.config.data.get("audio", {}).get("countdown", 0) or 0)
            self._cd_rects = {}
            for i, secs in enumerate((0, 5, 10, 15)):
                r = pygame.Rect(mx + 12, my + 34 + i * 34, mw - 24, 28)
                self._cd_rects[str(secs)] = r
                hov = r.collidepoint(self.mouse)
                pygame.draw.rect(self.screen, accent if secs == cur else panel2_c,
                                 r, border_radius=8)
                if hov:
                    pygame.draw.rect(self.screen, accent, r, width=1, border_radius=8)
                label = "no countdown" if secs == 0 else f"{secs} seconds"
                t = f.render(label, True, text)
                self.screen.blit(t, (r.centerx - t.get_width() // 2, r.centery - t.get_height() // 2))
            return
        overlay = pygame.Surface((w, h), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 140))
        self.screen.blit(overlay, (0, 0))
        pw = 620
        ph = min(h - 40, 920)
        px, py = (w - pw) // 2, (h - ph) // 2
        panel_c = self.resolve_color(None, "panel", "panel")
        text_c = self.resolve_color(None, "text", "text")
        def _blend(a, b, t):
            return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))
        colors = {
            "bg": panel_c, "panel": panel_c, "panel2": _blend(panel_c, text_c, 0.16),
            "text": text_c, "muted": _blend(text_c, panel_c, 0.45),
            "accent": self.resolve_color(None, "accent", "accent"),
        }
        pygame.draw.rect(self.screen, colors["panel2"], (px, py, pw, ph), border_radius=16)
        pygame.draw.rect(self.screen, colors["accent"], (px, py, pw, ph), width=1, border_radius=16)
        f = self.ui_font(24)
        title = "Settings" if popup["kind"] == "settings" else "Module: " + LABELS.get(popup["spec"]["type"], "")
        self.screen.blit(f.render(title, True, colors["text"]), (px + 20, py + 14))
        close = pygame.Rect(px + pw - 36, py + 12, 26, 26)
        pygame.draw.rect(self.screen, colors["accent"], close, border_radius=6)
        t = f.render("x", True, colors["bg"])
        self.screen.blit(t, (close.centerx - t.get_width() // 2, close.centery - t.get_height() // 2))
        self.popup_close_rect = close
        self._popup_rect = pygame.Rect(px, py, pw, ph)
        scroll = getattr(self, "settings_scroll", 0) if popup["kind"] == "settings" else 0
        if popup["kind"] == "settings":
            new_widgets = settings_widgets(self, px + 20, py + 50 - scroll, pw - 40)
        else:
            new_widgets = module_widgets(self, px + 20, py + 50, pw - 40, popup["spec"])
        from .widgets import transfer_state
        key = ("settings",) if popup["kind"] == "settings" else ("module", id(popup["spec"]))
        if key != self._popup_key:
            self.popup_widgets = []
            self._popup_key = key
        transfer_state(self.popup_widgets, new_widgets)
        self.popup_widgets = new_widgets
        if popup["kind"] == "settings" and new_widgets:
            content_h = max(w.rect.bottom for w in new_widgets) - (py + 50)
            self._settings_max_scroll = max(0, content_h - (ph - 80))
            self.settings_scroll = max(0, min(getattr(self, "settings_scroll", 0),
                                             self._settings_max_scroll))
        inner = pygame.Rect(px + 8, py + 44, pw - 16, ph - 56)
        self.screen.set_clip(inner)
        for widget in self.popup_widgets:
            if not getattr(widget, "open", False):
                widget.update(1 / 60, self.mouse)
                widget.draw(self.screen, None, colors)
        self.screen.set_clip(None)
        for widget in self.popup_widgets:
            if getattr(widget, "open", False):
                widget.draw(self.screen, None, colors)
        # scrollbar indicator
        if popup["kind"] == "settings" and getattr(self, "_settings_max_scroll", 0) > 0:
            track = pygame.Rect(px + pw - 10, py + 48, 4, ph - 60)
            pygame.draw.rect(self.screen, colors["panel2"], track, border_radius=2)
            th = max(20, track.height * (ph - 80) / (self._settings_max_scroll + ph - 80))
            ty = track.y + (track.height - th) * (self.settings_scroll / self._settings_max_scroll)
            pygame.draw.rect(self.screen, colors["accent"], pygame.Rect(track.x, int(ty), 4, int(th)), border_radius=2)
