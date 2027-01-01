
import pygame

from .base import Module


class SpinModule(Module):
    def draw(self, surface, rect, ctx):
        self.draw_panel(surface, rect, ctx)
        x, y, w, h = rect
        phase = ctx.runtime.beat_phase() * float(self.spec.get("per_beat", 1))
        turns = float(self.spec.get("turns_per_beat", 1.0))
        angle = phase * 360.0 * turns
        d = min(w, h) * float(self.spec.get("size", 0.5))
        color = ctx.resolve_color(self.spec, "color", "accent")
        layer = pygame.Surface((int(d), int(d)), pygame.SRCALPHA)
        self.themed_shape(layer, color, (0, 0, d, d), ctx, shape=self.spec.get("shape", "theme"))
        rotated = pygame.transform.rotate(layer, angle)
        surface.blit(rotated, (x + w / 2 - rotated.get_width() / 2, y + h / 2 - rotated.get_height() / 2))
