import numpy as np
import pygame

from .base import Module


class SpectrumLineModule(Module):
    def draw(self, surface, rect, ctx):
        self.draw_panel(surface, rect, ctx)
        x, y, w, h = rect
        color = ctx.resolve_color(self.spec, "color", "accent")
        width = max(1, int(self.spec.get("line_width", 3)))
        length = float(self.spec.get("length", 1.0))
        bins = 128
        spectrum = ctx.engine.get_spectrum(bins)
        pad = max(10, ctx.config.theme.corner_radius_for(w, h) // 2)
        inner_w = int((w - 2 * pad) * max(0.05, min(1.0, length)))
        inner_h = h - 2 * pad
        n = max(2, int(bins * max(0.05, min(1.0, length))))
        sel = spectrum[:n]
        steps = np.linspace(0, len(sel) - 1, inner_w).astype(int)
        points = [(x + pad + i, y + h - pad - float(sel[steps[i]]) * inner_h) for i in range(inner_w)]
        if len(points) >= 2:
            pygame.draw.lines(surface, color, False, points, width)
