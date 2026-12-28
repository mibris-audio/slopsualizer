import os

import pygame

from .base import Module


class ImageModule(Module):
    def __init__(self, spec):
        super().__init__(spec)
        self.image = None
        self._loaded_path = None

    def _load(self, ctx):
        path = self.spec.get("path", "")
        if path == self._loaded_path:
            return
        self._loaded_path = path
        self.image = None
        if path and os.path.exists(path):
            try:
                self.image = pygame.image.load(path).convert_alpha()
            except Exception:
                self.image = None

    def draw(self, surface, rect, ctx):
        self._load(ctx)
        self.draw_panel(surface, rect, ctx)
        x, y, w, h = rect
        if self.image is None:
            f = ctx.get_font(16)
            t = f.render("drop an image file here", True, ctx.resolve_color(self.spec, "color", "text"))
            surface.blit(t, (x + w / 2 - t.get_width() / 2, y + h / 2 - t.get_height() / 2))
            return
        img = self.image
        fit = self.spec.get("fit", "cover")
        if fit == "stretch":
            img = pygame.transform.smoothscale(img, (w, h))
        elif fit == "contain":
            s = min(w / img.get_width(), h / img.get_height())
            img = pygame.transform.smoothscale(img, (max(1, int(img.get_width() * s)),
                                                      max(1, int(img.get_height() * s))))
        else:
            s = max(w / img.get_width(), h / img.get_height())
            img = pygame.transform.smoothscale(img, (max(1, int(img.get_width() * s)),
                                                      max(1, int(img.get_height() * s))))
        surface.blit(img, (x + (w - img.get_width()) // 2, y + (h - img.get_height()) // 2))
