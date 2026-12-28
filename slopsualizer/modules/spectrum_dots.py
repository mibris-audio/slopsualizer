import numpy as np

import pygame

from .base import Module


class SpectrumDotsModule(Module):
    def __init__(self, spec):
        super().__init__(spec)
        self.smooth = {}

    def update(self, dt, engine, ctx):
        count = int(self.spec.get("dots", 24))
        spectrum = engine.get_spectrum(max(count, 64))
        for i in range(count):
            target = float(spectrum[int(i / count * len(spectrum))])
            cur = self.smooth.get(i, target)
            self.smooth[i] = cur + (target - cur) * min(1.0, dt * 12)

    def draw(self, surface, rect, ctx):
        self.draw_panel(surface, rect, ctx)
        x, y, w, h = rect
        color = ctx.resolve_color(self.spec, "color", "accent")
        count = int(self.spec.get("dots", 24))
        size = float(self.spec.get("dot_size", 12))
        pad = max(10, ctx.config.theme.corner_radius_for(w, h) // 2)
        inner_w = w - 2 * pad
        inner_h = h - 2 * pad
        for i in range(count):
            t = (i + 0.5) / count
            cx = x + pad + t * inner_w
            mag = self.smooth.get(i, 0.0)
            cy = y + h - pad - mag * inner_h
            d = max(3.0, size)
            self.themed_shape(surface, color, (cx - d / 2, cy - d / 2, d, d), ctx, shape=self.spec.get("shape", "theme"))
