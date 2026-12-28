import pygame

from .base import Module


class VuModule(Module):
    def __init__(self, spec):
        super().__init__(spec)
        self.level = 0.0
        self.peak = 0.0

    def update(self, dt, engine, ctx):
        mag = float(engine.get_spectrum(8).max())
        self.level += (mag - self.level) * min(1.0, dt * 10)
        self.peak = max(self.peak * (1.0 - dt * 0.8), self.level)

    def draw(self, surface, rect, ctx):
        self.draw_panel(surface, rect, ctx)
        x, y, w, h = rect
        pad = max(12, ctx.config.theme.corner_radius_for(w, h) // 2)
        color = ctx.resolve_color(self.spec, "color", "accent")
        peak_color = ctx.resolve_color(self.spec, "color2", "accent2")
        bh = self.level * (h - 2 * pad)
        bw = w - 2 * pad
        bar = (x + pad, y + h - pad - bh, bw, max(1.0, bh))
        self.themed_shape(surface, color, bar, ctx, shape=self.spec.get("shape", "theme"))
        ph = self.peak * (h - 2 * pad)
        pygame.draw.rect(surface, peak_color, (x + pad, y + h - pad - ph - 2, bw, 3))