from collections import deque

import pygame

from .base import Module


class SpectrogramModule(Module):
    def __init__(self, spec):
        super().__init__(spec)
        self.bins = int(spec.get("bins", 64))
        self.history = deque(maxlen=512)

    def update(self, dt, engine, ctx):
        self.history.append(engine.get_spectrum(self.bins))

    def draw(self, surface, rect, ctx):
        self.draw_panel(surface, rect, ctx)
        x, y, w, h = rect
        c1 = ctx.resolve_color(self.spec, "color", "accent2")
        c2 = ctx.resolve_color(self.spec, "color2", "accent")
        pad = max(12, ctx.config.theme.corner_radius_for(w, h) // 2)
        inner_w = w - 2 * pad
        inner_h = h - 2 * pad
        cols = min(len(self.history), inner_w)
        if cols == 0:
            return
        col_w = inner_w / cols
        recent = list(self.history)[-cols:]
        for i, spectrum in enumerate(recent):
            cx = x + pad + i * col_w
            for b in range(self.bins):
                mag = float(spectrum[b])
                if mag <= 0.01:
                    continue
                t = b / max(1, self.bins - 1)
                color = tuple(int(c1[k] + (c2[k] - c1[k]) * t) for k in range(3))
                bin_h = inner_h / self.bins
                bh = max(1.0, mag * bin_h)
                pygame.draw.rect(surface, color,
                                 (cx, y + h - pad - (b + 1) * bin_h, max(1.0, col_w), bh))
