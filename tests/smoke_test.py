import json
import os
import sys
import tempfile

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import soundfile as sf

from slopsualizer.audio_engine import AudioEngine
from slopsualizer.config import Config
from slopsualizer.layout import compute_rects
from slopsualizer.modules import REGISTRY


def main():
    sr = 44100
    t = np.linspace(0, 2, sr * 2, endpoint=False)
    wave = 0.5 * np.sin(2 * np.pi * 440 * t) + 0.2 * np.sin(2 * np.pi * 880 * t)
    tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
    sf.write(tmp.name, wave, sr)

    cfg = Config.load(None)
    grid = dict(cfg.grid)
    grid["_modules"] = cfg.modules
    rects = compute_rects(grid, cfg.window["width"], cfg.window["height"])
    assert len(rects) == len(cfg.modules), "layout must produce one rect per module"
    for spec in cfg.modules:
        assert spec["type"] in REGISTRY, f"unknown module type {spec['type']}"

    engine = AudioEngine(mode="file", path=tmp.name)
    engine.ring = np.zeros(engine.samplerate * 2, dtype=np.float32)
    engine._push(wave.astype(np.float32))
    w = engine.get_waveform(512)
    assert w.size == 512 and np.any(w), "waveform should contain audio"
    s = engine.get_spectrum(64)
    assert s.shape == (64,) and s.max() > 0, "spectrum should peak at 440 Hz"
    peak_bin = int(np.argmax(s))
    assert 5 < peak_bin < 60, f"440Hz should land mid-spectrum with log bins, got bin {peak_bin}"
    engine.stop()
    os.unlink(tmp.name)

    import pygame
    pygame.init()
    from types import SimpleNamespace
    from slopsualizer.renderer import Renderer
    screen = pygame.display.set_mode((320, 180), pygame.NOFRAME)
    engine2 = AudioEngine(mode="file", path=None)
    engine2.ring = np.zeros(8192, dtype=np.float32)
    engine2.ring[::2] = 0.5
    engine2.ring_pos = 100
    r = Renderer.__new__(Renderer)
    r.config = cfg
    r.engine = engine2
    r.title_text = "smoke"
    r.screen = screen
    r.fonts = {}
    r.font_files = []
    r.background = None
    grid2 = dict(cfg.grid)
    grid2["_modules"] = cfg.modules
    r.rects = compute_rects(grid2, 320, 180)
    r.modules = [(REGISTRY[m["type"]](m), rect) for m, rect in zip(cfg.modules, r.rects)]
    from slopsualizer.runtime import RuntimeState as RS
    r.runtime = RS(120)
    r.hud_buttons = []
    ctx = SimpleNamespace(config=cfg, engine=engine2, title_text="smoke", get_font=r.get_font,
                          resolve_color=r.resolve_color, runtime=r.runtime, hud_buttons=r.hud_buttons,
                          cell_rect=lambda c, ro: (0, 0, 100, 100))
    for _ in range(5):
        for module, rect in r.modules:
            module.update(1 / 60, engine2, ctx)
            module.draw(screen, rect, ctx)
    pygame.quit()

    from types import SimpleNamespace
    from slopsualizer.gui.app import GuiApp
    args = SimpleNamespace(config=None, title=None)
    app = GuiApp(args, config_path=os.path.join(tempfile.mkdtemp(), "cfg.json"))
    for section in ["General", "Audio", "Theme", "Colors", "Background & Font", "Modules"]:
        app._switch(section)
        app.section_widgets = []
        app.sidebar_widgets = []
        app.bottom_widgets = []
        app.draw(pygame.mouse.get_pos(), 1 / 60)
        app.all_widgets = app.sidebar_widgets + app.section_widgets + app.bottom_widgets
    app._switch("Modules")
    n0 = len(app.data["modules"])
    app._add_module()
    assert len(app.data["modules"]) == n0 + 1
    app._remove_module()
    assert len(app.data["modules"]) == n0
    app.save()
    assert os.path.exists(app.config_path)
    with open(app.config_path) as fh:
        saved = json.load(fh)
    assert saved["modules"] == app.data["modules"]
    pygame.quit()

    from slopsualizer.audio_engine import AudioEngine as AE
    tone = _make_wav()
    eng = AE(mode="file", path=tone, loop=True)
    eng.ring = np.zeros(8192, dtype=np.float32)
    eng._push(np.sin(np.linspace(0, 50, 4096)).astype(np.float32))
    assert eng.get_waveform(100).std() > 0
    eng.loop = True

    from slopsualizer.modules import REGISTRY as REG2, LABELS, default_spec
    from slopsualizer.runtime import RuntimeState
    pygame.init()
    pygame.display.set_mode((800, 600), pygame.NOFRAME)
    from slopsualizer.renderer import Renderer
    r = Renderer.__new__(Renderer)
    r.config = cfg
    r.engine = eng
    r.title_text = "smoke"
    r.config_path = "config.json"
    r.runtime = RuntimeState(128)
    r.fonts = {}
    r.font_files = []
    r.background = None
    r.mouse = (0, 0)
    r.hover_index = None
    r.shelf_open = False
    r.shelf_anim = 0.0
    r.drag = None
    r.popup = None
    r.popup_widgets = []
    r.popup_close_rect = None
    r.hud_buttons = []
    r.gear_hover = 0.0
    r.audio_status = ""
    r.browse_open = False
    r.browse_folder = "."
    r.shelf_scroll = 0
    r.shelf_query = ""
    from slopsualizer.gui.widgets import TextInput
    r.shelf_search = TextInput(16, 0, 240, "search modules", "", lambda v: None)
    r._popup_key = None
    r.pause_hover = 0.0
    r.stop_hover = 0.0
    r.loop_hover = 0.0
    r.mini_hover = 0.0
    r.error_pulse = {}
    r.settle = {}
    r.win = None
    r._pixel_alpha = False
    r._holes = []
    r.screen = pygame.display.get_surface()
    r.rebuild_modules()
    r.runtime.bpm = 128
    assert 0.0 <= r.runtime.beat_phase() < 1.0
    r.runtime.overrides["main"] = "#ff0000"
    assert r.resolve_color({"color": "#00ff00"}, "color", "accent") == (255, 0, 0), "main override must win"
    r.runtime.overrides["main"] = ""
    r.runtime.overrides["all_modules"] = "#0000ff"
    assert r.resolve_color({"color": "#00ff00"}, "color", "accent") == (0, 0, 255), "all_modules must beat module color"
    r.runtime.overrides["all_modules"] = ""
    assert r.resolve_color({"color": "#00ff00"}, "color", "accent") == (0, 255, 0)
    assert r.resolve_color({}, "color", "accent") == cfg.resolve_color("accent")
    for mtype in REG2:
        spec = default_spec(mtype)
        spec["cell"] = {"col": 0, "row": 0, "col_span": 1, "row_span": 1}
        mod = REG2[mtype](spec)
        grid = dict(cfg.grid)
        grid["_modules"] = [spec]
        rects = compute_rects(grid, 400, 300)
        ctx = SimpleNamespace(config=cfg, engine=eng, title_text="smoke",
                              get_font=r.get_font, resolve_color=r.resolve_color,
                              runtime=r.runtime, hud_buttons=r.hud_buttons,
                              cell_rect=lambda c, ro: (0, 0, 100, 100))
        layer = pygame.Surface((400, 300), pygame.SRCALPHA)
        mod.update(1 / 60, eng, ctx)
        mod.draw(layer, (0, 0, 400, 300), ctx)
        if hasattr(mod, "draw_hud"):
            mod.draw_hud(pygame.display.get_surface(), (0, 0, 400, 300), ctx)
        assert len(LABELS[mtype]) > 0
    col, row = r.cell_at(30, 30)
    assert (col, row) == (0, 0)
    col, row = r.cell_at(799, 599)
    assert (col, row) == (cfg.grid["cols"] - 1, cfg.grid["rows"] - 1)
    assert cfg.grid["margin"] == 48, "border padding should keep gear and edit button apart"
    assert cfg.theme.accent.lower() == "#b388ff", "default accent should be purple"
    eng.sensitivity = 0.5
    low = eng.get_spectrum(64).max()
    eng.sensitivity = 20.0
    high = eng.get_spectrum(64).max()
    assert high >= low, "sensitivity must scale spectrum magnitude"
    r.set_sensitivity(8.0)
    assert r.config.data["sensitivity"] == 8.0 and eng.sensitivity == 8.0
    for mode in ("borderless", "fullscreen", "windowed"):
        r.apply_window_mode(mode)
        assert r.config.data["window_mode"] == mode
    r.apply_window_mode("borderless")
    r.set_grid("cols", 24)
    assert r.config.grid["cols"] == 24 and r.config.grid["rows"] == 14, "grid must keep 16:9"
    assert len(r.rects) == len(r.modules)
    r.set_grid("cols", 2)  # clamped to minimum 16x9
    assert r.config.grid["cols"] == 16 and r.config.grid["rows"] == 9
    r.config.data["auto_fit"] = True
    spec = r.config.modules[0]
    spec["cell"].update({"col": 15, "col_span": 5})
    r.fit_modules()
    assert spec["cell"]["col_span"] == 1, "auto fit must clamp spans to the grid"
    r.set_auto_fit(False)
    assert r.config.data["auto_fit"] is False
    fc = r.free_cell()
    assert isinstance(fc, tuple) and len(fc) == 2
    items, shelf_h = r._shelf_metrics()
    assert len([e for e in items if e[0] == "item"]) == len(REG2)
    widths = [e[2].width for e in items if e[0] == "item"]
    assert len(set(widths)) > 1, "shelf boxes should be dynamic per label width"
    abs_items = r._shelf_abs_items()
    shelf_top = r._shelf_rect().top
    for _, ir in abs_items:
        assert ir.top >= shelf_top, "shelf items must be drawn inside the shelf, not at the screen top"
    a = {"col": 0, "row": 0, "col_span": 2, "row_span": 2}
    b = {"col": 1, "row": 1, "col_span": 1, "row_span": 1}
    c = {"col": 3, "row": 3, "col_span": 1, "row_span": 1}
    assert r._cells_overlap(a, b) and not r._cells_overlap(a, c)
    r.error_pulse = {}
    assert r._resize_corner((100, 100, 200, 100), (300, 200)) == "br"
    from slopsualizer.gui.widgets import Slider
    vals = []
    s = Slider(0, 0, 100, "bars", 4, 128, 32, vals.append)
    s._set_from_x(50)
    assert isinstance(vals[-1], int), f"int slider must snap to whole numbers, got {vals[-1]!r}"
    fs = Slider(0, 0, 100, "turns", 0.1, 4.0, 1.0, vals.append, step=0.1)
    fs._set_from_x(33)
    assert abs(vals[-1] - round(vals[-1] * 10) / 10) < 1e-9, f"float slider must snap to 0.1, got {vals[-1]}"
    fs.editing = True
    fs.text = "2"
    for ch, key in ((".", pygame.K_PERIOD), ("7", pygame.K_7)):
        fs.handle(pygame.event.Event(pygame.KEYDOWN, key=key, unicode=ch))
    fs.handle(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, unicode=""))
    assert vals[-1] == 2.7, f"text entry should commit 2.7, got {vals[-1]}"
    assert r._corner_resize_zone((r.screen.get_width() - 5, r.screen.get_height() - 5))
    assert not r._corner_resize_zone((10, 10))
    r.config.data["window_mode"] = "windowed"
    assert not r._corner_resize_zone((r.screen.get_width() - 5, r.screen.get_height() - 5))
    r.config.data["window_mode"] = "borderless"
    from slopsualizer.config import Config as Cfg2
    fresh = Cfg2.load(None)
    grid = dict(fresh.grid)
    grid["_modules"] = [{"cell": {"col": 0, "row": 0, "col_span": 1, "row_span": 1}}]
    rx, ry, rw, rh = compute_rects(grid, fresh.window["width"], fresh.window["height"])[0]
    assert abs(rw - rh) <= 6, f"default 16:9 grid cells should be (near-)square, got {rw}x{rh}"
    eng.get_spectrum(64)
    assert eng._spec_cache is not None
    s1 = eng.get_spectrum(64)
    s2 = eng.get_spectrum(64)
    assert s1 is s2, "spectrum should be cached per audio frame"
    r.set_resolution("1280x720")
    assert r.config.window["width"] == 1280 and r.config.window["height"] == 720
    r.set_resolution("1920x1080")
    r.popup = {"kind": "settings"}
    from slopsualizer.popups import settings_widgets, module_widgets
    ws = settings_widgets(r, 20, 50, 440)
    assert len(ws) >= 10
    ws = settings_widgets(r, 20, 50, 440)
    labels = [getattr(w, "label", "") for w in ws]
    assert any("explorer" in l for l in labels), "settings should offer opening the OS file explorer"
    assert "audio" in r.config.data and r.config.data["audio"]["mode"] == "file"
    assert r.config.data["audio"]["path"] == "assets/audio/demo.wav"
    from slopsualizer.audio_engine import engine_from_config
    eng3 = engine_from_config(r.config)
    assert eng3.mode == "file" and eng3.path.endswith("demo.wav"), "bundled demo track should be the default source"
    r.config.data["audio"]["path"] = ""
    eng4 = engine_from_config(r.config)
    assert eng4.mode == "system", "no file configured should fall back to desktop audio"
    assert "input" in REG2 and "title" not in REG2
    assert len(REG2) >= 40, f"expected many modules, got {len(REG2)}"
    assert "react3d" in REG2 and "spin3d" in REG2 and "image" in REG2
    assert "cable" not in REG2 and "anchor" not in REG2 and "dot_eq" not in REG2
    from slopsualizer.theme import SHAPE_THEMES, THEMES
    assert "hexagon" in SHAPE_THEMES and "triangle" in SHAPE_THEMES
    assert len(THEMES) >= 8
    r.config.grid.update({"cols": 16, "rows": 9})
    r.config.data["grid"].update({"cols": 16, "rows": 9})
    spec = default_spec("pulse")
    spec["cell"] = {"col": 2, "row": 2, "col_span": 3, "row_span": 3}
    br = r._prospective_cell(spec, "br", 5, 5)
    assert (br["col"], br["row"], br["col_span"], br["row_span"]) == (2, 2, 4, 4)
    tl = r._prospective_cell(spec, "tl", 0, 0)
    assert (tl["col"], tl["row"], tl["col_span"], tl["row_span"]) == (0, 0, 5, 5)
    r.shelf_query = "beat"
    items, _ = r._shelf_metrics()
    assert 0 < len(items) < len(REG2), "search should filter shelf"
    r.shelf_query = ""
    r.set_shape_theme("hexagon")
    assert r.config.shape_theme == "hexagon"
    r.set_shape_theme("squircle")
    assert default_spec("label")["effect"] == "none"
    assert default_spec("blink")["shape"] == "theme"
    for text_mod in ("input", "label", "bpm"):
        spec = default_spec(text_mod)
        assert isinstance(spec["font_size"], int), f"{text_mod} needs an integer font_size"
        from slopsualizer.popups import NUMERIC_FIELDS, module_widgets
        assert "font_size" in NUMERIC_FIELDS
    ws = module_widgets(r, 20, 50, 440, default_spec("label"))
    slider_labels = [getattr(w, "label", "") for w in ws]
    assert "font_size" in slider_labels, "text modules must expose a font size slider"
    r.popup = {"kind": "module", "spec": default_spec("bars")}
    ws = module_widgets(r, 20, 50, 440, r.popup["spec"])
    assert len(ws) >= 3
    alpha_sliders = [w for w in ws if getattr(w, "label", "") == "panel alpha"]
    assert len(alpha_sliders) == 1, "panel alpha slider must appear exactly once"
    r.popup["spec"]["panel_alpha"] = 100
    ws = module_widgets(r, 20, 50, 440, r.popup["spec"])
    assert len([w for w in ws if getattr(w, "label", "") == "panel alpha"]) == 1, "no duplicate alpha slider"
    r.close_popup()
    assert r.popup is None
    from slopsualizer.runtime import bpm_from_taps
    assert abs(bpm_from_taps([0.0, 0.5, 1.0, 1.5]) - 120.0) < 0.01
    assert bpm_from_taps([0.0]) is None
    r.runtime.set_paused(True)
    p1 = r.runtime.beat_phase()
    import time as _t
    _t.sleep(0.05)
    assert r.runtime.beat_phase() == p1, "beat must freeze while paused"
    r.runtime.set_paused(False)
    assert "tapper" not in REG2 and "bpm" in REG2
    r.shelf_scroll = 9999
    items, sh = r._shelf_metrics()
    r.shelf_scroll = 0
    pygame.quit()
    print("SMOKE TEST PASSED")


def _make_wav():
    sr = 44100
    t = np.linspace(0, 1, sr, endpoint=False)
    path = os.path.join(tempfile.mkdtemp(), "tone.wav")
    sf.write(path, 0.4 * np.sin(2 * np.pi * 220 * t), sr)
    return path


if __name__ == "__main__":
    main()
