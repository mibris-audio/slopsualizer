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
    assert 2 <= peak_bin <= 20, f"expected low-frequency peak, got bin {peak_bin}"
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
    ctx = SimpleNamespace(config=cfg, engine=engine2, title_text="smoke", get_font=r.get_font)
    for _ in range(5):
        for module, rect in r.modules:
            module.update(1 / 60, engine2, ctx)
            module.draw(screen, rect, ctx)
    pygame.quit()

    from types import SimpleNamespace
    from slopsualizer.gui.app import GuiApp
    args = SimpleNamespace(audio=tmp2 if (tmp2 := _make_wav()) else None, input="file",
                           device=None, loop=False, config=None, title=None)
    app = GuiApp(args, config_path=os.path.join(tempfile.mkdtemp(), "cfg.json"))
    for section in ["General", "Theme", "Colors", "Background & Font", "Modules"]:
        app._switch(section)
        app.section_widgets = []
        app.sidebar_widgets = []
        app.bottom_widgets = []
        app.draw(pygame.mouse.get_pos(), 1 / 60)
        app.all_widgets = app.sidebar_widgets + app.section_widgets + app.bottom_widgets
    app._switch("Modules")
    app._add_module()
    assert len(app.data["modules"]) == 4
    app._remove_module()
    assert len(app.data["modules"]) == 3
    app.save()
    assert os.path.exists(app.config_path)
    with open(app.config_path) as fh:
        saved = json.load(fh)
    assert saved["modules"] == app.data["modules"]
    pygame.quit()

    from slopsualizer.audio_engine import AudioEngine as AE
    eng = AE(mode="file", path=args.audio, loop=True)
    eng.ring = np.zeros(8192, dtype=np.float32)
    eng._push(np.sin(np.linspace(0, 50, 4096)).astype(np.float32))
    assert eng.get_waveform(100).std() > 0
    eng.loop = True
    print("SMOKE TEST PASSED")


def _make_wav():
    sr = 44100
    t = np.linspace(0, 1, sr, endpoint=False)
    path = os.path.join(tempfile.mkdtemp(), "tone.wav")
    sf.write(path, 0.4 * np.sin(2 * np.pi * 220 * t), sr)
    return path


if __name__ == "__main__":
    main()
