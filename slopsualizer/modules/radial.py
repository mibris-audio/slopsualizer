import math

import pygame

from .base import Module


class RadialBarsModule(Module):
    def draw(self, surface, rect, ctx):
        self.draw_panel(surface, rect, ctx)
        x, y, w, h = rect
        color = ctx.resolve_color(self.spec, "color", "accent")
        bars = int(self.spec.get("bars", 48))
        spectrum = ctx.engine.get_spectrum(bars)
        cx, cy = x + w / 2, y + h / 2
        r0 = min(w, h) * float(self.spec.get("inner", 0.25))
        r1 = min(w, h) * float(self.spec.get("outer", 0.48))
        thick = max(1, int(self.spec.get("line_width", 3)))
        for i, mag in enumerate(spectrum):
            ang = -math.pi / 2 + 2 * math.pi * i / bars
            mag = float(mag)
            r_end = r0 + (r1 - r0) * mag
            pygame.draw.line(surface, color,
                             (cx + r0 * math.cos(ang), cy + r0 * math.sin(ang)),
                             (cx + r_end * math.cos(ang), cy + r_end * math.sin(ang)), thick)
