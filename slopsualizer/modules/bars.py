import pygame

from .base import Module


class BarsModule(Module):
    def draw(self, surface, rect, ctx):
        self.draw_panel(surface, rect, ctx)
        x, y, w, h = rect
        bars = int(self.spec.get("bars", 32))
        color = ctx.resolve_color(self.spec, "color", "accent")
        color2 = ctx.resolve_color(self.spec, "color2", "") if self.spec.get("color2") else None
        pad = max(10, ctx.config.theme.corner_radius_for(w, h) // 2)
        inner_w = w - 2 * pad
        inner_h = h - 2 * pad
        spectrum = ctx.engine.get_spectrum(bars)
        gap = max(1, int(inner_w * 0.02))
        bar_w = (inner_w - gap * (bars - 1)) / bars
        for i, mag in enumerate(spectrum):
            mag = float(mag)
            if mag <= 0.005:
                continue
            bh = max(2.0, mag * inner_h)
            bx = x + pad + i * (bar_w + gap)
            c = color
            if color2 is not None:
                t = mag
                c = tuple(int(color[k] + (color2[k] - color[k]) * t) for k in range(3))
            bar_rect = (bx, y + h - pad - bh, bar_w, bh)
            if ctx.config.theme.corner == "circle":
                radius = int(min(bar_w, bh) // 2)
                self.themed_shape(surface, c, bar_rect, ctx, radius_override=radius, shape=self.spec.get("shape", "theme"))
            else:
                radius = min(ctx.config.theme.corner_radius_for(int(bar_w), int(bh)), int(bar_w) // 2)
                self.themed_shape(surface, c, bar_rect, ctx, radius_override=radius, shape=self.spec.get("shape", "theme"))
