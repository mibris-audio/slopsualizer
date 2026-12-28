import math

import pygame

from .base import Module, shade


class EQ3DModule(Module):
    def draw(self, surface, rect, ctx):
        self.draw_panel(surface, rect, ctx)
        x, y, w, h = rect
        bars = int(self.spec.get("bars", 24))
        spectrum = ctx.engine.get_spectrum(bars)
        color = ctx.resolve_color(self.spec, "color", "accent")
        pad = max(12, min(24, min(w, h) // 4))
        off = max(4, int(min(w, h) * float(self.spec.get("depth", 0.04))))
        inner_w, inner_h = w - 2 * pad - off, h - 2 * pad - off
        gap = max(1, int(inner_w * 0.03))
        bar_w = (inner_w - gap * (bars - 1)) / bars
        for i in range(bars):
            mag = float(spectrum[i])
            bh = max(2.0, mag * inner_h)
            bx = x + pad + i * (bar_w + gap)
            by = y + h - pad - off - bh
            bw = bar_w
            top = [(bx, by), (bx + off, by - off), (bx + bw + off, by - off), (bx + bw, by)]
            pygame.draw.polygon(surface, shade(color, 1.3), top)
            side = [(bx + bw, by), (bx + bw + off, by - off),
                    (bx + bw + off, by + bh - off), (bx + bw, by + bh)]
            pygame.draw.polygon(surface, shade(color, 0.55), side)
            pygame.draw.rect(surface, shade(color, 1.0), (bx, by, bw, bh))


class SpectrumRing3DModule(Module):
    def draw(self, surface, rect, ctx):
        self.draw_panel(surface, rect, ctx)
        x, y, w, h = rect
        bars = int(self.spec.get("bars", 64))
        spectrum = ctx.engine.get_spectrum(bars)
        c1 = ctx.resolve_color(self.spec, "color", "accent")
        c2 = ctx.resolve_color(self.spec, "color2", "accent2")
        cx, cy = x + w / 2, y + h / 2
        r0 = min(w, h) * float(self.spec.get("inner", 0.22))
        r1 = min(w, h) * float(self.spec.get("outer", 0.47))
        spin = 2 * math.pi * ctx.runtime.elapsed() * ctx.runtime.bpm / 60.0 * float(self.spec.get("turns_per_beat", 0.1))
        d = max(3.0, float(self.spec.get("dot_size", 6)))
        for i in range(bars):
            mag = float(spectrum[i])
            ang = spin + 2 * math.pi * i / bars
            r = r0 + (r1 - r0) * mag
            depth = 0.5 + 0.5 * math.sin(ang * 2)
            color = tuple(int(c1[k] + (c2[k] - c1[k]) * depth) for k in range(3))
            px, py = cx + r * math.cos(ang), cy + r * math.sin(ang) * 0.9
            self.themed_shape(surface, color, (px - d / 2, py - d / 2, d, d), ctx,
                              shape=self.spec.get("shape", "theme"))
