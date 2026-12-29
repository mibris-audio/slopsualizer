import pygame

from .base import Module


class MirrorScopeModule(Module):
    def draw(self, surface, rect, ctx):
        self.draw_panel(surface, rect, ctx)
        x, y, w, h = rect
        color = ctx.resolve_color(self.spec, "color", "accent2")
        width = max(1, int(self.spec.get("line_width", 2)))
        pad = max(12, min(24, min(w, h) // 4))
        inner_w, inner_h = w - 2 * pad, h - 2 * pad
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
            amp = float(seg.max()) * inner_h / 2
            pygame.draw.line(surface, color, (x + pad + i, mid - amp), (x + pad + i, mid + amp), width)
