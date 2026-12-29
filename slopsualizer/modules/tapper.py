import time

import pygame

from .base import Module
from ..runtime import bpm_from_taps


class TapperModule(Module):
    def __init__(self, spec):
        super().__init__(spec)
        self.taps = []

    def draw(self, surface, rect, ctx):
        self.draw_panel(surface, rect, ctx)
        x, y, w, h = rect
        color = ctx.resolve_color(self.spec, "color", "text")
        font = ctx.get_font(int(self.spec.get("font_size", 40)),
                            bool(self.spec.get("bold", False)), bool(self.spec.get("italic", False)),
                            font_name=self.spec.get("font", ""))
        rendered = font.render(f"{int(round(ctx.runtime.bpm))} BPM", True, color)
        surface.blit(rendered, (x + w / 2 - rendered.get_width() / 2, y + h / 2 - rendered.get_height() / 2))

    def draw_hud(self, surface, rect, ctx):
        x, y, w, h = rect
        btn = pygame.Rect(x + w // 2 - 50, y + h - 52, 100, 36)
        pygame.draw.rect(surface, ctx.resolve_color(self.spec, "color", "accent"), btn, border_radius=8)
        f = pygame.font.Font(None, 22)
        t = f.render("TAP", True, ctx.resolve_color(None, "background", "#000000"))
        surface.blit(t, (btn.centerx - t.get_width() // 2, btn.centery - t.get_height() // 2))
        ctx.hud_buttons.append((btn, lambda: self._tap(ctx)))

    def _tap(self, ctx):
        now = time.time()
        self.taps = [t for t in self.taps if now - t < 4.0] + [now]
        bpm = bpm_from_taps(self.taps[-8:])
        if bpm is not None:
            ctx.runtime.bpm = max(20, min(300, bpm))
