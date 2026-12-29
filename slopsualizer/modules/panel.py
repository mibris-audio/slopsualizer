from .base import Module


class PanelModule(Module):
    def draw(self, surface, rect, ctx):
        x, y, w, h = (int(round(v)) for v in rect)
        self.draw_shape(surface, (*ctx.resolve_color(None, "panel"), 255),
                        x, y, w, h, self.panel_corner(ctx))
