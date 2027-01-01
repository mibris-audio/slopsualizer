import math


from .base import Module


class PulseModule(Module):
    def draw(self, surface, rect, ctx):
        self.draw_panel(surface, rect, ctx)
        x, y, w, h = rect
        phase = ctx.runtime.beat_phase() * float(self.spec.get("per_beat", 1))
        envelope = math.exp(-phase * float(self.spec.get("decay", 4.0)))
        base = min(w, h) * float(self.spec.get("size", 0.35))
        d = base * (1.0 + float(self.spec.get("amount", 0.6)) * envelope)
        color = ctx.resolve_color(self.spec, "color", "accent2")
        self.themed_shape(surface, color, (x + w / 2 - d / 2, y + h / 2 - d / 2, d, d), ctx, shape=self.spec.get("shape", "theme"))
