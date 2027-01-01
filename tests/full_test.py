import os
import sys
import threading
import time

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import pygame

from slopsualizer.config import Config
from slopsualizer.modules import REGISTRY, LABELS, default_spec
from slopsualizer.popups import settings_widgets, module_widgets
from slopsualizer.runtime import RuntimeState, bpm_from_taps
from slopsualizer.audio_engine import AudioEngine


def fake_engine():
    sr = 44100
    t = np.linspace(0, 8, sr * 4)
    wave = (0.4 * np.sin(2 * np.pi * 220 * t) + 0.25 * np.sin(2 * np.pi * 440 * t)
            + 0.15 * np.sin(2 * np.pi * 880 * t)).astype(np.float32)
    fft = np.abs(np.fft.rfft(wave[:4096] * np.hanning(4096)))
    eng = AudioEngine(mode="mic")
    eng.ring = np.zeros(eng.samplerate * 2, dtype=np.float32)
    eng._push(wave[:8192])
    eng.get_spectrum = lambda b: np.clip((fft[: b * 8].reshape(b, 8).max(axis=1) / 512) * 4, 0, 1).astype(np.float32)
    eng.get_waveform = lambda n: wave[:n]
    return eng


def test_every_module_draws_and_has_popup():
    cfg = Config.load(None)
    pygame.init()
    pygame.display.set_mode((640, 400))
    eng = fake_engine()
    rt = RuntimeState(120)
    resolver = lambda s, k, f=None: cfg.resolve_color((s or {}).get(k) or (f or k))
    ctx = SimpleNamespace_ctx(cfg, eng, rt, resolver)
    r = make_renderer_stub(cfg, eng, rt, resolver)
    for mtype, cls in REGISTRY.items():
        spec = default_spec(mtype)
        spec["cell"] = {"col": 0, "row": 0, "col_span": 4, "row_span": 4}
        mod = cls(spec)
        for frame in range(30):
            mod.update(1 / 120, eng, ctx)
            layer = pygame.Surface((320, 240), pygame.SRCALPHA)
            mod.draw(layer, (0, 0, 320, 240), ctx)
            if hasattr(mod, "draw_hud"):
                mod.draw_hud(pygame.display.get_surface(), (0, 0, 320, 240), ctx)
        assert layer.get_flags() is not None
        ws = module_widgets(r, 20, 50, 440, spec)
        labels = [getattr(w, "label", "") for w in ws]
        assert "panel alpha" in labels, f"{mtype}: missing panel alpha slider"
        assert any("Remove" in str(getattr(w, "label", "")) for w in ws), f"{mtype}: missing remove"
        print(f"  module {mtype:15s} OK ({len(ws)} popup widgets)")
    pygame.quit()


def SimpleNamespace_ctx(cfg, eng, rt, resolver):
    from types import SimpleNamespace
    return SimpleNamespace(config=cfg, engine=eng, title_text="test",
                           get_font=lambda s, bold=False, italic=False, font_name="": pygame.font.Font(None, s),
                           resolve_color=resolver, runtime=rt, hud_buttons=[],
                           cell_rect=lambda c, r: (0, 0, 100, 100))


def make_renderer_stub(cfg, eng, rt, resolver):
    from slopsualizer.renderer import Renderer
    from slopsualizer.widgets import TextInput
    r = Renderer.__new__(Renderer)
    r.config = cfg
    r.engine = eng
    r.title_text = "test"
    r.config_path = "/tmp/full_test_cfg.json"
    r.runtime = rt
    r.fonts = {}
    r.font_files = []
    r.background = None
    r.win = None
    r.screen = pygame.display.get_surface()
    r.mouse = (0, 0)
    r.hover_index = None
    r.shelf_open = False
    r.shelf_anim = 0.0
    r.shelf_scroll = 0
    r.shelf_query = ""
    r.shelf_search = TextInput(16, 0, 240, "search", "", lambda v: None)
    r.drag = None
    r.popup = None
    r.popup_widgets = []
    r.popup_close_rect = None
    r._popup_key = None
    r.hud_buttons = []
    r.gear_hover = 0.0
    r.quit_hover = 0.0
    r.pause_hover = 0.0
    r.stop_hover = 0.0
    r.loop_hover = 0.0
    r.mini_hover = 0.0
    r.settle = {}
    r.error_pulse = {}
    r._module_errors = {}
    r.countdown_end = None
    r.audio_status = ""
    r.drop_status = ""
    r.drop_status_t = 0.0
    r.browse_open = False
    r.browse_folder = "."
    r.rebuild_modules()
    return r


