from .base import Module


class AnchorModule(Module):
    def draw(self, surface, rect, ctx):
        self.draw_panel(surface, rect, ctx)
        x, y, w, h = rect
        color = ctx.resolve_color(self.spec, "color", "accent2")
        d = min(w, h) * float(self.spec.get("size", 0.3))
        self.themed_shape(surface, color, (x + w / 2 - d / 2, y + h / 2 - d / 2, d, d), ctx,
                          shape=self.spec.get("shape", "theme"))
