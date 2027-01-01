import math

import pygame

from .base import Module


class OrbitModule(Module):
    def draw(self, surface, rect, ctx):
        self.draw_panel(surface, rect, ctx)
        x, y, w, h = rect
        phase = ctx.runtime.beat_phase() * float(self.spec.get("per_beat", 1))
        turns = float(self.spec.get("turns_per_beat", 1.0))
        ang = -math.pi / 2 + 2 * math.pi * phase * turns
        cx, cy = x + w / 2, y + h / 2
        r = min(w, h) * float(self.spec.get("radius", 0.35))
        color = ctx.resolve_color(self.spec, "color", "accent")
        trail = float(self.spec.get("trail", 0.5))
        steps = int(trail * 40)
        for s in range(steps):
            a = ang - s * 0.08
            alpha = int(255 * (1.0 - s / steps) ** 2)
            dot = pygame.Surface((8, 8), pygame.SRCALPHA)
            pygame.draw.circle(dot, (*color, alpha), (4, 4), 4)
            surface.blit(dot, (cx + r * math.cos(a) - 4, cy + r * math.sin(a) - 4))
        d = max(4.0, float(self.spec.get("dot_size", 10)))
        self.themed_shape(surface, color, (cx + r * math.cos(ang) - d / 2, cy + r * math.sin(ang) - d / 2, d, d),
                          ctx, shape=self.spec.get("shape", "theme"))
