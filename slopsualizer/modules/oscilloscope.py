import numpy as np
import pygame

from .base import Module


class OscilloscopeModule(Module):
    def draw(self, surface, rect, ctx):
        self.draw_panel(surface, rect, ctx)
        x, y, w, h = rect
        color = ctx.resolve_color(self.spec, "color", "accent")
        width = int(self.spec.get("line_width", 3))
        wave = ctx.engine.get_waveform(min(w, 2048))
        if wave.size < 2:
            return
        pad = max(12, ctx.config.theme.corner_radius_for(w, h) // 2)
        inner_w = w - 2 * pad
        inner_h = h - 2 * pad
        steps = np.linspace(0, wave.size - 1, inner_w).astype(int)
        points = [(x + pad + i, y + h / 2 - float(wave[steps[i]]) * inner_h / 2)
                  for i in range(inner_w)]
        if len(points) >= 2:
            pygame.draw.lines(surface, color, False, points, width)
