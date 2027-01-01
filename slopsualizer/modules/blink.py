from .base import Module


class BlinkModule(Module):
    def draw(self, surface, rect, ctx):
        self.draw_panel(surface, rect, ctx)
        x, y, w, h = rect
        phase = ctx.runtime.beat_phase() * float(self.spec.get("per_beat", 1))
        on = phase < float(self.spec.get("duty", 0.2))
        color = ctx.resolve_color(self.spec, "color", "accent")
        if not on:
            return
        d = min(w, h) * float(self.spec.get("size", 0.5))
        self.themed_shape(surface, color, (x + w / 2 - d / 2, y + h / 2 - d / 2, d, d), ctx, shape=self.spec.get("shape", "theme"))
