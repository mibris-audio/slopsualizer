import math

import pygame

from .base import Module


class RingModule(Module):
    def draw(self, surface, rect, ctx):
        self.draw_panel(surface, rect, ctx)
        x, y, w, h = rect
        phase = ctx.runtime.beat_phase() * float(self.spec.get("per_beat", 1))
        envelope = math.exp(-phase * float(self.spec.get("decay", 4.0)))
        r0 = min(w, h) * float(self.spec.get("size", 0.3))
        r1 = min(w, h) * float(self.spec.get("spread", 0.45))
        r = r0 + (r1 - r0) * envelope
        color = ctx.resolve_color(self.spec, "color", "accent")
        width = max(1, int(self.spec.get("line_width", 4)))
        cx, cy = x + w / 2, y + h / 2
        pygame.draw.ellipse(surface, color, (cx - r, cy - r, 2 * r, 2 * r), width)
