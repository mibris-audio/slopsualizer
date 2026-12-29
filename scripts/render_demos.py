"""Render the per-theme default presets to docs/demo/<theme>.png using the bundled demo track."""
import os
import sys

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import numpy as np
import pygame
import soundfile as sf

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from types import SimpleNamespace
from slopsualizer.audio_engine import AudioEngine
from slopsualizer.config import Config
from slopsualizer.layout import compute_rects
from slopsualizer.modules import REGISTRY
from slopsualizer.presets import preset_for
from slopsualizer.renderer import RuntimeState
from slopsualizer.theme import get_theme

W, H = 1920, 1080
THEMES = ["neon-dark", "terminal-green", "candy-pop", "blueprint", "paper-mono", "ultraviolet"]


def render(theme_name, out_path):
    data, sr = sf.read("assets/audio/demo.wav", dtype="float32", always_2d=True)
    theme = get_theme(theme_name)
    cfg_data = {"theme": theme_name, "shape_theme": theme.shape or "squircle", "bpm": 112,
                "audio": {"mode": "file", "path": "assets/audio/demo.wav"}}
    cfg = Config(cfg_data)
    grid = dict(cfg.grid)
    grid["_modules"] = preset_for(theme_name)
    rects = compute_rects(grid, W, H)

    eng = AudioEngine(mode="file", path="assets/audio/demo.wav")
    eng.samplerate = sr
    eng.ring = np.zeros(sr, dtype=np.float32)
    eng.position = int(sr * 12.0)
    eng._duration = len(data) / sr

    rt = RuntimeState(cfg_data["bpm"])
    rt.elapsed = lambda: 12.0
    resolver = lambda sp, k, f=None: cfg.resolve_color((sp or {}).get(k) or (f or k))
    font_files = []
    fonts_dir = "assets/fonts"
    if os.path.isdir(fonts_dir):
        font_files = [os.path.join(fonts_dir, n) for n in sorted(os.listdir(fonts_dir))
                      if n.lower().endswith((".ttf", ".otf"))]
    cache = {}

    def get_font(size, bold=False, italic=False, font_name=""):
        key = (size, bold, italic, font_name)
        if key not in cache:
            path = None
            if theme.font:
                cand = os.path.join(fonts_dir, theme.font)
                if os.path.exists(cand):
                    path = cand
            if path is None and font_name:
                cand = os.path.join(fonts_dir, font_name)
                if os.path.exists(cand):
                    path = cand
            if path is None:
                bundled = [f for f in font_files if "DejaVuSansMono.ttf" in f]
                path = (bundled or font_files or [None])[0]
            f = pygame.font.Font(path, size)
            f.set_bold(bold)
            f.set_italic(italic)
            cache[key] = f
        return cache[key]

    ctx = SimpleNamespace(config=cfg, engine=eng, title_text="demo.wav",
                          get_font=get_font, resolve_color=resolver, runtime=rt,
                          hud_buttons=[], cell_rect=lambda c, r: (0, 0, 100, 100))

    mods = [(REGISTRY[m["type"]](m), rect) for m, rect in zip(grid["_modules"], rects)]
    # simulate ~12s of audio so histories are populated
    pos = int(len(data) * 0.25)
    for i in range(720):
        end = min(pos + 2048, len(data))
        if end - pos < 2048:
            pos = 0
            end = 2048
        eng._push(data[pos:end, 0])
        pos = end
        rt._t = i / 60.0
        for mod, _ in mods:
            mod.update(1 / 60, eng, ctx)

    screen = pygame.Surface((W, H))
    screen.fill(cfg.resolve_color("background"))
    for mod, rect in mods:
        x, y, w, h = rect
        layer = pygame.Surface((max(1, w), max(1, h)), pygame.SRCALPHA)
        mod.draw(layer, (0, 0, w, h), ctx)
        screen.blit(layer, (x, y))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    pygame.image.save(screen, out_path)
    print("saved", out_path)


def main():
    pygame.init()
    for t in THEMES:
        name = "default_preset" if t == "neon-dark" else t
        render(t, os.path.join("docs", "demo", f"{name}.png"))


if __name__ == "__main__":
    main()
