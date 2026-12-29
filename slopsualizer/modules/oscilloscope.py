import numpy as np
import pygame

from .base import Module


class OscilloscopeModule(Module):
    def draw(self, surface, rect, ctx):
        self.draw_panel(surface, rect, ctx)
        x, y, w, h = rect
        color = ctx.resolve_color(self.spec, "color", "accent")
        width = int(self.spec.get("line_width", 3))
        pad = max(12, min(24, min(w, h) // 4))
        inner_w = w - 2 * pad
        inner_h = h - 2 * pad
        wave = ctx.engine.get_waveform(max(inner_w * 4, 2048))
        if wave.size < 2:
            return
        cols = min(inner_w, wave.size)
        sp = max(1, wave.size // cols)
        mid = y + h / 2
        for i in range(cols):
            seg = wave[i * sp:(i + 1) * sp]
            if seg.size == 0:
                continue
            top = mid - float(seg.max()) * inner_h / 2
            bot = mid - float(seg.min()) * inner_h / 2
            pygame.draw.line(surface, color, (x + pad + i, top), (x + pad + i, bot),
                             1 if width <= 2 else width)