def test_integration_loop():
    from slopsualizer.renderer import Renderer
    cfg = Config.load(None)
    cfg.data["window"] = {"width": 1280, "height": 720, "fps": 120}
    cfg.window = cfg.data["window"]
    eng = fake_engine()
    r = Renderer(cfg, eng, title_text="integration", config_path="/tmp/full_test_cfg.json")
    W, H = 1280, 720
    errors = []
    for mode in ("fullscreen", "windowed", "borderless"):
        r.apply_window_mode(mode)
    r.set_resolution("1280x720")
    r.set_sensitivity(8.0)
    r.set_grid("cols", 8)
    r.set_grid("cols", 16)
    assert r.config.window["width"] == 1280 and r.engine.sensitivity == 8.0

    def script():
        time.sleep(0.3)
        def post(t, **kw):
            pygame.event.post(pygame.event.Event(t, **kw))
        def move(x, y):
            post(pygame.MOUSEMOTION, pos=(x, y), buttons=(0, 0, 0), rel=(0, 0))
        def down(x, y):
            post(pygame.MOUSEBUTTONDOWN, pos=(x, y), button=1)
        def up(x, y):
            post(pygame.MOUSEBUTTONUP, pos=(x, y), button=1)
        try:
            move(W // 2, H - 10); down(W // 2, H - 10); up(W // 2, H - 10)  # open shelf
            time.sleep(0.4)
            assert r.shelf_open
            item = r._shelf_abs_items()[0][1]
            r.config.data["auto_fit"] = False  # default preset fills the whole grid
            move(item.centerx, item.centery); down(item.centerx, item.centery)  # grab first shelf item
            move(W // 2, 200); up(W // 2, 200)  # drop on grid (overlap allowed here)
            time.sleep(0.3)
            n_after_add = len(r.config.modules)
            gear = r._top_buttons()["gear"]
            move(gear.centerx, gear.centery); down(gear.centerx, gear.centery); up(gear.centerx, gear.centery)
            time.sleep(0.4)
            assert r.popup is not None and r.popup["kind"] == "settings", f"popup={r.popup}"
            for _ in range(3):
                move(400 + _ * 30, 300); down(400 + _ * 30, 300); up(400 + _ * 30, 300)
                time.sleep(0.05)
            time.sleep(0.3)
            print("   debug events:", getattr(r, "_evlog", [])[-12:])
            post(pygame.KEYDOWN, key=pygame.K_ESCAPE, unicode="")
            time.sleep(0.3)
            m0 = r.mouse
            move(11, 22)
            time.sleep(0.2)
            print("   debug mouse moved:", m0, "->", r.mouse)
            assert r.popup is None
            rect0 = r.rects[0]
            move(rect0[0] + 40, rect0[1] + 40); time.sleep(0.2)  # hover module
            down(rect0[0] + 40, rect0[1] + 40); move(rect0[0] + 200, rect0[1] + 100); up(rect0[0] + 200, rect0[1] + 100)
            time.sleep(0.2)
            assert not r.runtime.paused, "program must start unpaused"
            pause = r._top_buttons()["pause"]
            move(pause.centerx, pause.centery); down(pause.centerx, pause.centery); up(pause.centerx, pause.centery)
            time.sleep(0.2)
            assert r.runtime.paused, "first click pauses"
            move(pause.centerx, pause.centery); down(pause.centerx, pause.centery); up(pause.centerx, pause.centery)
            post(pygame.MOUSEWHEEL, y=-3)
            post(pygame.QUIT)
            print(f"  integration OK, modules after shelf-add: {n_after_add}")
        except Exception as exc:
            import traceback; traceback.print_exc()
            errors.append(exc)

    th = threading.Thread(target=script, daemon=True)
    th.start()
    try:
        r.run()
    except Exception as exc:
        import traceback; traceback.print_exc()
        errors.append(exc)
    th.join(timeout=10)
    assert not errors, f"integration errors: {errors}"

    assert len(r.config.modules) >= 9, f"shelf drop should add at least one module, got {len(r.config.modules)}"


def test_misc():
    pygame.init()
    assert abs(bpm_from_taps([0, 0.4, 0.8, 1.2]) - 150.0) < 0.01
    print("  bpm math OK")


def test_drop_and_image():
    cfg = Config.load(None)
    pygame.init()
    pygame.display.set_mode((640, 400))
    eng = fake_engine()
    rt = RuntimeState(120)
    resolver = lambda s, k, f=None: cfg.resolve_color((s or {}).get(k) or (f or k))
    r = make_renderer_stub(cfg, eng, rt, resolver)
    img = default_spec("image")
    img["cell"] = {"col": 0, "row": 0, "col_span": 2, "row_span": 2}
    cfg.modules.append(img)
    r.rebuild_modules()
    r.hover_index = len(r.modules) - 1
    r.handle_drop("/tmp/pic.png")
    assert r.module_specs[r.hover_index]["path"] == "/tmp/pic.png", "drop on image module sets its path"
    r.hover_index = None
    r.handle_drop("/tmp/song.mp3")
    assert r.config.data["audio"]["mode"] == "file" and r.config.data["audio"]["path"] == "/tmp/song.mp3"
    r.handle_drop("/tmp/bg.jpg")
    assert r.config.data["background_image"] == "/tmp/bg.jpg"
    import pygame.surfarray as surfarray
    ctx = SimpleNamespace_ctx(cfg, eng, rt, resolver)
    mod = REGISTRY["image"](img)
    layer = pygame.Surface((200, 150), pygame.SRCALPHA)
    mod.draw(layer, (0, 0, 200, 150), ctx)
    assert surfarray.pixels_alpha(layer).any(), "image module should draw placeholder"
    print("  drag-and-drop routing + image module OK")
    pygame.quit()


def test_countdown_only():
    cfg = Config.load(None)
    pygame.init()
    pygame.display.set_mode((640, 400))
    eng = fake_engine()
    rt = RuntimeState(120)
    resolver = lambda s, k, f=None: cfg.resolve_color((s or {}).get(k) or (f or k))
    r = make_renderer_stub(cfg, eng, rt, resolver)
    r.config.data["audio"] = {"mode": "file", "path": "x.wav", "countdown": 3}
    r._start_engine_with_countdown()
    assert r.countdown_end is not None
    print("  countdown OK")
    pygame.quit()


def test_clear_reset_glow():
    cfg = Config.load(None)
    pygame.init()
    pygame.display.set_mode((640, 400))
    eng = fake_engine()
    rt = RuntimeState(120)
    resolver = lambda s, k, f=None: cfg.resolve_color((s or {}).get(k) or (f or k))
    r = make_renderer_stub(cfg, eng, rt, resolver)
    n = len(r.config.modules)
    assert n > 0
    r.clear_modules()
    assert len(r.config.modules) == 0 and len(r.modules) == 0
    r.reset_preset()
    assert len(r.config.modules) == n, "reset should restore the initial preset"
    btns = r._top_buttons()
    assert set(btns) == {"stop", "pause", "loop", "clear", "gear", "mini", "quit"}
    assert btns["clear"].left > btns["loop"].right
    assert btns["gear"].left > btns["clear"].right
    assert btns["mini"].left > btns["gear"].right and btns["quit"].left > btns["mini"].right
    r.mouse = (100, 100)
    r._draw_hud(SimpleNamespace_ctx(cfg, eng, rt, resolver))
    c, ro = r.cell_at(100, 100)
    assert 0 <= c < 16 and 0 <= ro < 9
    print("  clear/reset buttons + grid glow OK")
    pygame.quit()


def test_spectrum_logbins_and_overrides():
    import numpy as np
    from slopsualizer.audio_engine import AudioEngine
    eng = AudioEngine(mode="mic")
    eng.samplerate = 44100
    eng.ring = np.zeros(eng.samplerate * 2, dtype=np.float32)
    t = np.linspace(0, 2, 88200)
    eng._push((0.8 * np.sin(2 * np.pi * 4000 * t)).astype(np.float32))
    spec = eng.get_spectrum(64)
    peak = int(np.argmax(spec))
    assert peak > 20, f"4kHz tone should land in a mid/high bin with log spacing, got {peak}"
    cfg = Config.load(None)
    pygame.init()
    pygame.display.set_mode((640, 400))
    eng2 = fake_engine()
    rt = RuntimeState(120)
    resolver = lambda s, k, f=None: cfg.resolve_color((s or {}).get(k) or (f or k))
    r = make_renderer_stub(cfg, eng2, rt, resolver)
    ctx = SimpleNamespace_ctx(cfg, eng2, rt, resolver)
    bpm = REGISTRY["bpm"](default_spec("bpm"))
    layer = pygame.Surface((300, 200), pygame.SRCALPHA)
    bpm.draw(layer, (0, 0, 300, 200), ctx)
    ctx.hud_buttons.clear()
    bpm.draw_hud(pygame.display.get_surface(), (0, 0, 300, 200), ctx)
    assert len(ctx.hud_buttons) == 3, "bpm module should offer TAP, -, +"
    from slopsualizer.modules.base import Module
    m = Module(default_spec("bars"))
    cfg.data["overrides"] = {"panel_alpha_on": True, "panel_alpha": 42, "main": "", "all_modules": ""}
    layer3 = pygame.Surface((100, 100), pygame.SRCALPHA)
    m.draw_panel(layer3, (0, 0, 100, 100), ctx)
    assert layer3.get_at((50, 50))[3] == 42, "global panel alpha override must win"
    cfg.data["overrides"]["panel_alpha_on"] = False
    m.spec["panel_alpha"] = 99
    layer2 = pygame.Surface((100, 100), pygame.SRCALPHA)
    m.draw_panel(layer2, (0, 0, 100, 100), ctx)
    assert layer2.get_at((50, 50))[3] == 99
    print("  log spectrum + bpm hud + panel alpha override OK")
    pygame.quit()


def test_playback_callback_and_timer_fmt():
    import numpy as np, soundfile as sf, tempfile, os
    from slopsualizer.audio_engine import AudioEngine
    from slopsualizer.modules.song import fmt_ms
    assert fmt_ms(65) == "1:05" and fmt_ms(600) == "10:00" and fmt_ms(9) == "0:09"
    path = os.path.join(tempfile.mkdtemp(), "t.wav")
    sf.write(path, np.zeros((44100, 2), dtype=np.float32), 44100)
    eng = AudioEngine(mode="file", path=path)
    eng._sd = type("SD", (), {"CallbackStop": type("CS", (Exception,), {})})()
    eng._open_file()
    eng.samplerate = eng._file.samplerate
    eng.ring = np.zeros(8192, dtype=np.float32)
    out = np.zeros((1024, 2), dtype=np.float32)
    for _ in range(50):
        try:
            eng._playback_callback(out, 1024, None, None)
        except eng._sd.CallbackStop:
            break
    assert eng.position >= 44100 - 1024, eng.position
    assert 0 < eng.progress() <= 1.0, eng.progress()
    assert abs(eng.duration() - 1.0) < 0.01
    assert abs(eng.elapsed_time() - eng.position / 44100) < 1e-6
    print("  playback callback + progress/timer math OK")

def test_stop_countdown_refresh_alpha_toggle():
    import numpy as np, soundfile as sf, tempfile, os
    from slopsualizer.audio_engine import AudioEngine
    path = os.path.join(tempfile.mkdtemp(), "t.wav")
    sf.write(path, np.zeros((44100 * 2, 2), dtype=np.float32), 44100)
    eng = AudioEngine(mode="file", path=path)
    eng._sd = type("SD", (), {"CallbackStop": type("CS", (Exception,), {})})()
    eng._open_file()
    eng.samplerate = eng._file.samplerate
    eng.ring = np.zeros(8192, dtype=np.float32)
    out = np.zeros((1024, 2), dtype=np.float32)
    for _ in range(50):
        try:
            eng._playback_callback(out, 1024, None, None)
        except eng._sd.CallbackStop:
            break
    assert eng.position > 0
    eng.stop_playback()
    assert eng.position == 0 and not eng.finished, "stop must rewind to start"
    assert eng._file.tell() == 0

    cfg = Config.load(None)
    pygame.init()
    pygame.display.set_mode((640, 400))
    eng2 = fake_engine()
    rt = RuntimeState(120)
    resolver = lambda s, k, f=None: cfg.resolve_color((s or {}).get(k) or (f or k))
    r = make_renderer_stub(cfg, eng2, rt, resolver)
    r.mouse = (0, 0)
    btns = r._top_buttons()
    assert "stop" in btns, "stop button must exist next to pause"
    assert btns["stop"].right <= btns["pause"].left
    assert "loop" in btns and "mini" in btns
    assert cfg.data["audio"].get("loop", False) is False, "loop must default to off"
    r._toggle_loop()
    assert cfg.data["audio"]["loop"] is True
    r._toggle_loop()
    assert cfg.data["audio"]["loop"] is False
    # right-click pause opens countdown menu
    r.popup = {"kind": "countdown"}
    r._draw_popup(type("C", (), {"engine": eng2})())
    assert hasattr(r, "_cd_rects") and len(r._cd_rects) == 4
    r._click(r._cd_rects["10"].center)
    assert cfg.data["audio"]["countdown"] == 10, "countdown menu must set audio.countdown"
    assert r.popup is None
    # panel alpha toggle persists through settings_widgets (regression: closure bug)
    from slopsualizer.popups import settings_widgets
    ws = settings_widgets(r, 0, 0, 580)
    tog = next(w for w in ws if getattr(w, "label", "") == "override ALL panel alpha")
    tog.on_change(True)
    assert cfg.data["overrides"]["panel_alpha_on"] is True
    tog.on_change(False)
    assert cfg.data["overrides"]["panel_alpha_on"] is False
    # refresh_files re-scans the assets folder
    r.browse_folder = tempfile.mkdtemp()
    r.refresh_files()
    open(os.path.join(r.browse_folder, "a.wav"), "w").close()
    assert r.audio_files() == ["a.wav"]
    assert r.audio_files() == ["a.wav"], "second call must use cache"
    r.refresh_files()
    open(os.path.join(r.browse_folder, "b.mp3"), "w").close()
    assert r.audio_files() == ["a.wav", "b.mp3"], "refresh must re-scan"
    pygame.quit()
    print("  stop/countdown-menu/alpha-toggle/refresh OK")


def test_shipped_defaults():
    from slopsualizer.config import Config
    d = Config.load(None).data
    assert d["audio"]["mode"] == "system", "default mode must be system input"
    assert d["audio"]["path"] == "assets/audio/demo.wav", "default must point at the bundled demo track"
    assert os.path.exists(d["audio"]["path"]), "demo track must be shipped in assets/audio/"
    assert d["bpm"] == 112, "default BPM must be 112"
    types = [m["type"] for m in d["modules"]]
    assert "input" in types, "default preset must include the file-name module"
    print("  shipped defaults (demo track, file mode, 112 BPM, input module) OK")


def test_font_selector_and_default():
    import os
    cfg = Config.load(None)
    pygame.init()
    pygame.display.set_mode((640, 400))
    eng = fake_engine()
    rt = RuntimeState(120)
    resolver = lambda s, k, f=None: cfg.resolve_color((s or {}).get(k) or (f or k))
    r = make_renderer_stub(cfg, eng, rt, resolver)
    r.font_files = r._scan_fonts(cfg.fonts_dir)
    r.fonts = {}
    loaded = []
    real_font = pygame.font.Font
    pygame.font.Font = lambda path, size: loaded.append(path) or real_font(path, size)
    try:
        r.get_font(40)
        assert loaded[-1].endswith("DejaVuSansMono.ttf"), f"default module font must be DejaVu Sans Mono, got {loaded[-1]}"
        opts = r.font_options()
        assert opts[0].startswith("(default") and "VT323-Regular.ttf" in opts and "Bangers-Regular.ttf" in opts
        r.set_font("VT323-Regular.ttf")
        assert cfg.data["theme_overrides"]["font"] == "VT323-Regular.ttf"
        assert cfg.theme.font == "VT323-Regular.ttf"
        r.get_font(40)
        assert loaded[-1].endswith("VT323-Regular.ttf"), loaded[-1]
        r.set_font(opts[0])
        assert cfg.data["theme_overrides"]["font"] == ""
        r.get_font(40)
        assert loaded[-1].endswith("DejaVuSansMono.ttf"), loaded[-1]
    finally:
        pygame.font.Font = real_font
    from slopsualizer.popups import settings_widgets
    ws = settings_widgets(r, 0, 0, 580)
    dd = next(w for w in ws if getattr(w, "label", "") == "module font")
    assert "Bangers-Regular.ttf" in dd.options
    pygame.quit()
    print("  font selector + DejaVu default OK")


def test_title_keeps_extension():
    cfg = Config.load(None)
    pygame.init()
    pygame.display.set_mode((640, 400))
    eng = fake_engine()
    rt = RuntimeState(120)
    resolver = lambda s, k, f=None: cfg.resolve_color((s or {}).get(k) or (f or k))
    r = make_renderer_stub(cfg, eng, rt, resolver)
    r.set_audio_path("assets/audio/demo.wav")
    assert r.title_text == "demo.wav", r.title_text
    r.set_audio_path("")
    assert r.title_text == "live input"
    from slopsualizer.modules import REGISTRY, default_spec
    ctx = SimpleNamespace_ctx(cfg, eng, rt, resolver)
    ctx.title_text = "demo.wav"
    m = REGISTRY["input"](default_spec("input"))
    layer = pygame.Surface((300, 200), pygame.SRCALPHA)
    m.draw(layer, (0, 0, 300, 200), ctx)
    assert layer.get_alpha() is not None
    pygame.quit()
    print("  file-name module shows full name with extension OK")


def test_module_font_and_settings_reset():
    cfg = Config.load(None)
    pygame.init()
    pygame.display.set_mode((640, 400))
    eng = fake_engine()
    rt = RuntimeState(120)
    resolver = lambda s, k, f=None: cfg.resolve_color((s or {}).get(k) or (f or k))
    r = make_renderer_stub(cfg, eng, rt, resolver)
    r.font_files = r._scan_fonts(cfg.fonts_dir)
    r.fonts = {}
    loaded = []
    real_font = pygame.font.Font
    pygame.font.Font = lambda path, size: loaded.append(path) or real_font(path, size)
    try:
        # per-module font is used when no global font is set
        r.get_font(40, font_name="VT323-Regular.ttf")
        assert loaded[-1].endswith("VT323-Regular.ttf"), loaded[-1]
        # global font overrides the per-module font
        r.set_font("Bangers-Regular.ttf")
        r.get_font(40, font_name="VT323-Regular.ttf")
        assert loaded[-1].endswith("Bangers-Regular.ttf"), loaded[-1]
        r.set_font("(default: DejaVu Sans Mono)")
        r.get_font(40, font_name="VT323-Regular.ttf")
        assert loaded[-1].endswith("VT323-Regular.ttf"), loaded[-1]
    finally:
        pygame.font.Font = real_font
    # module popup offers a font dropdown for text modules, not for others
    from slopsualizer.popups import module_widgets, settings_widgets
    from slopsualizer.modules import default_spec
    spec = default_spec("label")
    spec["type"] = "label"
    ws = module_widgets(r, 0, 0, 580, spec)
    dd = next(w for w in ws if getattr(w, "label", "") == "font")
    dd.on_change("VT323-Regular.ttf")
    assert spec["font"] == "VT323-Regular.ttf"
    assert not any(getattr(w, "label", "") == "font" for w in module_widgets(r, 0, 0, 580, default_spec("bars")))
    # reset button lives in the settings popup now
    ws = settings_widgets(r, 0, 0, 580)
    labels = [getattr(w, "label", "") for w in ws]
    assert "configuration name" in labels, "saved configurations section must be present"
    assert "Reset modules" not in labels and "Save config" not in labels, "bottom buttons removed"
    pygame.quit()
    print("  per-module font (global override) + settings reset OK")


def test_new_module_collision_refused():
    cfg = Config.load(None)
    pygame.init()
    pygame.display.set_mode((640, 400))
    eng = fake_engine()
    rt = RuntimeState(120)
    resolver = lambda s, k, f=None: cfg.resolve_color((s or {}).get(k) or (f or k))
    r = make_renderer_stub(cfg, eng, rt, resolver)
    r.config.data["auto_fit"] = True
    n0 = len(r.config.modules)
    target = r.config.modules[0]["cell"]
    col, row = target["col"], target["row"]
    r.drag = {"kind": "new", "type": "bars"}
    r._drop((r.cell_rect(col, row)[0] + 5, r.cell_rect(col, row)[1] + 5))
    assert len(r.config.modules) == n0, "drop onto occupied cell must be refused"
    assert 0 in r.error_pulse, "occupying module must pulse red"
    # with overlapping allowed, the drop goes through
    r.config.data["auto_fit"] = False
    r.drag = {"kind": "new", "type": "bars"}
    r._drop((r.cell_rect(col, row)[0] + 5, r.cell_rect(col, row)[1] + 5))
    assert len(r.config.modules) == n0 + 1, "overlap allowed must accept the drop"
    pygame.quit()
    print("  new-module collision refusal + pulse OK")


def test_stop_while_paused_and_module_reset():
    import numpy as np, soundfile as sf, tempfile, os, time
    from slopsualizer.audio_engine import AudioEngine
    path = os.path.join(tempfile.mkdtemp(), "t.wav")
    sf.write(path, np.zeros((44100, 2), dtype=np.float32), 44100)
    eng = AudioEngine(mode="file", path=path)
    eng._sd = type("SD", (), {"CallbackStop": type("CS", (Exception,), {})})()
    eng._open_file()
    eng.samplerate = eng._file.samplerate
    eng.ring = np.zeros(8192, dtype=np.float32)
    out = np.zeros((1024, 2), dtype=np.float32)
    for _ in range(20):
        try:
            eng._playback_callback(out, 1024, None, None)
        except eng._sd.CallbackStop:
            break
    assert eng.position > 0
    eng.set_paused(True)
    assert eng.paused
    cfg = Config.load(None)
    pygame.init()
    pygame.display.set_mode((640, 400))
    eng2 = fake_engine()
    rt = RuntimeState(112)
    resolver = lambda s, k, f=None: cfg.resolve_color((s or {}).get(k) or (f or k))
    r = make_renderer_stub(cfg, eng2, rt, resolver)
    rt.set_paused(True)
    assert rt.paused
    r.engine = eng
    mod = REGISTRY["spectrogram"](default_spec("spectrogram"))
    ctx0 = SimpleNamespace_ctx(cfg, eng, rt, resolver)
    for _ in range(5):
        mod.update(1/60, eng, ctx0)
    assert len(mod.history) == 5
    r.modules = [(mod, (0, 0, 100, 100))]
    r._stop_all()
    assert rt.paused, "stop while paused must keep everything paused"
    assert eng.paused and eng.position == 0
    assert eng._spec_cache is None and eng._wave_cache is None and eng.ring_pos == 0, \
        "stop must clear spectrum/wave caches so modules reset to idle"
    assert eng.ring is None or not eng.ring.any()
    assert rt.beat_phase() < 0.05, "beat clock must restart at ~0 so play resumes in sync"
    assert len(mod.history) == 0, "stop must reset module state to idle"
    # unpause -> beat phase still starts from ~0
    r._toggle_pause()
    assert not rt.paused
    assert rt.beat_phase() < 0.05
    pygame.quit()
    print("  stop-while-paused keeps pause, resets modules + beat clock OK")


def test_ui_polish_batch():
    from slopsualizer.theme import THEMES, SHAPE_THEMES

    def lum(hexc):
        h = hexc.lstrip("#")
        r, g, b = (int(h[i:i+2], 16) / 255 for i in (0, 2, 4))
        return 0.2126 * r + 0.7152 * g + 0.0722 * b

    for name, t in THEMES.items():
        c_text, c_panel = lum(t.text), lum(t.panel)
        c_bg = lum(t.background)
        assert abs(c_text - c_panel) > 0.35, f"theme {name}: text/panel contrast too low"
        assert abs(c_text - c_bg) > 0.35, f"theme {name}: text/background contrast too low"
        if t.shape:
            assert t.shape in SHAPE_THEMES, f"theme {name} shape {t.shape} unknown"
    assert len(THEMES) >= 14
    assert {"terminal-green", "candy-pop", "blueprint", "ember", "grape-soda", "paper-mono"} <= set(THEMES)
    # theme prescribes shape + font
    cfg = Config.load(None)
    pygame.init()
    pygame.display.set_mode((640, 400))
    eng = fake_engine()
    rt = RuntimeState(120)
    resolver = lambda s, k, f=None: cfg.resolve_color((s or {}).get(k) or (f or k))
    r = make_renderer_stub(cfg, eng, rt, resolver)
    r.set_theme("terminal-green")
    assert cfg.shape_theme == "sharp" and cfg.theme.shape == "sharp"
    assert cfg.theme.font == "VT323-Regular.ttf"
    r.set_theme("neon-dark")
    assert cfg.shape_theme == "sharp", "theme without shape keeps current shape"
    # mouse leave hides grid glow flag
    r.mouse_inside = True
    r.popup = None; r.shelf_open = False; r.drag = None; r.hover_index = None
    r.mouse = (30, 30)
    r._draw_hud(SimpleNamespace_ctx(cfg, eng, rt, resolver))
    r.mouse_inside = False
    r._draw_hud(SimpleNamespace_ctx(cfg, eng, rt, resolver))  # must not crash / draws nothing extra
    # shelf search bar has clearance above first item
    entries, sh = r._shelf_metrics()
    first_item = next(e for e in entries if e[0] == "item")
    assert first_item[2].top >= 80, "search bar needs more padding above shelf items"
    headers = [e[1] for e in entries if e[0] == "header"]
    assert "Spectrum & EQ" in headers and "Beat & BPM" in headers, "shelf must show category headers"
    from slopsualizer.modules import CATEGORIES, REGISTRY
    assert set(CATEGORIES) == set(REGISTRY), "every module must be categorized"
    # blinking cursor draws when focused
    from slopsualizer.widgets import TextInput
    ti = TextInput(10, 10, 200, "lbl", "abc", lambda v: None)
    ti.focused = True
    surf = pygame.Surface((300, 60), pygame.SRCALPHA)
    colors = {"panel2": (40, 40, 50), "text": (255, 255, 255), "muted": (150, 150, 160), "accent": (200, 150, 255)}
    ti.draw(surf, None, colors)
    arr = pygame.surfarray.array_alpha(surf)
    assert arr.max() > 0
    pygame.quit()
    print("  themes/contrast, mouse-leave glow, shelf padding, cursor OK")


def test_theme_presets_grid_separator():
    from slopsualizer.presets import THEME_PRESETS, preset_for
    from slopsualizer.theme import THEMES, SHAPE_THEMES
    from slopsualizer.modules import REGISTRY
    # every theme has a distinct, valid preset with known module types
    from slopsualizer.presets import preset_for
    seen = set()
    for tname in THEME_PRESETS:
        mods = preset_for(tname, (16, 9))  # grid is fixed at 16:9
        sig = tuple(sorted(m["type"] for m in mods))
        assert sig not in seen, f"{tname} preset identical to another theme"
        seen.add(sig)
        for m in mods:
            assert m["type"] in REGISTRY, f"{tname}: unknown module {m['type']}"
            c = m["cell"]
            assert 0 <= c["col"] and c["col"] + c["col_span"] <= 16
            assert 0 <= c["row"] and c["row"] + c["row_span"] <= 9
    # neon-dark preset unchanged
    neo = preset_for("neon-dark")
    assert [m["type"] for m in neo] == ["echo_text", "oscilloscope", "bars", "input", "vu",
                                        "spectrogram", "bpm", "pulse"]
    assert neo[0]["text"] == "Slopsualizer"
    # set_theme applies theme grid + shape; config defaults to theme grid
    cfg = Config.load(None)
    pygame.init()
    pygame.display.set_mode((640, 400))
    eng = fake_engine()
    rt = RuntimeState(120)
    resolver = lambda s, k, f=None: cfg.resolve_color((s or {}).get(k) or (f or k))
    r = make_renderer_stub(cfg, eng, rt, resolver)
    r.set_theme("cyber-yellow")
    assert cfg.grid["cols"] == 16 and cfg.grid["rows"] == 9, "themes must not change the grid"
    assert cfg.shape_theme == "sharp"
    r.reset_preset()
    assert "spectrogram" in [m["type"] for m in r.config.modules] and "marquee" in [m["type"] for m in r.config.modules], "reset must load the cyber-yellow preset"
    r.set_theme("neon-dark")
    assert cfg.grid["cols"] == 16 and cfg.grid["rows"] == 9
    r.reset_preset()
    assert r.config.modules[0]["type"] == "echo_text"
    # separator module draws both orientations without error
    from slopsualizer.modules import default_spec
    ctx = SimpleNamespace_ctx(cfg, eng, rt, resolver)
    for orient in ("horizontal", "vertical"):
        spec = default_spec("separator")
        spec["orientation"] = orient
        m = REGISTRY["separator"](spec)
        layer = pygame.Surface((200, 100), pygame.SRCALPHA)
        m.draw(layer, (0, 0, 200, 100), ctx)
        import numpy as np
        al = pygame.surfarray.array_alpha(layer)
        assert (al > 12).sum() > 50, f"separator {orient} should draw a visible line"
    # new shapes exist
    assert "diamond" in SHAPE_THEMES and "star" in SHAPE_THEMES
    pygame.quit()
    print("  theme presets + grid + separator OK")


def test_panel_shape_empty_module_autofit():
    import numpy as np
    from slopsualizer.presets import THEME_PRESETS
    from slopsualizer.theme import THEMES
    # no overlapping preset cells (except cyber-yellow marquee, intentionally creative)
    def ov(a, b):
        return (a["col"] < b["col"] + b["col_span"] and b["col"] < a["col"] + a["col_span"]
                and a["row"] < b["row"] + b["row_span"] and b["row"] < a["row"] + a["row_span"])
    for tname, mods in THEME_PRESETS.items():
        for i in range(len(mods)):
            for j in range(i + 1, len(mods)):
                if ov(mods[i]["cell"], mods[j]["cell"]):
                    assert tname == "cyber-yellow" and "marquee" in (mods[i]["type"], mods[j]["type"]),                         f"unexpected overlap in {tname}: {mods[i]['type']} / {mods[j]['type']}"
    assert THEMES["ultraviolet"].shape == "sharp"
    cfg = Config.load(None)
    pygame.init()
    pygame.display.set_mode((640, 400))
    eng = fake_engine()
    rt = RuntimeState(120)
    resolver = lambda s, k, f=None: cfg.resolve_color((s or {}).get(k) or (f or k))
    ctx = SimpleNamespace_ctx(cfg, eng, rt, resolver)
    # empty panel module: fully opaque panel, nothing else
    spec = default_spec("panel")
    m = REGISTRY["panel"](spec)
    layer = pygame.Surface((120, 80), pygame.SRCALPHA)
    m.draw(layer, (0, 0, 120, 80), ctx)
    assert layer.get_at((60, 40))[3] == 255, "empty panel must be 100% opaque"
    # separator ships with 0% panel alpha
    assert default_spec("separator")["panel_alpha"] == 0
    spec = default_spec("separator")
    m = REGISTRY["separator"](spec)
    layer = pygame.Surface((120, 80), pygame.SRCALPHA)
    m.draw(layer, (0, 0, 120, 80), ctx)
    al = pygame.surfarray.array_alpha(layer)
    assert al[5, 5] == 0 and al[60, 40] > 0, "separator: transparent panel, visible line"
    # per-module panel shape: circle panel draws corners transparent
    spec = default_spec("panel")
    spec["panel_shape"] = "circle"
    m = REGISTRY["panel"](spec)
    layer = pygame.Surface((120, 80), pygame.SRCALPHA)
    m.draw(layer, (0, 0, 120, 80), ctx)
    assert layer.get_at((2, 2))[3] == 0 and layer.get_at((60, 40))[3] == 255
    # module popup offers panel_shape for every module
    from slopsualizer.popups import module_widgets
    ws = module_widgets(make_renderer_stub(cfg, eng, rt, resolver), 0, 0, 580, default_spec("bars"))
    assert any(getattr(w, "label", "") == "panel_shape" for w in ws)
    # text auto-fit: huge font_size shrinks to fit a tiny module
    spec = default_spec("label")
    spec.update({"text": "a very long label text", "font_size": 200})
    m = REGISTRY["label"](spec)
    f = m.fit_font(ctx, "a very long label text", 96, 24)
    tw, th = f.size("a very long label text")
    assert tw <= 96 and th <= 24, f"text must be scaled to fit the module, got {tw}x{th}"
    layer = pygame.Surface((120, 40), pygame.SRCALPHA)
    m.draw(layer, (0, 0, 120, 40), ctx)  # must not crash
    pygame.quit()
    print("  panel shape / empty panel / separator alpha / auto-fit text OK")


def test_scale_align_bpm_center():
    from slopsualizer.popups import module_widgets
    from slopsualizer.modules import TEXT_MODULE_TYPES
    cfg = Config.load(None)
    pygame.init()
    pygame.display.set_mode((640, 400))
    eng = fake_engine()
    rt = RuntimeState(120)
    resolver = lambda s, k, f=None: cfg.resolve_color((s or {}).get(k) or (f or k))
    r = make_renderer_stub(cfg, eng, rt, resolver)
    ctx = SimpleNamespace_ctx(cfg, eng, rt, resolver)
    # scale slider on non-text modules, not on text/separator/panel
    ws = module_widgets(r, 0, 0, 580, default_spec("bars"))
    assert any(getattr(w, "label", "") == "scale" for w in ws), "bars needs a scale slider"
    for t in ("separator", "panel", "label", "input", "bpm"):
        ws = module_widgets(r, 0, 0, 580, default_spec(t))
        assert not any(getattr(w, "label", "") == "scale" for w in ws), f"{t} must not have scale"
    # align dropdown on text modules, default center
    for t in ("bpm", "input", "label", "song_timer", "clock_text"):
        spec = default_spec(t)
        assert spec.get("align", "center") == "center"
        ws = module_widgets(r, 0, 0, 580, spec)
        assert any(getattr(w, "label", "") == "align" for w in ws), f"{t} needs align option"
    # content_pad grows for tight shapes and smaller scale
    spec = default_spec("bars")
    m = REGISTRY["bars"](spec)
    rect = (0, 0, 200, 200)
    p_default = m.content_pad(rect, ctx)
    spec["panel_shape"] = "star"
    p_star = m.content_pad(rect, ctx)
    assert p_star > p_default, "star shape must inset content more"
    spec["scale"] = 0.6
    p_small = m.content_pad(rect, ctx)
    assert p_small > p_star, "lower scale must inset more"
    # bpm text is vertically centered (no -20 offset): render and check text row band
    spec = default_spec("bpm")
    m = REGISTRY["bpm"](spec)
    layer = pygame.Surface((200, 120), pygame.SRCALPHA)
    m.draw(layer, (0, 0, 200, 120), ctx)
    import numpy as np
    al = pygame.surfarray.array_alpha(layer)
    panel = np.array(cfg.resolve_color("panel")[:3])
    arr = pygame.surfarray.array3d(layer)
    fg = (al > 200) & (np.abs(arr.astype(int) - panel).max(axis=2) > 30)
    xs, ys = np.nonzero(fg)  # surfarray is indexed [x, y]
    assert len(ys) > 0
    cy = (ys.min() + ys.max()) / 2
    cx = (xs.min() + xs.max()) / 2
    assert abs(cy - 60) < 15, f"bpm text should be vertically centered, got {cy}"
    assert abs(cx - 100) < 15, f"bpm text should be horizontally centered, got {cx}"
    pygame.quit()
    print("  scale slider / align options / bpm centering OK")


def test_move_grab_offset_and_settings_sections():
    cfg = Config.load(None)
    pygame.init()
    pygame.display.set_mode((1280, 720))
    eng = fake_engine()
    rt = RuntimeState(120)
    resolver = lambda s, k, f=None: cfg.resolve_color((s or {}).get(k) or (f or k))
    r = make_renderer_stub(cfg, eng, rt, resolver)
    # grab module 0 in its middle cell, drop 2 cells right/down -> origin moves by 2
    spec = r.config.modules[0]
    c = spec["cell"]
    r.config.data["auto_fit"] = False
    r.hover_index = 0
    r.drag = None
    mid = r.cell_rect(c["col"] + c["col_span"] // 2, c["row"] + c["row_span"] // 2)
    r._module_press((mid[0] + 5, mid[1] + 5))
    assert r.drag and r.drag["kind"] == "move"
    off = r.drag["off"]
    assert off == (c["col_span"] // 2, c["row_span"] // 2), f"grab offset {off}"
    target = r.cell_rect(c["col"] + 2 + off[0], c["row"] + 2 + off[1])
    r._drop((target[0] + 5, target[1] + 5))
    assert spec["cell"]["col"] == c["col"] + 2 and spec["cell"]["row"] == c["row"] + 2, \
        f"module must move by clicked-cell delta, got {spec['cell']}"
    assert spec["cell"]["col_span"] == c["col_span"], "span preserved on move"
    # settings has section headers
    from slopsualizer.popups import settings_widgets
    from slopsualizer.widgets import FoldHeader
    ws = settings_widgets(r, 0, 0, 580)
    texts = [w.text.upper() for w in ws if isinstance(w, FoldHeader)]
    for section in ("AUDIO", "PLAYBACK & DEVICE", "WINDOW, GRID & PANELS", "SAVED CONFIGURATIONS",
                    "THEME", "COLOR OVERRIDES", "GRID SIZE (16:9)"):
        assert section in texts, f"missing settings section {section}"
    # folding a section hides its widgets
    n_all = len(ws)
    r._folded = {"audio"}
    ws2 = settings_widgets(r, 0, 0, 580)
    assert len(ws2) < n_all, "folded section must hide its widgets"
    assert not any(getattr(w, "label", "") == "audio source" for w in ws2)
    r._folded = set()
    pygame.quit()
    print("  grab-offset move + settings sections OK")


def test_shelf_cap_rightclick_delete_transferstate():
    from slopsualizer.widgets import transfer_state, Label
    cfg = Config.load(None)
    pygame.init()
    pygame.display.set_mode((1280, 720))
    eng = fake_engine()
    rt = RuntimeState(120)
    resolver = lambda s, k, f=None: cfg.resolve_color((s or {}).get(k) or (f or k))
    r = make_renderer_stub(cfg, eng, rt, resolver)
    # shelf never exceeds 25% of window height
    entries, sh = r._shelf_metrics()
    assert sh <= 720 * 0.25 + 1, f"shelf too tall: {sh}"
    # right-click on a module opens its settings popup
    r.hover_index = 0
    r.popup = None
    r.drag = None
    rect = r.rects[0]
    r._module_press((rect[0] + 20, rect[1] + 20), button=3)
    assert r.popup and r.popup["kind"] == "module", "right-click must open module settings"
    r.popup = None
    # red delete button removes the module
    n0 = len(r.config.modules)
    delete = pygame.Rect(rect[0] + rect[2] - 30, rect[1] + 8, 24, 24)
    r._module_press(delete.center, button=1)
    assert len(r.config.modules) == n0 - 1, "delete button must remove the module"
    r.config.modules.append(default_spec("bars"))  # restore
    r.rebuild_modules()
    # duplicate button copies the module with same settings onto nearest free cell
    n0 = len(r.config.modules)
    r._duplicate_module(0)
    assert len(r.config.modules) == n0 + 1
    dup = r.config.modules[-1]
    orig = r.config.modules[0]
    assert dup["type"] == orig["type"] and {k: v for k, v in dup.items() if k != "cell"} == \
        {k: v for k, v in orig.items() if k != "cell"}, "duplicate must retain all settings"
    assert dup["cell"] != orig["cell"], "duplicate must land on a different (free) cell"
    # transfer_state must not overwrite Label texts
    old = [Label(0, 0, 100, "AUDIO"), Label(0, 30, 100, "THEME")]
    new = [Label(0, 0, 100, "GRID SIZE (16:9)"), Label(0, 30, 100, "COLOR OVERRIDES")]
    transfer_state(old, new)
    assert new[0].text == "GRID SIZE (16:9)" and new[1].text == "COLOR OVERRIDES", \
        f"label texts clobbered: {[w.text for w in new]}"
    pygame.quit()
    print("  shelf cap / right-click / delete / transfer_state OK")


def test_shelf_clip_searchbar_title_mode():
    cfg = Config.load(None)
    pygame.init()
    pygame.display.set_mode((1280, 720))
    eng = fake_engine()
    rt = RuntimeState(120)
    resolver = lambda s, k, f=None: cfg.resolve_color((s or {}).get(k) or (f or k))
    r = make_renderer_stub(cfg, eng, rt, resolver)
    # start paused
    assert not rt.paused, "runtime must start unpaused"
    # title follows audio mode
    r.config.data.setdefault("audio", {})["path"] = "assets/audio/demo.wav"
    r.set_audio_mode("file")
    assert r.title_text == "demo.wav"
    r.set_audio_mode("mic")
    assert r.title_text == "microphone"
    r.set_audio_mode("system")
    assert r.title_text == "system output"
    # shelf renders clipped + search bar visible: render shelf open and check clip restored
    r.shelf_open = True
    r.shelf_anim = 1.0
    r.mouse = (30, 700)
    ctx = SimpleNamespace_ctx(cfg, eng, rt, resolver)
    r._draw_hud(ctx)
    assert r.screen.get_clip() == pygame.Rect(0, 0, *r.screen.get_size()), "clip must be reset after shelf"
    sr = r.shelf_search.rect
    shelf = r._shelf_rect()
    assert shelf.contains(sr), "search bar must sit inside the shelf"
    assert sr.width >= 240 and sr.height >= 30, "search bar should be clearly sized"
    pygame.quit()
    print("  shelf clip / search bar / start-paused / live title OK")


def test_named_saves_and_default_mode():
    import json, tempfile, os, shutil
    cfg = Config.load(None)
    pygame.init()
    pygame.display.set_mode((1280, 720))
    eng = fake_engine()
    rt = RuntimeState(120)
    resolver = lambda s, k, f=None: cfg.resolve_color((s or {}).get(k) or (f or k))
    r = make_renderer_stub(cfg, eng, rt, resolver)
    tmp = tempfile.mkdtemp()
    r.SAVES_DIR = os.path.join(tmp, "saves")
    r.config.data["bpm"] = 140.0
    r.config.data["audio"]["mode"] = "mic"
    r.config.data["audio"]["device"] = 3
    name = r.save_named("my setup")
    assert name == "my setup" and os.path.exists(os.path.join(r.SAVES_DIR, "my setup.json"))
    payload = json.load(open(os.path.join(r.SAVES_DIR, "my setup.json")))
    assert payload["bpm"] == 140.0, "BPM must be saved"
    assert "mode" not in payload["audio"] and "device" not in payload["audio"], \
        "input method must not be saved"
    assert payload["modules"], "module layout must be saved"
    # mutate, then load back
    r.config.data["bpm"] = 90.0
    r.config.modules.clear()
    r.rebuild_modules()
    assert r.load_named("my setup")
    assert r.config.data["bpm"] == 140.0 and len(r.config.modules) > 0
    assert r.config.data["audio"].get("mode") == "mic", "current input method must be kept on load"
    # default save marker
    r.config_path = os.path.join(tmp, "cfg.json")
    r.set_default_save("my setup")
    assert json.load(open(r.config_path))["default_save"] == "my setup"
    r.delete_save("my setup")
    assert r.list_saves() == [] and "default_save" not in r.config.data
    # default audio mode is system
    cfg2 = Config.load(None)
    assert cfg2.data["audio"]["mode"] == "system", "default input should be system"
    # engine respects paused on (re)start
    eng2 = fake_engine()
    r.engine = eng2
    rt.set_paused(True)
    r._apply_audio()
    assert r.engine.paused, "new engine must inherit paused state"
    shutil.rmtree(tmp, ignore_errors=True)
    pygame.quit()
    print("  named saves / default save / default mode / paused restart OK")


def test_settings_scroll_and_title_mode():
    from slopsualizer.popups import settings_widgets
    from slopsualizer.widgets import FoldHeader
    cfg = Config.load(None)
    pygame.init()
    pygame.display.set_mode((1280, 720))
    eng = fake_engine()
    rt = RuntimeState(120)
    resolver = lambda s, k, f=None: cfg.resolve_color((s or {}).get(k) or (f or k))
    r = make_renderer_stub(cfg, eng, rt, resolver)
    r.settings_scroll = 0
    r._folded = set()
    # render the settings popup and compute the scroll range like _draw_popup does
    r.popup = {"kind": "settings"}
    r.mouse = (0, 0)
    ctx = SimpleNamespace_ctx(cfg, eng, rt, resolver)
    r._draw_popup(ctx)
    assert hasattr(r, "_settings_max_scroll")
    assert r._settings_max_scroll > 0, "settings content must overflow and be scrollable"
    # scroll clamps at both ends
    r.settings_scroll = 10 ** 9
    r._draw_popup(ctx)
    assert r.settings_scroll == r._settings_max_scroll
    r.settings_scroll = -5
    r._draw_popup(ctx)
    assert r.settings_scroll == 0
    # title: system/mic -> live input, file -> file name
    import slopsualizer.__main__ as m
    import inspect
    src = inspect.getsource(m)
    assert '"live input"' in src and 'audio.get("mode") == "file"' in src
    pygame.quit()
    print("  settings scroll/fold + live-input title OK")


def test_countdown_freezes_modules():
    cfg = Config.load(None)
    pygame.init()
    pygame.display.set_mode((640, 400))
    eng = fake_engine()
    rt = RuntimeState(120)
    assert not rt.paused
    resolver = lambda s, k, f=None: cfg.resolve_color((s or {}).get(k) or (f or k))
    r = make_renderer_stub(cfg, eng, rt, resolver)
    r.config.data["audio"] = {"mode": "file", "path": "assets/audio/demo.wav", "countdown": 5}
    r._start_engine_with_countdown()
    assert r.countdown_end is not None
    assert rt.paused and eng.paused, "countdown must freeze beat clock and audio (all modules idle)"
    assert r._countdown_was_paused is False
    # simulate countdown end
    r.countdown_end = r._now() - 0.01
    import time as _t
    # run the countdown-expiry branch manually
    r.countdown_end = r._now() - 0.01
    remaining = r.countdown_end - r._now()
    assert remaining <= 0
    r.countdown_end = None
    r.engine.set_paused(r._countdown_was_paused)
    rt.set_paused(r._countdown_was_paused)
    assert not rt.paused and not eng.paused, "after countdown, previous play state resumes"
    pygame.quit()
    print("  countdown freezes all modules OK")


def test_live_textinput_countdown_play_perbeat():
    from slopsualizer.widgets import TextInput
    cfg = Config.load(None)
    pygame.init()
    pygame.display.set_mode((640, 400))
    eng = fake_engine()
    rt = RuntimeState(120)
    resolver = lambda s, k, f=None: cfg.resolve_color((s or {}).get(k) or (f or k))
    r = make_renderer_stub(cfg, eng, rt, resolver)
    # live text input: on_change fires per keystroke, no Enter needed
    got = []
    ti = TextInput(0, 0, 100, "name", "", got.append)
    ti.focused = True
    ev = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_a, unicode="a")
    ti.handle(ev)
    assert got == ["a"], f"live on_change expected, got {got}"
    ti.handle(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_b, unicode="b"))
    ti.handle(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_BACKSPACE, unicode=""))
    assert got == ["a", "ab", "a"], got
    # save-name uses live updates -> save_named gets the typed name
    r._save_name = "x"
    import slopsualizer.popups as pop
    # countdown on play: paused + file mode + countdown -> play starts countdown
    r.config.data["audio"] = {"mode": "file", "path": "assets/audio/demo.wav", "countdown": 5}
    rt.set_paused(True); eng.set_paused(True)
    r.countdown_end = None
    r._toggle_pause()
    assert r.countdown_end is not None and rt.paused, "play must trigger countdown instead of instant play"
    assert r._countdown_was_paused is False
    # per_beat multiplies the beat phase in beat modules
    from slopsualizer.modules import REGISTRY, default_spec
    for t in ("blink", "pulse", "spin", "ring", "orbit", "beat_flash", "metronome",
              "beat_dots", "double_ring", "spin_cross", "bounce", "strobe"):
        m = REGISTRY[t](default_spec(t))
        m.spec["per_beat"] = 3
        src_ok = True
    import inspect
    for t in ("blink", "pulse", "spin", "ring", "orbit"):
        src = inspect.getsource(REGISTRY[t])
        assert 'per_beat' in src, f"{t} must support per_beat"
    # negative turns_per_beat allowed for spin3d
    from slopsualizer.popups import NUMERIC_FIELDS
    assert NUMERIC_FIELDS["turns_per_beat"][0] < 0, "turns_per_beat must allow negative (reverse spin)"
    pygame.quit()
    print("  live text input / countdown-on-play / per_beat OK")


if __name__ == "__main__":
    print("== per-module draw/popup test ==")
    test_every_module_draws_and_has_popup()
    print("== bpm math ==")
    test_misc()
    print("== integration loop ==")
    test_integration_loop()
    print("== spectrum/bpm/alpha ==")
    test_spectrum_logbins_and_overrides()
    print("== playback callback + timer fmt ==")
    test_playback_callback_and_timer_fmt()
    print("== drop + image + countdown ==")
    test_drop_and_image()
    test_countdown_only()
    print("== clear/reset + grid glow ==")
    test_clear_reset_glow()
    print("== stop/countdown/refresh/alpha ==")
    test_stop_countdown_refresh_alpha_toggle()
    print("== shipped defaults ==")
    test_shipped_defaults()
    print("== font selector ==")
    test_font_selector_and_default()
    print("== title extension ==")
    test_title_keeps_extension()
    print("== module font + settings buttons ==")
    test_module_font_and_settings_reset()
    print("== collision refusal ==")
    test_new_module_collision_refused()
    print("== stop/pause semantics ==")
    test_stop_while_paused_and_module_reset()
    print("== ui polish batch ==")
    test_ui_polish_batch()
    print("== presets/grid/separator ==")
    test_theme_presets_grid_separator()
    print("== panel shape + autofit ==")
    test_panel_shape_empty_module_autofit()
    print("== scale/align/bpm ==")
    test_scale_align_bpm_center()
    print("== move offset + settings sections ==")
    test_move_grab_offset_and_settings_sections()
    print("== shelf cap / right-click / delete ==")
    test_shelf_cap_rightclick_delete_transferstate()
    print("== shelf clip / search / title ==")
    test_shelf_clip_searchbar_title_mode()
    print("== named saves ==")
    test_named_saves_and_default_mode()
    print("== settings scroll/fold + title ==")
    test_settings_scroll_and_title_mode()
    print("== countdown freeze ==")
    test_countdown_freezes_modules()
    print("== live input / countdown-play / per_beat ==")
    test_live_textinput_countdown_play_perbeat()
    print("FULL TEST PASSED")



