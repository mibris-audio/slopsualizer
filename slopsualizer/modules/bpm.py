import time

import pygame

from .base import Module
from ..runtime import bpm_from_taps


class BpmModule(Module):
    def __init__(self, spec):
        super().__init__(spec)
        self.taps = []

    def draw(self, surface, rect, ctx):
        self.draw_panel(surface, rect, ctx)
        x, y, w, h = rect
        color = ctx.resolve_color(self.spec, "color", "text")
        label = f"{int(round(ctx.runtime.bpm))} BPM"
        font = self.fit_font(ctx, label, w - 24, h - 16,
                             bool(self.spec.get("bold", False)), bool(self.spec.get("italic", False)))
        rendered = font.render(label, True, color)
        align = self.spec.get("align", "center")
        if align == "left":
            tx = x + 16
        elif align == "right":
            tx = x + w - 16 - rendered.get_width()
        else:
            tx = x + w / 2 - rendered.get_width() / 2
        surface.blit(rendered, (tx, y + h / 2 - rendered.get_height() / 2))

    def draw_hud(self, surface, rect, ctx):
        x, y, w, h = rect
        accent = ctx.resolve_color(self.spec, "color", "accent")
        bg = ctx.resolve_color(None, "background", "#000000")
        f = pygame.font.Font(None, 22)
        bw, bh = 34, 26
        y0 = y + h - 40
        minus = pygame.Rect(x + w // 2 - 86, y0, bw, bh)
        plus = pygame.Rect(x + w // 2 + 52, y0, bw, bh)
        tap = pygame.Rect(x + w // 2 - 50, y0, 100, bh)
        for r, label in ((minus, "-"), (plus, "+")):
            pygame.draw.rect(surface, accent, r, border_radius=8)
            t = f.render(label, True, bg)
            surface.blit(t, (r.centerx - t.get_width() // 2, r.centery - t.get_height() // 2))
        pygame.draw.rect(surface, accent, tap, border_radius=8)
        t = f.render("TAP", True, bg)
        surface.blit(t, (tap.centerx - t.get_width() // 2, tap.centery - t.get_height() // 2))
        ctx.hud_buttons.append((minus, lambda: self._bump(ctx, -1)))
        ctx.hud_buttons.append((plus, lambda: self._bump(ctx, 1)))
        ctx.hud_buttons.append((tap, lambda: self._tap(ctx)))

    def _bump(self, ctx, delta):
        ctx.runtime.bpm = max(20, min(300, ctx.runtime.bpm + delta))

    def _tap(self, ctx):
        now = time.time()
        self.taps = [t for t in self.taps if now - t < 4.0] + [now]
        bpm = bpm_from_taps(self.taps[-8:])
        if bpm is not None:
            ctx.runtime.bpm = max(20, min(300, bpm))
