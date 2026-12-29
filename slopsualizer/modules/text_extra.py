import math

import pygame

from .base import Module


class MarqueeModule(Module):
    def __init__(self, spec):
        super().__init__(spec)
        self.offset = 0.0

    def update(self, dt, engine, ctx):
        self.offset += dt * float(self.spec.get("speed", 60.0))

    def draw(self, surface, rect, ctx):
        self.draw_panel(surface, rect, ctx)
        x, y, w, h = rect
        color = ctx.resolve_color(self.spec, "color", "text")
        text = self.spec.get("text", "text")
        font = self.fit_font(ctx, text, w, h - 16,
                             bool(self.spec.get("bold", False)), bool(self.spec.get("italic", False)))
        rendered = font.render(text + "   " + text + "   ", True, color)
        clip = pygame.Rect(x, y, w, h)
        surface.set_clip(clip)
        start = -int(self.offset % rendered.get_width())
        for sx in range(start, w, rendered.get_width()):
            surface.blit(rendered, (x + sx, y + h / 2 - rendered.get_height() / 2))
        surface.set_clip(None)


class WaveTextModule(Module):
    def draw(self, surface, rect, ctx):
        self.draw_panel(surface, rect, ctx)
        x, y, w, h = rect
        color = ctx.resolve_color(self.spec, "color", "text")
        text = self.spec.get("text", "text")
        font = self.fit_font(ctx, text, w - 24, h - 16,
                             bool(self.spec.get("bold", False)), bool(self.spec.get("italic", False)))
        phase = ctx.runtime.beat_phase() * 2 * math.pi
        amp = float(self.spec.get("amplitude", 0.25)) * h / 2
        letters = []
        for i, ch in enumerate(text):
            r = font.render(ch, True, color)
            letters.append(r)
        total = sum(r.get_width() for r in letters)
        cx = x + (w - total) / 2
        cy = y + h / 2
        for i, r in enumerate(letters):
            off = math.sin(phase * float(self.spec.get("waves", 2)) + i * 0.6) * amp
            surface.blit(r, (cx, cy - r.get_height() / 2 + off))
            cx += r.get_width()


class EchoTextModule(Module):
    def draw(self, surface, rect, ctx):
        self.draw_panel(surface, rect, ctx)
        x, y, w, h = rect
        color = ctx.resolve_color(self.spec, "color", "text")
        echoes = int(self.spec.get("echoes", 4))
        phase = ctx.runtime.beat_phase()
        text = self.spec.get("text", "text")
        base_font = self.fit_font(ctx, text, w - 24, h - 16,
                                  bool(self.spec.get("bold", False)), bool(self.spec.get("italic", False)))
        for e in range(echoes):
            t = (phase + e / echoes) % 1.0
            c = tuple(int(color[k] * (1.0 - t * 0.8)) for k in range(3))
            scale = 1.0 + t * 0.3
            f2 = ctx.get_font(max(8, int(base_font.get_height() * scale)),
                              bool(self.spec.get("bold", False)), bool(self.spec.get("italic", False)),
                              font_name=self.spec.get("font", ""))
            r = f2.render(text, True, c)
            surface.blit(r, (x + w / 2 - r.get_width() / 2, y + h / 2 - r.get_height() / 2))
