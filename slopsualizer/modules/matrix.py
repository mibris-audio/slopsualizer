import pygame

from .base import Module


class MatrixDotsModule(Module):
    def __init__(self, spec):
        super().__init__(spec)
        self.col_max = None

    def update(self, dt, engine, ctx):
        cols = int(self.spec.get("cols", 16))
        spectrum = engine.get_spectrum(cols)
        if self.col_max is None or len(self.col_max) != cols:
            self.col_max = [0.05] * cols
        for c in range(cols):
            self.col_max[c] = max(float(spectrum[c]), self.col_max[c] * (1.0 - dt * 0.7))

    def draw(self, surface, rect, ctx):
        self.draw_panel(surface, rect, ctx)
        x, y, w, h = rect
        cols = int(self.spec.get("cols", 16))
        rows = int(self.spec.get("rows", 8))
        spectrum = ctx.engine.get_spectrum(cols)
        color = ctx.resolve_color(self.spec, "color", "accent2")
        pad = max(10, ctx.config.theme.corner_radius_for(w, h) // 2)
        cw = (w - 2 * pad) / cols
        ch = (h - 2 * pad) / rows
        base = float(self.spec.get("dot_size", 6))
        for c in range(cols):
            mag = float(spectrum[c]) / max(0.05, self.col_max[c] if self.col_max else 1.0)
            mag = min(1.0, mag)
            for r in range(rows):
                level = (rows - r) / rows
                on = level <= mag
                d = base if on else base * 0.35
                alpha_scale = 1.0 if on else 0.25
                cx = x + pad + (c + 0.5) * cw
                cy = y + pad + (r + 0.5) * ch
                c2 = tuple(min(255, int(color[k] * alpha_scale + 255 * (1 - alpha_scale) * 0)) for k in range(3))
                self.themed_shape(surface, c2, (cx - d / 2, cy - d / 2, d, d), ctx,
                                  shape=self.spec.get("shape", "theme"))
