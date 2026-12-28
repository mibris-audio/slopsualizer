import os
from types import SimpleNamespace

import pygame

from .config import Config
from .layout import compute_rects
from .modules import REGISTRY


class Renderer:
    def __init__(self, config: Config, engine, title_text=""):
        self.config = config
        self.engine = engine
        self.title_text = title_text
        pygame.init()
        pygame.display.init()
        self.screen = pygame.display.set_mode(
            (config.window["width"], config.window["height"]),
            pygame.NOFRAME,
        )
        pygame.display.set_caption("slopsualizer")
        self.clock = pygame.time.Clock()
        self.fonts = {}
        self.font_files = self._scan_fonts(config.fonts_dir)
        self.background = self._load_background(config.background_image)
        grid = dict(config.grid)
        grid["_modules"] = config.modules
        self.rects = compute_rects(grid, config.window["width"], config.window["height"])
        self.modules = []
        for spec, rect in zip(config.modules, self.rects):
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

    def get_font(self, size):
        if size not in self.fonts:
            path = None
            theme_font = self.config.theme.font
            if theme_font:
                candidate = os.path.join(self.config.fonts_dir, theme_font)
                if os.path.exists(candidate):
                    path = candidate
            if path is None and self.font_files:
                path = self.font_files[0]
            self.fonts[size] = pygame.font.Font(path, size) if path else pygame.font.Font(None, size)
        return self.fonts[size]

    def _load_background(self, path):
        if path and os.path.exists(path):
            image = pygame.image.load(path).convert()
            return pygame.transform.smoothscale(image, self.screen.get_size())
        return None

    def run(self):
        ctx = SimpleNamespace(config=self.config, engine=self.engine,
                              title_text=self.title_text, get_font=self.get_font)
        running = True
        while running:
            dt = self.clock.tick(self.config.window.get("fps", 60)) / 1000.0
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_q):
                    running = False
            if self.background is not None:
                self.screen.blit(self.background, (0, 0))
            else:
                self.screen.fill(self.config.resolve_color("background"))
            for module, rect in self.modules:
                module.update(dt, self.engine, ctx)
                module.draw(self.screen, rect, ctx)
            pygame.display.flip()
        pygame.quit()
